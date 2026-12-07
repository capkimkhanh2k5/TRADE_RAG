"""
Generate realistic M1-M3 PDF fixtures across all 5 demo Trade Cases (IMP-2026-00011..00015)
and attach them as real Frappe File records in MariaDB, plus seed M2 Free-time Guardian states.

Usage (host - generate PDFs only):
    python scripts/seed_m1_m2_m3_demo.py --pdfs-only

Usage (inside Frappe container - attach PDFs to DB & seed M2 48h/expired states):
    docker cp scripts/seed_m1_m2_m3_demo.py logistics_erpnext_rag-backend-1:/tmp/seed_m1_m2_m3_demo.py
    docker exec -w /home/frappe/frappe-bench/sites logistics_erpnext_rag-backend-1 /home/frappe/frappe-bench/env/bin/python /tmp/seed_m1_m2_m3_demo.py --apply-db --fixtures-dir /tmp/m1_m3_fixtures
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Tuple


def _build_pdf(path: Path, commands: List[str]) -> bytes:
    stream = "\n".join(commands).encode("latin-1")
    objs = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> >>\nendobj\n",
        f"4 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        b"6 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n",
    ]
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = []
    for obj in objs:
        offsets.append(len(pdf))
        pdf.extend(obj)
    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets:
        pdf.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    pdf.extend(f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii"))
    raw = bytes(pdf)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return raw


def _esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _t(x: int, y: int, s: str, bold: bool = False, size: int = 10) -> str:
    font = "/F2" if bold else "/F1"
    return f"BT {font} {size} Tf {x} {y} Td ({_esc(s)}) Tj ET"


def _ln(x1: int, y1: int, x2: int, y2: int) -> str:
    return f"0.6 w {x1} {y1} m {x2} {y2} l S"


CASE_PROFILES: Dict[str, Dict] = {
    "IMP-2026-00011": {
        "trade_type": "Import",
        "partner": "Tokyo Optical Precision Corp.",
        "origin": "Tokyo Narita (NRT), Japan",
        "dest": "Hanoi Noi Bai (HAN), Vietnam",
        "mode": "Air",
        "incoterm": "CIF",
        "goods": "Optical Laser Measuring Instrument OP-900",
        "qty": "50 Sets",
        "packages": "10 Cartons",
        "gw": "1,250 kg",
        "nw": "1,100 kg",
        "cbm": "4.20 CBM",
        "amount": "USD 45,000.00",
        "ref_no": "SC-2026-889",
        "hs": "9031.80.00",
        "carrier": "ANA Cargo / NH-857",
        "co_form": "Form AJ (Japan-ASEAN)",
    },
    "IMP-2026-00012": {
        "trade_type": "Import",
        "partner": "Shanghai NetComm Technologies Co., Ltd.",
        "origin": "Shanghai Port, China",
        "dest": "Da Nang Port, Vietnam",
        "mode": "Ocean",
        "incoterm": "FOB",
        "goods": "Enterprise 5G Network Router NR-5000",
        "qty": "200 Units",
        "packages": "40 Cartons",
        "gw": "3,200 kg",
        "nw": "2,950 kg",
        "cbm": "12.50 CBM",
        "amount": "USD 100,000.00",
        "ref_no": "SC-2026-902",
        "hs": "8517.62.21",
        "carrier": "COSCO / COSU8192044",
        "co_form": "Form E (China-ASEAN)",
        "bl_mismatch": True,  # Deliberate minor mismatch: 38 Cartons, 3,050 kg, 11.80 CBM
    },
    "IMP-2026-00013": {
        "trade_type": "Export",
        "partner": "SunPower California LLC",
        "origin": "Da Nang Tien Sa Port, Vietnam",
        "dest": "Port of Los Angeles, USA",
        "mode": "Ocean",
        "incoterm": "FOB",
        "goods": "Monocrystalline Solar Panel 550W",
        "qty": "120 Units",
        "packages": "20 Pallets",
        "gw": "3,400 kg",
        "nw": "3,150 kg",
        "cbm": "18.00 CBM",
        "amount": "USD 72,000.00",
        "ref_no": "SC-EXP-2026-901",
        "hs": "8541.43.00",
        "carrier": "MAERSK / MSKU9011220",
        "co_form": "Form B (Non-Preferential)",
    },
    "IMP-2026-00014": {
        "trade_type": "Import",
        "partner": "Busan Precision Bearing Co.",
        "origin": "Busan Port, South Korea",
        "dest": "Hai Phong Port, Vietnam",
        "mode": "Ocean",
        "incoterm": "CIF",
        "goods": "Industrial High-Speed Ball Bearings",
        "qty": "1,000 Pcs",
        "packages": "25 Wooden Cases",
        "gw": "4,800 kg",
        "nw": "4,500 kg",
        "cbm": "9.60 CBM",
        "amount": "USD 80,000.00",
        "ref_no": "SC-2026-914",
        "hs": "8482.10.00",
        "carrier": "HMM / HDMU5510291",
        "co_form": "Form VK (Korea-Vietnam)",
    },
    "IMP-2026-00015": {
        "trade_type": "Export",
        "partner": "Tokyo Solar Distribution Inc.",
        "origin": "Tan Son Nhat Airport (SGN), Vietnam",
        "dest": "Tokyo Narita (NRT), Japan",
        "mode": "Air",
        "incoterm": "FOB",
        "goods": "Grid-Tie Solar Inverter 10kW",
        "qty": "100 Units",
        "packages": "20 Cartons",
        "gw": "1,850 kg",
        "nw": "1,700 kg",
        "cbm": "7.40 CBM",
        "amount": "USD 96,000.00",
        "ref_no": "SC-EXP-2026-915",
        "hs": "8504.40.90",
        "carrier": "Vietnam Airlines Cargo / VN-300",
        "co_form": "Form VJ (Vietnam-Japan)",
    },
}

DOC_TITLES = {
    "DOC-SC": "INTERNATIONAL SALES CONTRACT",
    "DOC-CI": "COMMERCIAL INVOICE",
    "DOC-PL": "PACKING LIST",
    "DOC-BL": "BILL OF LADING (ORIGINAL)",
    "DOC-AWB": "AIR WAYBILL (MAWB)",
    "DOC-DO": "DELIVERY ORDER (D/O)",
    "DOC-INS": "CARGO INSURANCE POLICY",
    "DOC-CUS-IMP": "IMPORT CUSTOMS DECLARATION (VNACCS)",
    "DOC-CUS-EXP": "EXPORT CUSTOMS DECLARATION (VNACCS)",
    "DOC-CO": "CERTIFICATE OF ORIGIN",
    "DOC-BKG": "CARRIER BOOKING CONFIRMATION",
}


def _generate_doc_pdf(out_path: Path, case_id: str, doc_code: str, doc_no: str, profile: Dict) -> None:
    title = DOC_TITLES.get(doc_code, doc_code)
    is_bl_mismatch = doc_code == "DOC-BL" and profile.get("bl_mismatch")
    pkgs = "38 Cartons" if is_bl_mismatch else profile["packages"]
    gw = "3,050.00 kg" if is_bl_mismatch else profile["gw"]
    cbm = "11.80 CBM" if is_bl_mismatch else profile["cbm"]
    seller = profile["partner"] if profile["trade_type"] == "Import" else "Cap Khanh Logistics Co., Ltd. (Vietnam)"
    buyer = "Cap Khanh Logistics Co., Ltd. (Vietnam)" if profile["trade_type"] == "Import" else profile["partner"]

    cmds = [
        _t(165, 790, title, True, 14),
        _t(165, 772, f"Document No.: {doc_no}  |  Case Ref.: {case_id}  |  Contract: {profile['ref_no']}", False, 9),
        _ln(50, 760, 545, 760),
        _t(50, 740, f"SELLER / EXPORTER: {seller}", True, 9),
        _t(50, 724, f"BUYER / CONSIGNEE: {buyer}", True, 9),
        _t(50, 708, f"Trade Type: {profile['trade_type']}  |  Mode: {profile['mode']}  |  Incoterm: {profile['incoterm']}", False, 9),
        _t(50, 694, f"POL: {profile['origin']}  |  POD: {profile['dest']}", False, 9),
        _t(50, 680, f"Carrier / Vessel / Flight: {profile['carrier']}", False, 9),
        _ln(50, 666, 545, 666),
        _t(55, 650, "HS Code", True, 9),
        _t(125, 650, "Description of Goods", True, 9),
        _t(345, 650, "Qty", True, 9),
        _t(415, 650, "Packages", True, 9),
        _t(490, 650, "Gross Wt", True, 9),
        _ln(50, 642, 545, 642),
        _t(55, 625, profile["hs"], False, 9),
        _t(125, 625, profile["goods"], False, 9),
        _t(345, 625, profile["qty"], False, 9),
        _t(415, 625, pkgs, False, 9),
        _t(490, 625, gw, False, 9),
        _ln(50, 608, 545, 608),
        _t(55, 590, f"TOTAL PACKAGES: {pkgs}  |  NET WEIGHT: {profile['nw']}  |  GROSS WEIGHT: {gw}  |  VOLUME: {cbm}", True, 9),
    ]
    if doc_code in ("DOC-SC", "DOC-CI", "DOC-INS", "DOC-CUS-IMP", "DOC-CUS-EXP"):
        cmds.append(_t(55, 570, f"TOTAL DECLARED / INVOICE AMOUNT: {profile['amount']}", True, 10))
    if doc_code == "DOC-CO":
        cmds.append(_t(55, 570, f"ORIGIN CRITERIA: {profile['co_form']} - Wholly Obtained / Substantial Transformation", True, 9))
    if doc_code in ("DOC-CUS-IMP", "DOC-CUS-EXP"):
        cmds.append(_t(55, 550, f"CUSTOMS CHANNEL: Cleared / Registered  |  HS Code Verified: {profile['hs']}", False, 9))
    if doc_code == "DOC-INS":
        cmds.append(_t(55, 550, "INSURED VALUE: 110% of CIF Value under Institute Cargo Clauses (A)", False, 9))
    if doc_code == "DOC-DO":
        cmds.append(_t(55, 550, "RELEASE INSTRUCTION: Release cargo to Consignee upon customs clearance.", False, 9))
    cmds.extend([
        _ln(50, 515, 545, 515),
        _t(55, 495, "Issued & Certified by Authorized Party", True, 9),
    ])
    _build_pdf(out_path, cmds)


def generate_all_pdfs(out_dir: Path) -> List[Tuple[str, str, str, Path]]:
    """Generate standalone contract fixtures + full multi-type PDF pack across all 5 demo cases."""
    generated: List[Tuple[str, str, str, Path]] = []

    # Keep standalone M1 Export Contract in test/fixtures/
    _generate_doc_pdf(out_dir / "sample_contract_export.pdf", "IMP-2026-00015", "DOC-SC", "SC-EXP-2026-901", CASE_PROFILES["IMP-2026-00015"])

    pack_dir = out_dir / "demo_pack"
    doc_codes_by_case = {
        "IMP-2026-00011": ["DOC-SC", "DOC-CI", "DOC-PL", "DOC-AWB", "DOC-DO", "DOC-INS", "DOC-CUS-IMP", "DOC-CO"],
        "IMP-2026-00012": ["DOC-SC", "DOC-CI", "DOC-PL", "DOC-BL", "DOC-DO", "DOC-CUS-IMP"],  # DOC-CO intentionally missing
        "IMP-2026-00013": ["DOC-SC", "DOC-CI", "DOC-PL", "DOC-BKG", "DOC-INS", "DOC-CUS-EXP", "DOC-CO"],  # DOC-BL intentionally missing
        "IMP-2026-00014": ["DOC-SC", "DOC-CI", "DOC-PL", "DOC-BL", "DOC-DO", "DOC-INS", "DOC-CUS-IMP", "DOC-CO"],
        "IMP-2026-00015": ["DOC-SC", "DOC-CI", "DOC-PL", "DOC-BKG", "DOC-AWB", "DOC-CUS-EXP", "DOC-CO"],
    }

    for case_id, codes in doc_codes_by_case.items():
        prof = CASE_PROFILES[case_id]
        suffix = case_id.split("-")[-1]
        for code in codes:
            short = code.replace("DOC-", "").lower()
            doc_no = f"{code.replace('DOC-', '')}-2026-{suffix}"
            fname = f"{case_id}_{short}.pdf"
            p = pack_dir / fname
            _generate_doc_pdf(p, case_id, code, doc_no, prof)
            generated.append((case_id, code, doc_no, p))

    return generated


def apply_to_frappe_db(fixtures_dir: Path) -> None:
    import frappe  # type: ignore
    from frappe.utils.file_manager import save_file  # type: ignore
    from logistics_wizard.exception_engine.api import scheduled_evaluate_all_active_cases  # type: ignore
    from logistics_wizard.predictive_guardian import get_shipment_predictive_and_guardian  # type: ignore

    generated = generate_all_pdfs(fixtures_dir)

    frappe.init(site="logistics.local", sites_path="/home/frappe/frappe-bench/sites")
    frappe.connect()
    frappe.flags.skip_auto_ocr = True
    try:
        attached = 0
        for case_id, doc_code, doc_no, pdf_path in generated:
            tdoc_name = frappe.db.get_value(
                "Trade Document",
                {"trade_case": case_id, "document_code": doc_code},
                "name",
            )
            if not tdoc_name:
                continue
            file_doc = save_file(
                pdf_path.name,
                pdf_path.read_bytes(),
                "Trade Document",
                tdoc_name,
                is_private=1,
                df="file_url",
            )
            target_status = "Verified" if case_id in ("IMP-2026-00011", "IMP-2026-00014", "IMP-2026-00015") else "Received"
            frappe.db.set_value(
                "Trade Document",
                tdoc_name,
                {
                    "file_url": file_doc.file_url,
                    "document_number": doc_no,
                    "status": target_status,
                },
            )
            attached += 1

        # Keep intentional minor gaps on S2 (missing C/O) and S3 (missing B/L)
        for miss_case, miss_code in (("IMP-2026-00012", "DOC-CO"), ("IMP-2026-00013", "DOC-BL")):
            td = frappe.db.get_value("Trade Document", {"trade_case": miss_case, "document_code": miss_code}, "name")
            if td:
                frappe.db.set_value("Trade Document", td, {"file_url": None, "status": "Missing"})

        # Seed M2 Free-time Guardian states:
        now_utc = datetime.now(timezone.utc)
        if frappe.db.exists("Shipment Tracking", "SHP-IMP-2026-00013"):
            frappe.db.set_value(
                "Shipment Tracking",
                "SHP-IMP-2026-00013",
                {"ata": (now_utc - timedelta(days=4)).strftime("%Y-%m-%d"), "free_days_dem": 5},
            )
        if frappe.db.exists("Shipment Tracking", "ST-2026-00003"):
            frappe.db.set_value(
                "Shipment Tracking",
                "ST-2026-00003",
                {"ata": (now_utc - timedelta(days=7)).strftime("%Y-%m-%d"), "free_days_dem": 5},
            )

        frappe.db.commit()
        scan_res = scheduled_evaluate_all_active_cases()
        g13 = get_shipment_predictive_and_guardian("SHP-IMP-2026-00013")
        g03 = get_shipment_predictive_and_guardian("ST-2026-00003")
        frappe.db.commit()
        print(f"[OK] Generated & attached {attached} real PDFs across 5 Trade Cases.")
        print(f"[OK] M2 SHP-IMP-2026-00013: {g13.get('free_time_guardian', {}).get('status')}")
        print(f"[OK] M2 ST-2026-00003: {g03.get('free_time_guardian', {}).get('status')}")
        print(f"[OK] Exception scan: {scan_res}")
    finally:
        frappe.flags.skip_auto_ocr = False
        frappe.destroy()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdfs-only", action="store_true")
    parser.add_argument("--apply-db", action="store_true")
    parser.add_argument("--fixtures-dir", default="test/fixtures")
    args = parser.parse_args()

    out = Path(args.fixtures_dir)
    if args.pdfs_only:
        created = generate_all_pdfs(out)
        print(f"[OK] Generated {len(created)} demo_pack PDFs + sample_contract_export.pdf in {out}")
    if args.apply_db:
        apply_to_frappe_db(out)
