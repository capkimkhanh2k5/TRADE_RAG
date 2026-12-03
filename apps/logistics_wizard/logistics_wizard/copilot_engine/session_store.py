"""Persistent MariaDB Session Store for Logistics AI Copilot (Sliding Window + Working State)."""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, List, Optional

import frappe
from frappe.utils import now_datetime

logger = logging.getLogger("logistics_wizard.copilot.session_store")

SLIDING_WINDOW_TURNS = 8  # Last 8 messages (4 user/assistant pairs)


def _loads_json(raw: Any, default: Any) -> Any:
    if isinstance(raw, (dict, list)):
        return raw
    if not raw or not isinstance(raw, str):
        return default
    try:
        return json.loads(raw)
    except Exception:
        return default


def _current_user() -> str:
    try:
        u = getattr(frappe.session, "user", None)
        return u or "Administrator"
    except Exception:
        return "Administrator"


def _find_empty_active_sessions(resolved_user: str) -> List[str]:
    """Return names of Active sessions owned by resolved_user that have zero messages (newest first)."""
    rows = frappe.db.sql(
        """
        SELECT s.name
        FROM `tabAI Copilot Session` s
        LEFT JOIN `tabAI Copilot Message` m ON m.parent = s.name
        WHERE s.user = %(user)s AND s.status = 'Active'
        GROUP BY s.name
        HAVING COUNT(m.name) = 0
        ORDER BY COALESCE(s.last_active_at, s.modified) DESC
        """,
        {"user": resolved_user},
        as_dict=True,
    )
    return [r["name"] for r in rows if r.get("name")]


def get_or_create_session(
    case_id: Optional[str] = None,
    session_id: Optional[str] = None,
    user: Optional[str] = None,
    create_if_missing: bool = True,
):
    """Fetch an existing active AI Copilot Session for (user, trade_case) or optionally create a new one."""
    resolved_user = user or _current_user()
    valid_case = case_id if (case_id and frappe.db.exists("Trade Case", case_id)) else None

    if session_id and frappe.db.exists("AI Copilot Session", session_id):
        doc = frappe.get_doc("AI Copilot Session", session_id)
        if doc.user == resolved_user or resolved_user == "Administrator":
            return doc

    filters: Dict[str, Any] = {"user": resolved_user, "status": "Active"}
    if valid_case:
        filters["trade_case"] = valid_case
    else:
        filters["trade_case"] = ["in", ["", None]]

    existing_name = frappe.db.get_value(
        "AI Copilot Session",
        filters,
        "name",
        order_by="last_active_at desc, modified desc",
    )
    if existing_name:
        return frappe.get_doc("AI Copilot Session", existing_name)

    if not create_if_missing:
        return None

    return create_new_session(case_id=valid_case, user=resolved_user)


def create_new_session(
    case_id: Optional[str] = None,
    user: Optional[str] = None,
):
    """Create a brand-new isolated AI Copilot Session, reusing any empty Active session to prevent duplicates."""
    resolved_user = user or _current_user()
    valid_case = case_id if (case_id and frappe.db.exists("Trade Case", case_id)) else None
    empty_names = _find_empty_active_sessions(resolved_user)
    if empty_names:
        cur = frappe.get_doc("AI Copilot Session", empty_names[0])
        cur.trade_case = valid_case
        cur.session_title = f"Copilot — {valid_case}" if valid_case else "Cuộc hội thoại mới"
        cur.active_question = ""
        cur.supplements_json = "[]"
        cur.pending_questions_json = "[]"
        cur.last_facts_json = "{}"
        cur.last_active_at = now_datetime()
        cur.flags.ignore_version = True
        cur.save(ignore_permissions=True)
        for dup_name in empty_names[1:]:
            try:
                frappe.delete_doc("AI Copilot Session", dup_name, ignore_permissions=True, force=True)
            except Exception:
                pass
        frappe.db.commit()
        return cur

    doc = frappe.get_doc(
        {
            "doctype": "AI Copilot Session",
            "session_title": f"Copilot — {valid_case}" if valid_case else "Cuộc hội thoại mới",
            "user": resolved_user,
            "trade_case": valid_case,
            "status": "Active",
            "active_question": "",
            "supplements_json": "[]",
            "pending_questions_json": "[]",
            "last_facts_json": "{}",
            "last_active_at": now_datetime(),
        }
    )
    doc.insert(ignore_permissions=True)
    frappe.db.commit()
    return doc


def reset_session(
    case_id: Optional[str] = None,
    session_id: Optional[str] = None,
    user: Optional[str] = None,
):
    """Start a clean isolated session with its own fresh memory without destroying other conversations."""
    resolved_user = user or _current_user()
    valid_case = case_id if (case_id and frappe.db.exists("Trade Case", case_id)) else None

    if session_id and frappe.db.exists("AI Copilot Session", session_id):
        cur = frappe.get_doc("AI Copilot Session", session_id)
        if not (cur.get("messages") or []):
            cur.trade_case = valid_case
            cur.session_title = f"Copilot — {valid_case}" if valid_case else "Cuộc hội thoại mới"
            cur.active_question = ""
            cur.supplements_json = "[]"
            cur.pending_questions_json = "[]"
            cur.last_facts_json = "{}"
            cur.last_active_at = now_datetime()
            cur.flags.ignore_version = True
            cur.save(ignore_permissions=True)
            for dup_name in _find_empty_active_sessions(resolved_user):
                if dup_name != cur.name:
                    try:
                        frappe.delete_doc("AI Copilot Session", dup_name, ignore_permissions=True, force=True)
                    except Exception:
                        pass
            frappe.db.commit()
            return cur
        frappe.db.set_value("AI Copilot Session", session_id, "status", "Archived", update_modified=False)
        frappe.db.commit()

    return create_new_session(case_id=valid_case, user=resolved_user)


def get_working_state(session_doc) -> Dict[str, Any]:
    return {
        "active_question": str(session_doc.get("active_question") or ""),
        "supplements": _loads_json(session_doc.get("supplements_json"), []),
        "pending_questions": _loads_json(session_doc.get("pending_questions_json"), []),
        "last_facts": _loads_json(session_doc.get("last_facts_json"), {}),
    }


def get_sliding_window(session_doc, max_messages: int = SLIDING_WINDOW_TURNS) -> List[Dict[str, str]]:
    """Return the last N messages formatted for LLM/router context."""
    rows = list(session_doc.get("messages") or [])[-max_messages:]
    out: List[Dict[str, str]] = []
    for row in rows:
        out.append(
            {
                "role": str(row.get("role") or "user"),
                "content": str(row.get("content") or "")[:1200],
            }
        )
    return out


def save_turn(
    session_doc,
    *,
    user_message: str,
    assistant_html: str,
    route_used: str,
    confidence: float,
    turn_action: str,
    thinking: str,
    sources: List[Dict[str, Any]],
    working_state: Dict[str, Any],
    cache_hit: bool = False,
    elapsed_ms: float = 0.0,
) -> str:
    """Append user + assistant messages and persist updated Working State into MariaDB.

    Always reloads a fresh snapshot right before saving and retries on MariaDB 1020
    (optimistic concurrency / REPEATABLE READ snapshot drift after long HTTP calls).
    """
    session_name = getattr(session_doc, "name", None)
    case_id = getattr(session_doc, "trade_case", None)
    user = getattr(session_doc, "user", None) or _current_user()
    last_err: Optional[Exception] = None

    for attempt in range(3):
        try:
            # Close any stale read-only transaction before fetching the latest row version
            if attempt > 0:
                frappe.db.rollback()
            else:
                frappe.db.commit()

            if session_name and frappe.db.exists("AI Copilot Session", session_name):
                doc = frappe.get_doc("AI Copilot Session", session_name)
            else:
                doc = get_or_create_session(case_id=case_id, session_id=None, user=user)
                session_name = doc.name

            ts = now_datetime()
            doc.append(
                "messages",
                {
                    "role": "user",
                    "content": user_message,
                    "route_used": route_used,
                    "confidence": round(float(confidence or 0.0), 4),
                    "turn_action": turn_action,
                    "timestamp": ts,
                },
            )
            doc.append(
                "messages",
                {
                    "role": "assistant",
                    "content": assistant_html,
                    "route_used": route_used,
                    "confidence": round(float(confidence or 0.0), 4),
                    "turn_action": turn_action,
                    "cache_hit": 1 if cache_hit else 0,
                    "elapsed_ms": round(float(elapsed_ms or 0.0), 1),
                    "thinking": thinking,
                    "sources_json": json.dumps(sources or [], ensure_ascii=False, default=str),
                    "timestamp": ts,
                },
            )

            doc.active_question = str(working_state.get("active_question") or "")[:1000]
            doc.supplements_json = json.dumps(working_state.get("supplements") or [], ensure_ascii=False)
            doc.pending_questions_json = json.dumps(
                working_state.get("pending_questions") or [], ensure_ascii=False
            )
            doc.last_facts_json = json.dumps(
                working_state.get("last_facts") or {}, ensure_ascii=False, default=str
            )
            doc.last_route = route_used
            doc.last_active_at = ts

            if len(doc.messages) <= 2 and user_message:
                prefix = f"[{doc.trade_case}] " if doc.trade_case else ""
                doc.session_title = (prefix + user_message.strip())[:120]

            doc.flags.ignore_version = True
            doc.save(ignore_permissions=True)
            frappe.db.commit()
            return doc.name
        except Exception as exc:
            last_err = exc
            msg = str(exc)
            retryable = (
                "1020" in msg
                or "Record has changed since last read" in msg
                or "TimestampMismatchError" in type(exc).__name__
                or "Deadlock" in msg
            )
            if retryable and attempt < 2:
                logger.info("Retrying save_turn (%s/3) after concurrency error: %s", attempt + 1, exc)
                continue
            raise

    if last_err is not None:
        raise last_err
    return str(session_name or "")


def serialize_session(session_doc) -> Dict[str, Any]:
    """Serialize session metadata, working state, and message history for Web UI restoration."""
    msgs = []
    for row in session_doc.get("messages") or []:
        msgs.append(
            {
                "role": row.get("role"),
                "content": row.get("content") or "",
                "route": row.get("route_used") or "",
                "confidence": float(row.get("confidence") or 0.0),
                "turn_action": row.get("turn_action") or "",
                "cache_hit": bool(row.get("cache_hit")),
                "elapsed_ms": float(row.get("elapsed_ms") or 0.0),
                "thinking": row.get("thinking") or "",
                "sources": _loads_json(row.get("sources_json"), []),
                "timestamp": str(row.get("timestamp") or ""),
            }
        )
    return {
        "session_id": session_doc.name,
        "session_title": session_doc.session_title,
        "case_id": session_doc.trade_case,
        "last_route": session_doc.last_route,
        "working_state": get_working_state(session_doc),
        "messages": msgs,
    }


def list_sessions(
    user: Optional[str] = None,
    limit: int = 25,
    search: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """List persisted AI Copilot Sessions for the sidebar (most recent non-empty first)."""
    resolved_user = user or _current_user()
    lim = max(1, min(int(limit or 25), 50))
    params: Dict[str, Any] = {"user": resolved_user, "lim": lim}
    where_parts = ["s.user = %(user)s"]
    if search and str(search).strip():
        params["q"] = f"%{str(search).strip()}%"
        where_parts.append("(s.session_title LIKE %(q)s OR IFNULL(s.trade_case, '') LIKE %(q)s OR IFNULL(s.active_question, '') LIKE %(q)s)")

    rows = frappe.db.sql(
        f"""
        SELECT
            s.name AS session_id,
            s.session_title,
            s.trade_case AS case_id,
            s.last_route,
            s.status,
            s.last_active_at,
            s.modified,
            COUNT(m.name) AS message_count
        FROM `tabAI Copilot Session` s
        LEFT JOIN `tabAI Copilot Message` m ON m.parent = s.name
        WHERE {' AND '.join(where_parts)}
        GROUP BY s.name
        HAVING COUNT(m.name) > 0
        ORDER BY COALESCE(s.last_active_at, s.modified) DESC
        LIMIT %(lim)s
        """,
        params,
        as_dict=True,
    )
    out = []
    for r in rows:
        out.append(
            {
                "session_id": r["session_id"],
                "session_title": r["session_title"] or r["session_id"],
                "case_id": r["case_id"] or "",
                "last_route": r["last_route"] or "",
                "status": r["status"] or "Active",
                "message_count": int(r["message_count"] or 0),
                "last_active_at": str(r["last_active_at"] or r["modified"] or ""),
            }
        )
    return out


def delete_session(session_id: str, user: Optional[str] = None) -> bool:
    """Delete a persisted AI Copilot Session owned by the current user."""
    if not session_id or not frappe.db.exists("AI Copilot Session", session_id):
        return False
    resolved_user = user or _current_user()
    owner_user = frappe.db.get_value("AI Copilot Session", session_id, "user")
    if owner_user != resolved_user and resolved_user != "Administrator":
        return False
    frappe.delete_doc("AI Copilot Session", session_id, ignore_permissions=True, force=True)
    frappe.db.commit()
    return True
