"""Prepare P0 + P1 demo data on Frappe site `logistics.local`.

Idempotent execution across 5 blocks:
  2.1: 5 department users + assigned_to on Action Items/Exceptions + 2 Escalated Critical cases
  2.2: Fix 6 mismatched Customs Declarations (CDEC-2026-00009..00014) + Trade Cases + Yellow lane
  2.3: Generate valid PDF files on disk for all 77 Trade Document file_urls + File records + sample OCR + Cross-Check
  2.4: Submit PR (MAT-PRE-2026-00004), sync & submit Landed Cost Voucher, VAT 1331 row, Export Stock+SO+SI
  2.5: Enrich Shipment Tracking (delay 5-6d, is_stale, ATA near DEM) + Incoterms (EXW/DDP) + spread dates for today/30d/all
"""

import json
import os
import traceback
from datetime import datetime

import frappe
from frappe.utils import add_days, now_datetime, today

USD_VND_FX = 25400.0


def build_clean_pdf_bytes(title: str, lines: list[str]) -> bytes:
    """Create a valid minimal single-page PDF 1.4 containing ASCII-clean business lines."""
    def esc(text: str) -> str:
        clean = "".join(ch if 32 <= ord(ch) < 127 else " " for ch in str(text or ""))
        return clean.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    content_parts = [
        "BT",
        "/F1 13 Tf",
        "48 760 Td",
        f"({esc(title[:90])}) Tj",
        "/F1 10 Tf",
        "0 -22 Td",
    ]
    for line in lines[:34]:
        content_parts.append(f"({esc(line[:95])}) Tj")
        content_parts.append("0 -16 Td")
    content_parts.append("ET")
    stream = "\n".join(content_parts).encode("ascii", errors="replace")

    objs = [
        b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
        b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
        b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >> endobj\n",
        f"4 0 obj << /Length {len(stream)} >> stream\n".encode("ascii") + stream + b"\nendstream endobj\n",
        b"5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n",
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
    pdf.extend(
        f"trailer << /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(pdf)


def step_2_1_users_and_routing():
    print("\n=== KHỐI 2.1: TẠO 5 NHÂN SỰ PHÒNG BAN & PHÂN CÔNG SỰ CỐ / ACTION ITEMS ===")
    staff = [
        ("logistics@capkhanh.local", "Nguyễn", "Minh Quân", ["Purchase User", "Stock User"]),
        ("customs@capkhanh.local", "Trần", "Thu Hà", ["Purchase User", "Sales User"]),
        ("warehouse@capkhanh.local", "Lê", "Hoàng Nam", ["Stock User", "Stock Manager"]),
        ("accounting@capkhanh.local", "Phạm", "Ngọc Lan", ["Accounts User", "Accounts Manager"]),
        ("purchasing@capkhanh.local", "Võ", "Đức Anh", ["Purchase User", "Purchase Manager"]),
    ]
    created_users = 0
    for email, first, last, roles in staff:
        if not frappe.db.exists("User", email):
            u = frappe.get_doc({
                "doctype": "User",
                "email": email,
                "first_name": first,
                "last_name": last,
                "enabled": 1,
                "user_type": "System User",
                "send_welcome_email": 0,
            })
            for r in roles:
                u.append("roles", {"role": r})
            u.insert(ignore_permissions=True)
            created_users += 1
        else:
            frappe.db.set_value("User", email, "enabled", 1, update_modified=False)

    dept_map = {
        "Logistics": ("logistics@capkhanh.local", "Nguyễn Minh Quân"),
        "Customs": ("customs@capkhanh.local", "Trần Thu Hà"),
        "Warehouse": ("warehouse@capkhanh.local", "Lê Hoàng Nam"),
        "Accounting": ("accounting@capkhanh.local", "Phạm Ngọc Lan"),
        "Purchasing": ("purchasing@capkhanh.local", "Võ Đức Anh"),
    }

    # Assign Trade Action Items (uses owner_user & owner_name)
    ai_updated = 0
    for ai in frappe.get_all("Trade Action Item", fields=["name", "department", "owner_user"]):
        target_user, target_name = dept_map.get(ai.department) or dept_map["Logistics"]
        if not ai.owner_user:
            frappe.db.set_value(
                "Trade Action Item",
                ai.name,
                {"owner_user": target_user, "owner_name": target_name},
                update_modified=False,
            )
            ai_updated += 1

    # Assign Open Shipment Exceptions by department & escalate 2 critical demo exceptions
    ex_assigned = 0
    for ex in frappe.get_all("Shipment Exception", filters={"status": "Open"}, fields=["name", "department", "assigned_to"]):
        target_user, _ = dept_map.get(ex.department) or dept_map["Logistics"]
        vals = {}
        if not ex.assigned_to:
            vals["assigned_to"] = target_user
        if not ex.department:
            vals["department"] = "Logistics"
        if vals:
            frappe.db.set_value("Shipment Exception", ex.name, vals, update_modified=False)
            ex_assigned += 1

    escalated = []
    for tc_id in ("IMP-2026-0003", "EXP-2026-0001"):
        cands = frappe.get_all(
            "Shipment Exception",
            filters={"trade_case": tc_id, "status": ["in", ["Open", "Escalated"]]},
            fields=["name", "severity"],
            order_by="raised_at desc",
        )
        cands.sort(key=lambda r: 0 if r.severity == "Critical" else 1)
        if cands:
            frappe.db.set_value(
                "Shipment Exception",
                cands[0].name,
                {
                    "escalation_level": 1,
                    "escalated_to": "capkimkhanh@gmail.com",
                    "escalated_at": now_datetime(),
                    "status": "Escalated",
                },
                update_modified=False,
            )
            escalated.append(cands[0].name)

    frappe.db.commit()
    print(f"Users created: {created_users} | Action Items assigned: {ai_updated} | Exceptions assigned: {ex_assigned} | Escalated: {escalated}")


def step_2_2_fix_customs_hs_and_lanes():
    print("\n=== KHỐI 2.2: SỬA 6 TỜ KHAI LỆCH MÃ HS & THÊM LUỒNG VÀNG (YELLOW) ===")
    fixes = [
        (
            "TC-2026-00004",
            "CDEC-2026-00009",
            "Nhập khẩu trang sức bạc 925 Pandora Jewelry (Lô bổ sung)",
            "7113.11.90",
            "GIR 1 & Chú giải Chương 71 TT31/2022/TT-BTC — Đồ trang sức bằng bạc 925 (Pandora Jewelry Ltd)",
        ),
        (
            "TC-2026-00005",
            "CDEC-2026-00010",
            "Nhập khẩu điện thoại thông minh iPhone 16 Pro Max (Đợt 2)",
            "8517.13.00",
            "GIR 1 & Phân nhóm 8517.13 TT31/2022/TT-BTC — Điện thoại thông minh (Apple Inc.)",
        ),
        (
            "TC-2026-00006",
            "CDEC-2026-00011",
            "Nhập khẩu điện thoại iPhone 16 Pro Max (Tuyến biển CIF)",
            "8517.13.00",
            "GIR 1 & Phân nhóm 8517.13 TT31/2022/TT-BTC — Điện thoại thông minh (Apple Inc.)",
        ),
        (
            "TC-2026-00007",
            "CDEC-2026-00012",
            "Nhập khẩu thiết bị định tuyến lõi 5G Enterprise (Shanghai NetComm)",
            "8517.62.99",
            "GIR 1 & Phân nhóm 8517.62 TT31/2022/TT-BTC — Máy thu, biến đổi và truyền dữ liệu mạng (Shanghai NetComm)",
        ),
        (
            "TC-2026-00008",
            "CDEC-2026-00013",
            "Nhập khẩu vòng bi trục chính CNC độ chính xác cao P4 (Busan)",
            "8482.10.00",
            "GIR 1 & Nhóm 84.82 TT31/2022/TT-BTC — Ổ bi cầu chính xác (Busan Precision Bearing Co.)",
        ),
        (
            "TC-2026-00009",
            "CDEC-2026-00014",
            "Nhập khẩu hệ thống cảm biến đo quang học X1 (Tokyo Optical)",
            "9031.80.00",
            "GIR 1 & Nhóm 90.31 TT31/2022/TT-BTC — Dụng cụ đo lường, kiểm tra quang học (Tokyo Optical)",
        ),
        (
            "TC-2026-00010",
            "CDEC-2026-00015",
            "Nhập khẩu lô điện thoại iPhone 16 Pro Max (Đợt 3 - Kiểm tra chi phí)",
            "8517.13.00",
            "GIR 1 & Phân nhóm 8517.13 TT31/2022/TT-BTC — Điện thoại thông minh (Apple Inc.)",
        ),
    ]

    for tc_id, cd_id, title, hs_code, legal_basis in fixes:
        frappe.db.set_value("Trade Case", tc_id, "case_title", title, update_modified=False)
        frappe.db.set_value(
            "Customs Declaration",
            cd_id,
            {
                "primary_hs_code": hs_code,
                "hs_approval_summary": f"Approved ({hs_code})",
            },
            update_modified=False,
        )
        cd = frappe.get_doc("Customs Declaration", cd_id)
        for row in cd.items:
            frappe.db.set_value(
                "Customs Declaration Item",
                row.name,
                {
                    "suggested_hs_code": hs_code,
                    "approved_hs_code": hs_code,
                    "hs_approval_status": "Approved",
                    "hs_legal_basis": legal_basis,
                },
                update_modified=False,
            )

    # Set IMP-2026-0004 / CDEC-2026-00016 to Yellow lane (Green / Yellow / Red full coverage)
    frappe.db.set_value(
        "Customs Declaration",
        "CDEC-2026-00016",
        {"customs_lane": "Yellow", "workflow_status": "Processing"},
        update_modified=False,
    )
    frappe.db.set_value("Trade Case", "IMP-2026-0004", "customs_lane", "Yellow", update_modified=False)

    frappe.db.commit()
    print(f"Synced HS & titles on {len(fixes)} cases/declarations; set CDEC-2026-00016 (IMP-2026-0004) to Yellow lane.")


def step_2_3_real_pdfs_and_ocr():
    print("\n=== KHỐI 2.3: TẠO 77 FILE PDF THẬT + BẢN GHI FILE + OCR & 3-WAY CROSS-CHECK MẪU ===")
    public_files_dir = frappe.get_site_path("public", "files")
    os.makedirs(public_files_dir, exist_ok=True)

    tds = frappe.get_all(
        "Trade Document",
        filters={"file_url": ["is", "set"]},
        fields=["name", "trade_case", "document_code", "document_name", "status", "file_url"],
    )

    tc_cache = {
        tc.name: tc
        for tc in frappe.get_all(
            "Trade Case",
            fields=["name", "case_title", "trade_type", "supplier", "customer", "incoterm", "shipping_mode", "origin_port", "destination_port", "order_amount", "currency", "purchase_order", "sales_order"],
        )
    }
    po_items_cache = {}
    for tc_id, tc in tc_cache.items():
        if tc.purchase_order and frappe.db.exists("Purchase Order Item", {"parent": tc.purchase_order}):
            po_items_cache[tc_id] = frappe.get_all(
                "Purchase Order Item",
                filters={"parent": tc.purchase_order},
                fields=["item_code", "item_name", "qty", "uom", "rate", "amount"],
            )
        elif tc.sales_order and frappe.db.exists("Sales Order Item", {"parent": tc.sales_order}):
            po_items_cache[tc_id] = frappe.get_all(
                "Sales Order Item",
                filters={"parent": tc.sales_order},
                fields=["item_code", "item_name", "qty", "uom", "rate", "amount"],
            )
        else:
            po_items_cache[tc_id] = []

    files_written = 0
    file_records_created = 0
    for td in tds:
        url = (td.file_url or "").strip()
        if not url.startswith("/files/"):
            continue
        fname = os.path.basename(url)
        disk_path = os.path.join(public_files_dir, fname)
        tc = tc_cache.get(td.trade_case)
        items = po_items_cache.get(td.trade_case) or []
        party = (tc.supplier or tc.customer or "Partner") if tc else "Partner"
        amt = float(tc.order_amount or 50000.0) if tc else 50000.0
        cur = (tc.currency or "USD") if tc else "USD"
        qty_total = sum(float(i.qty or 0) for i in items) or 100.0
        gross_kg = round(qty_total * 1.45 + 120.0, 2)
        net_kg = round(qty_total * 1.30 + 95.0, 2)
        cbm = round(max(1.2, qty_total * 0.04), 2)

        pdf_lines = [
            f"Document ID: {td.name}  |  Code: {td.document_code}",
            f"Document Name: {td.document_name}",
            f"Trade Case: {td.trade_case} ({tc.trade_type if tc else 'Import'})",
            f"Ref Order: {(tc.purchase_order or tc.sales_order or 'N/A') if tc else 'N/A'}",
            f"Party: {party}",
            f"Incoterm / Mode: {(tc.incoterm + ' / ' + tc.shipping_mode) if tc else 'CIF / Ocean'}",
            f"Route: {(tc.origin_port or 'Origin') if tc else 'Origin'} -> {(tc.destination_port or 'Destination') if tc else 'Destination'}",
            f"Invoice Value: {amt:,.2f} {cur}",
            f"Total Packages / Qty: {int(qty_total)} units",
            f"Gross Weight: {gross_kg} kg   |   Net Weight: {net_kg} kg   |   Volume: {cbm} CBM",
            "Container No: MSCU4928174   |   Seal No: VN882910",
            "--- Line Items ---",
        ]
        for idx, it in enumerate(items[:6], start=1):
            pdf_lines.append(
                f"  {idx}. {it.item_code} ({it.item_name[:38]}) | Qty: {it.qty} {it.uom} | Amt: {float(it.amount or 0):,.2f} {cur}"
            )
        pdf_bytes = build_clean_pdf_bytes(f"TRADE DOCUMENT: {td.document_code} - {td.trade_case}", pdf_lines)
        with open(disk_path, "wb") as f:
            f.write(pdf_bytes)
        files_written += 1

        if not frappe.db.exists("File", {"file_url": url}):
            fdoc = frappe.get_doc({
                "doctype": "File",
                "file_name": fname,
                "file_url": url,
                "attached_to_doctype": "Trade Document",
                "attached_to_name": td.name,
                "is_private": 0,
                "file_size": len(pdf_bytes),
            })
            fdoc.insert(ignore_permissions=True)
            file_records_created += 1

    # Pre-populate realistic OCR & run 3-way cross-check on IMP-2026-0001, IMP-2026-0004, IMP-2026-0005
    from logistics_wizard.document_engine.ocr_and_crosscheck import cross_check_trade_case_documents

    ocr_seeded = 0
    for tc_id in ("IMP-2026-0001", "IMP-2026-0004", "IMP-2026-0005"):
        tc = tc_cache.get(tc_id)
        items = po_items_cache.get(tc_id) or []
        qty_total = sum(float(i.qty or 0) for i in items) or 100.0
        gross_kg = round(qty_total * 1.45 + 120.0, 2)
        net_kg = round(qty_total * 1.30 + 95.0, 2)
        cbm = round(max(1.2, qty_total * 0.04), 2)
        amt = float(tc.order_amount or 50000.0)
        cur = tc.currency or "USD"

        ci_pl_bl = frappe.get_all(
            "Trade Document",
            filters={"trade_case": tc_id, "document_code": ["in", ["DOC-CI", "DOC-PL", "DOC-BL", "DOC-AWB"]], "file_url": ["is", "set"]},
            fields=["name", "document_code"],
        )
        for doc_row in ci_pl_bl:
            # Make IMP-2026-0004 have a tiny mismatch on PL weight if desired, or keep clean Matched on 0001/0004/0005
            extracted = {
                "document_code": doc_row.document_code,
                "packages": int(qty_total),
                "gross_weight_kg": gross_kg,
                "net_weight_kg": net_kg,
                "volume_cbm": cbm,
                "total_amount": amt,
                "currency": cur,
                "container_numbers": ["MSCU4928174"] if tc.shipping_mode == "Ocean" else [],
                "seals": ["VN882910"] if tc.shipping_mode == "Ocean" else [],
                "items": [{"item_code": it.item_code, "qty": float(it.qty or 0), "amount": float(it.amount or 0)} for it in items],
            }
            frappe.db.set_value(
                "Trade Document",
                doc_row.name,
                {
                    "ocr_status": "Extracted",
                    "ocr_extracted_json": json.dumps(extracted, ensure_ascii=False, indent=2),
                },
                update_modified=False,
            )
            ocr_seeded += 1
        try:
            cross_check_trade_case_documents(tc_id)
        except Exception as exc:
            print(f"Cross-check warning for {tc_id}: {exc}")

    frappe.db.commit()
    print(f"PDF files written: {files_written} | File docs created: {file_records_created} | Sample OCR seeded: {ocr_seeded}")


def step_2_4_erp_accounting_and_warehouse():
    print("\n=== KHỐI 2.4: HOÀN THIỆN PR + LANDED COST VOUCHER + EXPORT SALES INVOICE + WAREHOUSE ===")
    frappe.set_user("Administrator")

    # 1. Submit MAT-PRE-2026-00004 (if still Draft) -> ensure dedicated Submitted PO for TC-2026-00001 -> sync & submit LCV for TCS-TC-2026-00001
    pr_name = "MAT-PRE-2026-00004"
    pr = frappe.get_doc("Purchase Receipt", pr_name)
    if pr.docstatus == 0:
        tc1_po = frappe.db.get_value("Trade Case", "TC-2026-00001", "purchase_order")
        # PUR-ORD-2026-00008 is shared with In-Transit ST-2026-00002; give TC-2026-00001 its own Submitted PO so risk gate passes cleanly
        if tc1_po == "PUR-ORD-2026-00008" or not tc1_po:
            po_new = frappe.get_doc({
                "doctype": "Purchase Order",
                "supplier": "Apple Inc.",
                "company": "Cap Khanh Logistics",
                "transaction_date": "2026-09-12",
                "schedule_date": "2026-09-25",
                "currency": "USD",
                "conversion_rate": 25400.0,
                "buying_price_list": frappe.db.get_single_value("Buying Settings", "buying_price_list") or "Standard Buying",
                "items": [{
                    "item_code": "IPHONE-16-PROMAX",
                    "qty": 500.0,
                    "rate": 1100.0,
                    "warehouse": "Cat Lai Port - CK",
                    "schedule_date": "2026-09-25",
                }],
            })
            po_new.insert(ignore_permissions=True)
            po_new.submit()
            tc1_po = po_new.name
            frappe.db.set_value("Trade Case", "TC-2026-00001", "purchase_order", tc1_po, update_modified=False)
            frappe.db.set_value("Shipment Tracking", "ST-2026-00001", "purchase_order", tc1_po, update_modified=False)
            po_item_name = po_new.items[0].name
            pr.items[0].purchase_order = tc1_po
            pr.items[0].purchase_order_item = po_item_name
            print(f"Created dedicated Submitted PO for TC-2026-00001: {tc1_po}")
        pr.conversion_rate = pr.conversion_rate or 25400.0
        pr.plc_conversion_rate = pr.plc_conversion_rate or 25400.0
        pr.save(ignore_permissions=True)
        pr.submit()
        print(f"Submitted Purchase Receipt: {pr.name}")
    else:
        print(f"Purchase Receipt {pr.name} already docstatus={pr.docstatus}")

    frappe.db.set_value("Trade Warehouse Receipt", "TWHR-2026-00004", "purchase_receipt", pr_name, update_modified=False)

    for row in frappe.get_all("Trade Cost Item", filters={"parent": "TCS-TC-2026-00001"}, fields=["name", "expense_account", "service_provider", "invoice_date"]):
        vals = {}
        if not row.expense_account:
            vals["expense_account"] = "Expenses Included In Valuation - CK"
        if not row.service_provider:
            vals["service_provider"] = "Apple Inc."
        if not row.invoice_date:
            vals["invoice_date"] = "2026-09-20"
        if vals:
            frappe.db.set_value("Trade Cost Item", row.name, vals, update_modified=False)

    # Ensure conversion_rate=25400.0 across all USD Trade Cost Sheets & base amounts on Trade Cost Items
    tcs1_lcv = frappe.db.get_value("Trade Cost Sheet", "TCS-TC-2026-00001", "landed_cost_voucher")
    if tcs1_lcv and frappe.db.exists("Landed Cost Voucher", tcs1_lcv):
        lcv_old = frappe.get_doc("Landed Cost Voucher", tcs1_lcv)
        if lcv_old.docstatus == 1 and sum(float(t.amount or 0) for t in (lcv_old.taxes or [])) < 1_000_000:
            lcv_old.cancel()
            frappe.db.set_value(
                "Trade Cost Sheet",
                "TCS-TC-2026-00001",
                {"landed_cost_voucher": None, "status": "Verified"},
                update_modified=False,
            )

    for sname in frappe.get_all("Trade Cost Sheet", filters={"currency": "USD"}, pluck="name"):
        frappe.db.set_value("Trade Cost Sheet", sname, "conversion_rate", USD_VND_FX, update_modified=False)
        for row in frappe.get_all(
            "Trade Cost Item",
            filters={"parent": sname},
            fields=["name", "currency", "estimated_cost", "actual_cost", "estimated_amount", "actual_amount"],
        ):
            if (row.currency or "USD") == "USD":
                est = float(row.estimated_cost if row.estimated_cost is not None else (row.estimated_amount or 0.0))
                act = float(row.actual_cost if row.actual_cost is not None else (row.actual_amount or 0.0))
                frappe.db.set_value(
                    "Trade Cost Item",
                    row.name,
                    {
                        "exchange_rate": USD_VND_FX,
                        "base_estimated_cost": round(est * USD_VND_FX, 2),
                        "base_actual_cost": round(act * USD_VND_FX, 2),
                        "estimated_amount_base": round(est * USD_VND_FX, 2),
                        "actual_amount_base": round(act * USD_VND_FX, 2),
                    },
                    update_modified=False,
                )

    tcs1 = frappe.get_doc("Trade Cost Sheet", "TCS-TC-2026-00001")
    lcv_name = tcs1.landed_cost_voucher
    if not lcv_name or frappe.db.get_value("Landed Cost Voucher", lcv_name, "docstatus") != 1:
        orig_status = tcs1.status
        if orig_status == "Finalized":
            frappe.db.set_value("Trade Cost Sheet", tcs1.name, "status", "Verified", update_modified=False)
            tcs1.reload()
        tcs1.flags.ignore_permissions = True
        res_lcv = tcs1.sync_to_lcv(auto_submit=False)
        lcv_name = res_lcv.get("lcv_name")
        lcv = frappe.get_doc("Landed Cost Voucher", lcv_name)
        if lcv.docstatus == 0:
            lcv.submit()
            print(f"Created & Submitted Landed Cost Voucher: {lcv.name}")
        if orig_status == "Finalized":
            tcs1.reload()
            tcs1.status = "Finalized"
            tcs1.flags.ignore_permissions = True
            tcs1.save()
    else:
        tcs1.reload()
        tcs1.flags.ignore_permissions = True
        tcs1.save()
        print(f"Landed Cost Voucher {lcv_name} already submitted")

    frappe.db.set_value(
        "Trade Case",
        "TC-2026-00001",
        "actual_landed_cost",
        float(tcs1.actual_landed_cost or 582400.0),
        update_modified=False,
    )

    # Also add clear VAT 1331 note on TCS-2026-00011 (IMP-2026-0004) for costing_agent VAT separation demo
    tcs11 = frappe.get_doc("Trade Cost Sheet", "TCS-2026-00011")
    for row in tcs11.cost_items:
        if not row.expense_account:
            frappe.db.set_value("Trade Cost Item", row.name, "expense_account", "Expenses Included In Valuation - CK", update_modified=False)
        if row.cost_type in ("Broker Fee", "Customs Fee", "Local Charge") and "VAT" not in (row.remarks or ""):
            frappe.db.set_value(
                "Trade Cost Item",
                row.name,
                "remarks",
                "Đã tách VAT 10% vào TK 1331 theo VAS 02 (không vốn hóa vào Landed Cost)",
                update_modified=False,
            )

    # 2. Export Sales Order + Stock Receipt + Sales Invoice (update_stock=1) for EXP-2026-0002
    tcs5 = frappe.get_doc("Trade Cost Sheet", "TCS-2026-00005")
    existing_si = [
        d.document_name for d in tcs5.document_links
        if d.document_type == "Sales Invoice" and frappe.db.get_value("Sales Invoice", d.document_name, "docstatus") == 1
    ]
    if not existing_si:
        # Ensure stock exists for SOLAR-INVERTER-10K in Finished Goods - CK
        qty_needed = 80.0
        actual_qty = frappe.db.get_value(
            "Bin", {"item_code": "SOLAR-INVERTER-10K", "warehouse": "Finished Goods - CK"}, "actual_qty"
        ) or 0.0
        if float(actual_qty) < qty_needed:
            se = frappe.get_doc({
                "doctype": "Stock Entry",
                "stock_entry_type": "Material Receipt",
                "company": "Cap Khanh Logistics",
                "posting_date": "2026-11-18",
                "posting_time": "09:00:00",
                "set_posting_time": 1,
                "items": [{
                    "item_code": "SOLAR-INVERTER-10K",
                    "t_warehouse": "Finished Goods - CK",
                    "qty": qty_needed,
                    "basic_rate": 19050000.0,  # ~750 USD/unit in VND
                    "allow_zero_valuation_rate": 0,
                }],
            })
            se.insert(ignore_permissions=True)
            se.submit()
            print(f"Submitted Stock Entry for Export COGS: {se.name}")

        # Ensure an active Submitted Sales Order for EXP-2026-0002
        exp2_so = frappe.db.get_value("Trade Case", "EXP-2026-0002", "sales_order")
        if not exp2_so or frappe.db.get_value("Sales Order", exp2_so, "docstatus") != 1:
            so = frappe.get_doc({
                "doctype": "Sales Order",
                "customer": "Tokyo Solar Distribution Inc",
                "company": "Cap Khanh Logistics",
                "transaction_date": "2026-11-19",
                "delivery_date": "2026-11-28",
                "currency": "USD",
                "conversion_rate": 25400.0,
                "selling_price_list": frappe.db.get_single_value("Selling Settings", "selling_price_list") or "Standard Selling",
                "items": [{
                    "item_code": "SOLAR-INVERTER-10K",
                    "qty": 80.0,
                    "rate": 1200.0,
                    "warehouse": "Finished Goods - CK",
                }],
            })
            so.insert(ignore_permissions=True)
            so.submit()
            exp2_so = so.name
            frappe.db.set_value("Trade Case", "EXP-2026-0002", "sales_order", exp2_so, update_modified=False)
            print(f"Submitted Sales Order for EXP-2026-0002: {exp2_so}")

        si = frappe.get_doc({
            "doctype": "Sales Invoice",
            "customer": "Tokyo Solar Distribution Inc",
            "company": "Cap Khanh Logistics",
            "posting_date": "2026-11-25",
            "due_date": "2026-12-25",
            "set_posting_time": 1,
            "currency": "USD",
            "conversion_rate": 25400.0,
            "update_stock": 1,
            "debit_to": "Debtors USD - CK",
            "items": [{
                "item_code": "SOLAR-INVERTER-10K",
                "qty": 80.0,
                "rate": 1200.0,
                "warehouse": "Finished Goods - CK",
                "income_account": "Sales - CK",
                "cost_center": "Main - CK",
                "sales_order": exp2_so,
            }],
        })
        si.insert(ignore_permissions=True)
        si.submit()
        print(f"Submitted Sales Invoice for EXP-2026-0002: {si.name} (Revenue: $96,000)")

        tcs5.reload()
        tcs5.append("document_links", {
            "document_type": "Sales Invoice",
            "document_name": si.name,
            "posting_date": si.posting_date,
            "party_type": "Customer",
            "party": si.customer,
            "currency": "USD",
            "grand_total": 96000.0,
            "total_qty": 80.0,
            "is_active": 1,
            "remarks": "Doanh thu xuất khẩu & giá vốn kho thực tế (EXP-2026-0002)",
        })
        tcs5.flags.ignore_permissions = True
        tcs5.save()
    else:
        print(f"EXP-2026-0002 Sales Invoice already linked: {existing_si}")
        tcs5.reload()
        tcs5.flags.ignore_permissions = True
        tcs5.save()

    # 3. Complete inspection fields on TWHR-2026-00001 (IMP-2026-0001)
    frappe.db.set_value(
        "Trade Warehouse Receipt",
        "TWHR-2026-00001",
        {
            "inspected_by": "warehouse@capkhanh.local",
            "inspected_at": "2026-11-25 14:30:00",
            "resolution_result": "Đã kiểm đếm đủ 50/50 bộ OPTICAL-SENSOR-X1, niêm phong nguyên vẹn, nhập kho hoàn tất.",
        },
        update_modified=False,
    )

    frappe.db.commit()


def step_2_5_tracking_incoterm_timeline():
    print("\n=== KHỐI 2.5: LÀM GIÀU TRACKING (DEM/DET/STALE/ATA), INCOTERMS & MỐC THỜI GIAN ===")
    today_str = today()
    # 1. Tracking scenarios
    frappe.db.set_value(
        "Shipment Tracking",
        "SHP-IMP-2026-0002",
        {"status": "Delayed", "is_delayed": 1, "delay_days": 5},
        update_modified=False,
    )
    frappe.db.set_value(
        "Shipment Tracking",
        "ST-TOYOTA-RORO-05",
        {"status": "Stale", "is_stale": 1, "is_delayed": 1, "delay_days": 6},
        update_modified=False,
    )
    frappe.db.set_value(
        "Shipment Tracking",
        "SHP-IMP-2026-0004",
        {"ata": add_days(today_str, -4), "is_delayed": 1, "delay_days": 1},
        update_modified=False,
    )
    frappe.db.set_value(
        "Shipment Tracking",
        "SHP-IMP-2026-0001",
        {"ata": add_days(today_str, -14)},
        update_modified=False,
    )
    frappe.db.set_value(
        "Shipment Tracking",
        "SHP-EXP-2026-0002",
        {"ata": add_days(today_str, -15)},
        update_modified=False,
    )

    # 2. Diversity in Incoterms (EXW & DDP) on two background cases
    frappe.db.set_value("Trade Case", "TC-2026-00008", "incoterm", "EXW", update_modified=False)
    frappe.db.set_value("Trade Case", "TC-2026-00009", "incoterm", "DDP", update_modified=False)

    # 3. Spread creation/opened_date dynamically relative to today() for today / 30d / all filters
    offsets = {
        "TC-2026-00001": (-87, "09:15:00"),
        "TC-2026-00002": (-75, "10:30:00"),
        "TC-2026-00003": (-63, "11:00:00"),
        "TC-2026-00004": (-54, "14:20:00"),
        "TC-2026-00005": (-47, "08:45:00"),
        "TC-2026-00006": (-40, "16:10:00"),
        "TC-2026-00007": (-35, "09:40:00"),
        "TC-2026-00008": (-33, "13:25:00"),
        "TC-2026-00009": (-31, "15:00:00"),
        "TC-2026-00010": (-28, "10:15:00"),
        "IMP-2026-0001": (-22, "09:00:00"),
        "IMP-2026-0002": (-17, "10:00:00"),
        "IMP-2026-0003": (-12, "11:30:00"),
        "EXP-2026-0002": (-20, "08:30:00"),
        "IMP-2026-0004": (-6, "09:30:00"),
        "EXP-2026-0001": (-2, "14:00:00"),
        "IMP-2026-0005": (0, "08:15:00"),
    }
    for tc_id, (delta, tm) in offsets.items():
        d_only = str(add_days(today_str, delta))
        dt_str = f"{d_only} {tm}"
        frappe.db.sql(
            "UPDATE `tabTrade Case` SET creation=%s, modified=%s, opened_date=%s WHERE name=%s",
            (dt_str, dt_str, d_only, tc_id),
        )

    frappe.db.commit()
    print(f"Updated tracking alerts/ATA, Incoterms (EXW/DDP), and spread creation dates across {len(offsets)} cases.")


def main():
    frappe.init(site="logistics.local")
    frappe.connect()
    try:
        step_2_1_users_and_routing()
        step_2_2_fix_customs_hs_and_lanes()
        step_2_3_real_pdfs_and_ocr()
        step_2_4_erp_accounting_and_warehouse()
        step_2_5_tracking_incoterm_timeline()
        print("\n✅ HOÀN TẤT CHUẨN HÓA DỮ LIỆU P0 + P1!")
    except Exception:
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()
