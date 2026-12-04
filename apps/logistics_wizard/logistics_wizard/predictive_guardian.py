"""
predictive_guardian.py — M2: Predictive Delay & Free-time Guardian (48h DEM/DET Alert)
======================================================================================
1. Predictive Delay: estimates expected delay days before carrier formally updates ETA,
   using historical carrier+corridor delay averages, transshipment dwell signals, and
   optional port/weather risk factors.
2. Free-time Guardian: tracks yard dwelling time from ATA (or arrival milestone) against
   demurrage/detention free days and triggers an early warning <= 48 hours before expiry.
"""

from __future__ import annotations

import logging
from datetime import date, datetime, timezone
from typing import Any, Callable, Dict, List, Optional

try:
    import frappe
    from frappe import _
except ImportError:
    frappe = None
    _ = lambda msg: msg

logger = logging.getLogger("logistics_wizard.predictive_guardian")

DEFAULT_FREE_DAYS_DEM = 5
DEFAULT_FREE_DAYS_DET = 7
WARNING_WINDOW_HOURS = 48.0


def _parse_dt_utc(val: Any) -> Optional[datetime]:
    if not val:
        return None
    if isinstance(val, datetime):
        return val if val.tzinfo else val.replace(tzinfo=timezone.utc)
    if isinstance(val, date):
        return datetime(val.year, val.month, val.day, tzinfo=timezone.utc)
    s = str(val).strip()
    if not s or s.lower() in ("none", "null", "undefined"):
        return None
    s = s.replace("Z", "+00:00")
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            dt = datetime.strptime(s[:19] if " " in s else s[:10], fmt)
            return dt.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    try:
        dt = datetime.fromisoformat(s)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def evaluate_free_time_guardian(
    shipment: Dict[str, Any],
    *,
    now_dt: Optional[datetime] = None,
    default_free_days: int = DEFAULT_FREE_DAYS_DEM,
    clearance_status: Optional[str] = None,
    receiving_status: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Compute remaining DEM/DET free-time hours from ATA.
    Returns status: 'NOT_ARRIVED' | 'CLEARED' | 'SAFE' | 'WARNING_48H' | 'EXPIRED'.
    """
    ref_now = _parse_dt_utc(now_dt) or datetime.now(timezone.utc)
    if str(receiving_status or "").upper() in ("COMPLETED", "RECEIVED") or str(clearance_status or "").upper() == "CLEARED":
        return {
            "status": "CLEARED",
            "at_risk": False,
            "days_at_port": 0.0,
            "free_days": int(shipment.get("free_days_dem") or default_free_days),
            "remaining_hours": None,
            "message": "Lô hàng đã thông quan / nhận kho, không còn rủi ro phí DEM/DET.",
        }

    ata_dt = _parse_dt_utc(shipment.get("ata"))
    if not ata_dt:
        return {
            "status": "NOT_ARRIVED",
            "at_risk": False,
            "days_at_port": 0.0,
            "free_days": int(shipment.get("free_days_dem") or default_free_days),
            "remaining_hours": None,
            "message": "Tàu chưa cập cảng đích (chưa có ATA).",
        }

    try:
        free_days = max(1, int(shipment.get("free_days_dem") or default_free_days))
    except (TypeError, ValueError):
        free_days = default_free_days

    elapsed_hours = max(0.0, (ref_now - ata_dt).total_seconds() / 3600.0)
    free_hours = free_days * 24.0
    remaining_hours = round(free_hours - elapsed_hours, 1)
    days_at_port = round(elapsed_hours / 24.0, 2)

    if remaining_hours <= 0:
        status = "EXPIRED"
        at_risk = True
        msg = f"Đã quá hạn miễn lưu bãi/cont {abs(remaining_hours):.1f} giờ ({days_at_port:.1f}/{free_days} ngày) — đang phát sinh phí DEM/DET."
    elif remaining_hours <= WARNING_WINDOW_HOURS:
        status = "WARNING_48H"
        at_risk = True
        msg = f"Cảnh báo Free-time 48h: chỉ còn {remaining_hours:.1f} giờ miễn lưu (đã lưu {days_at_port:.1f}/{free_days} ngày tại cảng)."
    else:
        status = "SAFE"
        at_risk = False
        msg = f"An toàn: còn {remaining_hours:.1f} giờ miễn lưu ({days_at_port:.1f}/{free_days} ngày)."

    logger.info("[M2-Guardian] shipment=%s status=%s remaining_h=%s", shipment.get("name") or shipment.get("shipment_id"), status, remaining_hours)
    return {
        "status": status,
        "at_risk": at_risk,
        "days_at_port": days_at_port,
        "free_days": free_days,
        "remaining_hours": remaining_hours,
        "message": msg,
    }


def predict_shipment_delay(
    shipment: Dict[str, Any],
    *,
    historical_records: Optional[List[Dict[str, Any]]] = None,
    port_congestion_fn: Optional[Callable[[str, str], Dict[str, Any]]] = None,
    now_dt: Optional[datetime] = None,
) -> Dict[str, Any]:
    """
    Predict potential delay days for an active shipment using:
      1) Historical average delay on matching (carrier, origin_port, destination_port)
      2) Current transshipment/checkpoint stagnation signal
      3) Optional port/weather congestion factor
    """
    ref_now = _parse_dt_utc(now_dt) or datetime.now(timezone.utc)
    ship_status = str(shipment.get("status") or "").strip()
    if ship_status in ("Completed", "Cancelled") or shipment.get("ata"):
        actual_delay = max(0, int(shipment.get("delay_days") or 0))
        return {
            "predicted_delay_days": float(actual_delay),
            "risk_level": "Low" if actual_delay == 0 else ("High" if actual_delay >= 3 else "Medium"),
            "reasons": ["Chuyến đã hoàn tất/cập cảng."],
            "carrier_avg_delay_days": float(actual_delay),
        }

    carrier = str(shipment.get("carrier") or "").strip().lower()
    pol = str(shipment.get("origin_port") or "").strip().lower()
    pod = str(shipment.get("destination_port") or "").strip().lower()

    if historical_records is None and frappe and getattr(frappe, "db", None):
        try:
            historical_records = frappe.get_all(
                "Shipment Tracking",
                filters={"status": ["in", ["Completed", "Customs Clearance", "Delayed"]]},
                fields=["carrier", "origin_port", "destination_port", "delay_days"],
                limit_page_length=200,
            )
        except Exception as exc:
            logger.warning("[M2-Predict] Failed to load historical Shipment Tracking: %s", exc)
            historical_records = []

    matching_delays: List[float] = []
    carrier_delays: List[float] = []
    for rec in (historical_records or []):
        d = max(0.0, float(rec.get("delay_days") or 0.0))
        rec_c = str(rec.get("carrier") or "").strip().lower()
        rec_pol = str(rec.get("origin_port") or "").strip().lower()
        rec_pod = str(rec.get("destination_port") or "").strip().lower()
        if carrier and rec_c == carrier:
            carrier_delays.append(d)
            if (not pol or rec_pol == pol) and (not pod or rec_pod == pod):
                matching_delays.append(d)

    if matching_delays:
        hist_avg = sum(matching_delays) / len(matching_delays)
    elif carrier_delays:
        hist_avg = sum(carrier_delays) / len(carrier_delays)
    else:
        hist_avg = 0.0

    current_delay = max(0.0, float(shipment.get("delay_days") or 0.0))
    predicted = max(current_delay, round(hist_avg, 1))
    reasons: List[str] = []
    if hist_avg >= 1.0:
        reasons.append(f"Lịch sử hãng tàu/tuyến {shipment.get('carrier') or ''} trễ trung bình {hist_avg:.1f} ngày.")

    # Check tracking stagnation (> 36h without update while In Transit)
    last_sync = _parse_dt_utc(shipment.get("last_synced_at") or shipment.get("modified"))
    if last_sync and ship_status in ("In Transit", "Delayed", "Stale"):
        stale_h = (ref_now - last_sync).total_seconds() / 3600.0
        if stale_h >= 36.0:
            predicted = round(max(predicted, current_delay + 1.0), 1)
            reasons.append(f"Không có cập nhật hành trình mới trong {stale_h:.0f} giờ.")

    if port_congestion_fn:
        try:
            cong = port_congestion_fn(str(shipment.get("origin_port") or ""), str(shipment.get("destination_port") or ""))
            extra = max(0.0, float((cong or {}).get("extra_delay_days") or 0.0))
            if extra > 0:
                predicted = round(predicted + extra, 1)
                reasons.append(str(cong.get("reason") or f"Tắc nghẽn/thời tiết cảng (+{extra:.1f} ngày)."))
        except Exception as exc:
            logger.warning("[M2-Predict] Port congestion adapter error: %s", exc)

    if predicted >= 3.0:
        risk_level = "High"
    elif predicted >= 1.0:
        risk_level = "Medium"
    else:
        risk_level = "Low"
        if not reasons:
            reasons.append("Hành trình đang ổn định theo lịch trình.")

    logger.info("[M2-Predict] shipment=%s predicted=%.1fd risk=%s", shipment.get("name") or shipment.get("shipment_id"), predicted, risk_level)
    return {
        "predicted_delay_days": predicted,
        "risk_level": risk_level,
        "reasons": reasons,
        "carrier_avg_delay_days": round(hist_avg, 1),
    }


def _whitelist_decorator():
    if frappe and hasattr(frappe, "whitelist"):
        return frappe.whitelist()
    return lambda fn: fn


@_whitelist_decorator()
def get_shipment_predictive_and_guardian(shipment_name: str) -> Dict[str, Any]:
    """M2 API: return Predictive Delay + Free-time Guardian status for a Shipment Tracking record."""
    if not shipment_name:
        frappe.throw(_("Thiếu shipment_name."))
    if frappe and hasattr(frappe, "has_permission") and not frappe.has_permission("Shipment Tracking", "read", shipment_name):
        frappe.throw(_("Bạn không có quyền xem Shipment Tracking {0}.").format(shipment_name), frappe.PermissionError)

    doc = frappe.get_doc("Shipment Tracking", shipment_name)
    s_dict = doc.as_dict()
    return {
        "shipment": shipment_name,
        "predictive_delay": predict_shipment_delay(s_dict),
        "free_time_guardian": evaluate_free_time_guardian(s_dict),
    }
