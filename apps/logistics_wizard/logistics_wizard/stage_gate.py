"""Single Stage Gate decision for Overview, API and native close validation."""
try:
    import frappe
except ImportError:
    frappe=None

KEYS=('shipment_delivered','docs_completed','customs_cleared','warehouse_received','lcv_allocated','costs_clearing','zero_open_exceptions','costs_finalized')
PASS='PASS'; FAIL='FAIL'; UNKNOWN='UNVERIFIED'; NA='NOT_APPLICABLE'


def live():
    return bool(frappe and isinstance(getattr(getattr(frappe,'local',None),'site',None),str))


def decisions(doc,signals,finance=None):
    """Pure decision over server evidence; public endpoints never accept this input."""
    from logistics_wizard.doctype.trade_case.trade_case import TradeCase
    from logistics_wizard.exception_engine.rule_evaluator import evaluate_8_exception_rules
    s=signals;imp=doc.get('trade_type')!='Export';items=[]
    def add(index,state,reason,evidence=None):
        code,label=TradeCase.STAGE_GATE_DEFINITIONS[index]
        items.append(dict(code=code,key=KEYS[index],label=label,passed=state==PASS,status=state,
            applicable=state!=NA,mandatory=True,reason=reason,evidence=evidence or []))
    errors=s.get('evidence_errors',[])
    def unavailable(prefix):return any(e.lower().startswith(prefix.lower()+':') for e in errors)
    ships=s.get('shipments',[])
    shipment_proof=[{k:r.get(k) for k in ('shipment_id','status','ata')} for r in ships]
    if unavailable('shipments') or not ships:add(0,UNKNOWN,'Chưa xác minh được danh sách vận đơn thực tế.')
    elif any(r.get('status') not in ('Completed','Delivered','Closed') for r in ships):
        add(0,FAIL,'Còn vận đơn chưa hoàn tất giao đến đích.',shipment_proof)
    elif any(not r.get('ata') for r in ships):add(0,UNKNOWN,'Vận đơn hoàn tất nhưng thiếu ATA thực tế.',shipment_proof)
    else:add(0,PASS,'Tất cả vận đơn liên quan đã hoàn tất và có ATA.',shipment_proof)
    docs=s.get('documents') or {}
    if unavailable('documents') or not docs.get('total_count'):add(1,UNKNOWN,'Chưa có readiness hồ sơ áp dụng được xác minh; không tự waiver Documents.')
    elif docs.get('percentage',0)<100 or docs.get('missing_urgent'):
        add(1,FAIL,f"Readiness chưa đủ: {docs.get('ready_count',0)}/{docs['total_count']} chứng từ.",docs.get('missing_urgent'))
    else:add(1,PASS,'Readiness M2 đạt 100% và không còn chứng từ thiếu/hết hạn.',{'ready_count':docs.get('ready_count',0),'total_count':docs.get('total_count',0),'percentage':docs.get('percentage',100)})
    customs=s.get('customs_by_shipment') or {}
    coverage=all(r.get('shipment_id') in customs for r in ships) if len(ships)>1 else bool(customs)
    if unavailable('customs') or not coverage:add(2,UNKNOWN,'Chưa đủ tờ khai thông quan gắn đúng phạm vi các vận đơn.')
    elif any(c.get('clearance_status')!='CLEARED' for c in customs.values()):add(2,FAIL,'Còn tờ khai chưa CLEARED.',list(customs.values()))
    else:add(2,PASS,'Các tờ khai trong phạm vi vận đơn đã CLEARED theo M3.',list(customs.values()))
    wh=s.get('warehouse') or {};receipts=wh.get('receipts') or []
    if not imp:add(3,NA,'Export: không áp dụng nghiệp vụ nhận kho/PR nhập khẩu.')
    elif unavailable('warehouse') or not receipts:add(3,UNKNOWN,'Chưa có evidence inspection và PR nhập kho.')
    elif any(r.get('discrepancy_alert') and not r.get('discrepancy_resolved') for r in receipts):add(3,FAIL,'Còn discrepancy kiểm đếm kho.',receipts)
    elif any(r.get('purchase_receipt_verification')=='UNVERIFIED' for r in receipts):add(3,UNKNOWN,'Không xác minh được PR liên kết.',receipts)
    elif len(ships)>1 and not all(any(r.get('shipment_tracking')==sh.get('shipment_id') for r in receipts) for sh in ships):
        add(3,UNKNOWN,'Chưa xác minh đủ receiving cho từng vận đơn.',receipts)
    elif not all((r.get('warehouse_ready') or (r.get('inspection_completed') and r.get('receiving_status')=='COMPLETED' and not r.get('discrepancy_alert'))) and r.get('stock_receipt_effective') and r.get('purchase_receipt_docstatus')==1 for r in receipts):
        add(3,FAIL,'Cần kiểm đếm hoàn tất hoặc xử lý chênh lệch đã xác minh, cùng PR Submitted có hiệu lực.',receipts)
    else:add(3,PASS,'Inspection và PR Submitted đã được M5 xác minh.',receipts)
    obligation=s.get('receiving_obligation') or {}
    if imp and items[3]['passed'] and obligation.get('status')!='PASS':
        items[3].update(passed=False,status=obligation.get('status',UNKNOWN),
            reason=obligation.get('reason','Chưa xác minh phạm vi nghĩa vụ nhận hàng của Case.'),evidence=obligation)
    cost=s.get('cost') or {}
    if not imp:add(4,NA,'Export: không yêu cầu LCV vốn hóa nhập khẩu.')
    elif unavailable('cost') or not cost:add(4,UNKNOWN,'Chưa xác minh Cost Sheet/LCV.')
    elif not cost.get('receipt_coverage_verified',False):add(4,UNKNOWN,'LCV chưa được xác minh bao phủ các PR nhận kho liên quan.',[cost.get('lcv_id')])
    elif cost.get('lcv_docstatus')!=1 or not cost.get('stock_cost_effective') or cost.get('cost_finalization_status')!='FINALIZED':
        add(4,FAIL,'LCV phải Submitted, có hiệu lực vốn hóa và chi phí đã xác minh.',[cost.get('lcv_id')])
    else:add(4,PASS,'LCV Submitted và hiệu lực M4 đã xác minh.',[cost.get('lcv_id')])
    finance=finance or {}
    clearing=finance.get('clearing',{})
    if not imp:add(5,NA,'Export: không áp dụng clearing vốn hóa chi phí nhập khẩu.')
    else:add(5,clearing.get('status',UNKNOWN),clearing.get('reason','Chưa xác minh phạm vi GL/tài khoản trung gian cho Case; không dùng LCV làm proxy.'),clearing.get('evidence'))
    active=s.get('active_exceptions')
    candidates=evaluate_8_exception_rules(doc.get('name'),s)
    if active is None:add(6,UNKNOWN,'Chưa xác minh được exception đang hoạt động.')
    elif active:
        cand_note = (' Kèm cảnh báo rule: ' + '; '.join(f"{c.get('rule_code')}: {c.get('title') or ''}" for c in candidates[:3])) if candidates else ''
        active_desc = ', '.join(f"{e.get('name')} ({e.get('title') or e.get('exception_type') or ''})" for e in active[:3])
        add(6,FAIL,f"Còn {len(active)} sự cố đang hoạt động: {active_desc}.{cand_note}",
            [e.get('name') for e in active]+[c['rule_code'] for c in candidates])
    elif candidates:
        cand_desc = '; '.join(f"{c.get('rule_code')} ({c.get('title') or c.get('description') or ''})" for c in candidates[:3])
        add(6,FAIL,f"Chưa mở sự cố nhưng điều kiện rủi ro vẫn tồn tại: {cand_desc}.",
            [c['rule_code'] for c in candidates])
    elif errors:add(6,UNKNOWN,'Evidence M6 chưa đủ để xác nhận không còn rủi ro. '+ '; '.join(errors))
    else:add(6,PASS,'Không còn exception active và không còn điều kiện rule phát sinh.',{'active_exceptions':0,'rule_hits':0})
    settlement=finance.get('settlement',{})
    add(7,settlement.get('status',UNKNOWN),settlement.get('reason','Chưa xác minh phạm vi hóa đơn và đối soát chi phí.'),settlement.get('evidence'))
    reasons=[i['code']+': '+i['reason'] for i in items if i['status'] not in (PASS,NA)]
    return dict(success=True,case_id=doc.get('name'),can_close=not reasons,passed_count=sum(i['passed'] for i in items),
        total_count=8,not_applicable_count=sum(i['status']==NA for i in items),items=items,reasons=reasons,
        receiving_obligation=obligation,
        policy_pending=['Documents: hard block/waiver theo TODO G6 cần leader xác nhận.']+([obligation['policy_review']] if obligation.get('policy_review') else []))


def settlement_items(items):
    active=[r for r in items if r.get('status')!='Cancelled']
    if not active:
        return dict(status=UNKNOWN,reason='Chưa có dòng chi phí active; chưa xác định được phạm vi đối soát.')
    missing=[r.get('name') or r.get('cost_type') or str(i+1) for i,r in enumerate(active)
             if not str(r.get('invoice_number') or '').strip() or r.get('status') not in ('Verified','Allocated')]
    return dict(status=FAIL if missing else PASS,
        reason='Thiếu số hóa đơn hoặc còn dòng chi phí trên Cost Sheet chưa thẩm định (Verified/Allocated).' if missing else 'Đã ghi nhận đủ số hóa đơn và thẩm định Cost Sheet (chỉ kiểm tra phạm vi Cost Sheet; không xác nhận đã thanh toán hoặc tất toán công nợ).',
        evidence=missing if missing else [r.get('invoice_number') for r in active])


def clearing_import(doc,sheet):
    from decimal import Decimal
    from logistics_wizard.exception_engine.operations import access
    from logistics_wizard.costing_engine.operations import receipt_links,totals,money,number,is_service_invoice
    def unknown(reason):return dict(status=UNKNOWN,reason=reason)
    company=access(frappe.get_doc('Company',doc.company))
    base=company.default_currency
    financial=totals(sheet);precision=financial['precision']
    if not base or financial['base_currency']!=base:return unknown('Chưa xác minh được base currency của Case.')
    active=[r for r in sheet.cost_items if r.status!='Cancelled']
    if not active or financial['base_actual_cost']<=0:return unknown('Chưa có phạm vi chi phí vốn hóa dương được xác minh.')
    account_default=company.get('expenses_included_in_valuation')
    accounts={r.expense_account or account_default for r in active}
    if not all(accounts):return unknown('Thiếu tài khoản Expenses Included in Valuation cấu hình cho chi phí.')
    for name in accounts:
        account=access(frappe.get_doc('Account',name))
        if account.company!=doc.company or account.is_group or account.disabled or account.account_type!='Expenses Included In Valuation':
            return unknown('Tài khoản clearing không thuộc company/type hợp lệ của Case.')
    sources=set(receipt_links(sheet))
    invoices={}
    for link in sheet.document_links:
        if link.is_active and link.document_type=='Purchase Invoice':
            pi=access(frappe.get_doc('Purchase Invoice',link.document_name))
            if pi.company!=doc.company or pi.docstatus!=1 or pi.is_return:
                return unknown('Hóa đơn clearing phải Submitted, không return và cùng company.')
            invoices[pi.name]=pi
    if not sources:return unknown('Chưa có phiếu nhập kho (Purchase Receipt / Stock PI) liên kết trên Cost Sheet.')
    if not invoices:return unknown('Đã có PR liên kết nhưng Cost Sheet chưa gắn Purchase Invoice dịch vụ (clearing) để kiểm tra triệt tiêu tài khoản trung gian.')
    matched=set()
    for row in active:
        number_ref=str(row.invoice_number or '').strip()
        matches=[pi for pi in invoices.values() if number_ref and number_ref in (pi.name,pi.bill_no)
                 and (not row.service_provider or row.service_provider==pi.supplier)]
        if len(matches)!=1:return unknown(f"Chưa đối chiếu duy nhất hóa đơn Purchase Invoice cho dòng {row.cost_type or row.idx} (số HĐ: {number_ref or 'trống'}).")
        matched.add(matches[0].name)
    # Include every active linked invoice: an unmapped bill must not disappear
    # from Case GL merely because its cost row has not been recorded yet.
    vouchers=sources|{('Purchase Invoice',n) for n in invoices}
    # A whole voucher cannot be attributed twice or silently split across Cases.
    for kind,name in vouchers:
        for parent in frappe.get_all('Trade Cost Document Link',filters={'parenttype':'Trade Cost Sheet','document_type':kind,'document_name':name,'is_active':1},pluck='parent'):
            other=frappe.db.get_value('Trade Cost Sheet',parent,['trade_case','status','docstatus'],as_dict=True)
            if other and other.trade_case!=doc.name and other.status!='Cancelled' and other.docstatus!=2:
                return unknown('Chứng từ đang dùng chung nhiều Case; chưa xác minh được phần GL riêng của Case.')
    if not frappe.has_permission('GL Entry','read'):frappe.throw('GL read permission required',frappe.PermissionError)
    entries=[]
    for kind,name in sorted(vouchers):
        source=access(frappe.get_doc(kind,name))
        if source.company!=doc.company or source.docstatus!=1 or source.get('is_return'):
            return unknown('Chứng từ nguồn không còn Submitted có hiệu lực.')
        # Stock PI remains subject to Update Stock; only real nonstock services are exempt.
        if kind=='Purchase Invoice' and not source.update_stock and not is_service_invoice(source):
            return unknown('PI hàng hóa không có Update Stock không phải nguồn clearing hợp lệ.')
        rows=frappe.get_all('GL Entry',filters={'company':doc.company,'voucher_type':kind,'voucher_no':name,'account':['in',sorted(accounts)],'is_cancelled':0},
            fields=['name','company','account','account_currency','voucher_type','voucher_no','debit','credit'])
        for entry in rows:
            access(frappe.get_doc('GL Entry',entry.name))
            if entry.account_currency!=frappe.db.get_value('Account',entry.account,'account_currency'):
                return unknown('Currency bút toán không khớp tài khoản clearing.')
        entries.extend(rows)
    if not entries:return unknown('Không có GL có hiệu lực cho tập chứng từ; không coi tập rỗng là số dư 0.')
    balances={account:Decimal(0) for account in accounts}
    invoice_debits=Decimal(0);receipt_credits=Decimal(0)
    for entry in entries:
        debit=number(entry.debit,'GL debit');credit=number(entry.credit,'GL credit')
        balances[entry.account]+=debit-credit
        if entry.voucher_type=='Purchase Invoice' and entry.voucher_no in matched:invoice_debits+=debit
        if (entry.voucher_type,entry.voucher_no) in sources:receipt_credits+=credit
    expected=financial['base_actual_cost']
    balanced=all(money(v,precision)==0 for v in balances.values())
    complete=(money(invoice_debits,precision)==expected and money(receipt_credits,precision)==expected)
    return dict(status=PASS if balanced and complete else FAIL,
        reason='GL đúng phạm vi Case có đủ đối ứng và số dư clearing bằng 0.' if balanced and complete else 'Clearing còn số dư hoặc bút toán chi phí/vốn hóa chưa khớp phạm vi Cost Sheet.',
        evidence=dict(base_currency=base,precision=precision,expected_cost=expected,invoice_debits=money(invoice_debits,precision),receipt_credits=money(receipt_credits,precision),
            balances={a:money(v,precision) for a,v in balances.items()},vouchers=[{'doctype':k,'name':n} for k,n in sorted(vouchers)],entries=entries,scope_complete=True))


def accounting(doc):
    from logistics_wizard.costing_engine.operations import active_sheet
    unknown=dict(status=UNKNOWN,reason='Chưa xác minh được Cost Sheet/GL trong phạm vi quyền hiện tại.')
    try:
        sheet=active_sheet(doc.name)
        if sheet is None:
            return dict(clearing=unknown,settlement=dict(status=UNKNOWN,reason='Cần xác định duy nhất Cost Sheet active thuộc Case.'))
        if sheet.company!=doc.company or sheet.trade_type!=doc.trade_type:
            return dict(clearing=unknown,settlement=unknown)
        settlement=settlement_items(sheet.cost_items)
        if doc.trade_type=='Export':return dict(clearing=dict(status=NA,reason='Export không áp dụng clearing vốn hóa nhập khẩu.'),settlement=settlement)
        prior_log=list(getattr(frappe.local,'message_log',None) or [])
        try:clearing=clearing_import(doc,sheet)
        except Exception:
            if hasattr(frappe,'local'):frappe.local.message_log=prior_log
            clearing=unknown
        return dict(clearing=clearing,settlement=settlement)
    except Exception:
        return dict(clearing=unknown,settlement=unknown)

def evaluate(doc_or_name,lock=False):
    from logistics_wizard.doctype.trade_case.trade_case import TradeCase
    if not live():
        doc=doc_or_name if not isinstance(doc_or_name,str) else {'name':doc_or_name}
        if not callable(getattr(doc,'get',None)):
            doc={'name':getattr(doc,'name',None),'trade_type':getattr(doc,'trade_type',None)}
        return decisions(doc,{'evidence_errors':['Runtime: chưa có kết nối DB thực.']})
    from logistics_wizard.exception_engine.operations import case,collect,exceptions,ACTIVE,rows
    name=doc_or_name if isinstance(doc_or_name,str) else doc_or_name.name
    persisted=case(name,lock=lock)
    if lock:
        # Lock existing provenance, then reread evidence in the same transaction.
        targets=set()
        for dt in ('Shipment Tracking','Trade Document','Customs Declaration','Trade Warehouse Receipt','Trade Cost Sheet','Shipment Exception'):
            for source in rows(dt,name):
                if dt=='Trade Cost Sheet' and (source.docstatus==2 or source.status=='Cancelled'):continue
                targets.add((dt,source.name))
                if dt=='Trade Cost Sheet':
                    if source.landed_cost_voucher:targets.add(('Landed Cost Voucher',source.landed_cost_voucher))
                    targets.update((r.document_type,r.document_name) for r in source.document_links if r.is_active)
                if dt=='Trade Warehouse Receipt' and source.purchase_receipt:targets.add(('Purchase Receipt',source.purchase_receipt))
        if persisted.shipment_tracking:targets.add(('Shipment Tracking',persisted.shipment_tracking))
        targets.update(('Shipment Tracking',r.shipment_tracking) for r in persisted.get('shipments',[]) if r.shipment_tracking)
        for dt,source_name in sorted(targets):
            source=frappe.get_doc(dt,source_name,for_update=True);source.check_permission('read')
    sig=collect(name)
    if persisted.trade_type=='Import':
        from logistics_wizard.warehouse_engine.obligations import receiving_obligation
        sig['receiving_obligation']=receiving_obligation(persisted,lock=lock)
    excs=exceptions(name);sig['active_exceptions']=[e for e in excs if e['status'] in ACTIVE]
    if persisted.trade_type=='Import' and sig.get('cost'):
        prior_log=list(getattr(frappe.local,'message_log',None) or [])
        try:
            from logistics_wizard.costing_engine.operations import receipt_links,active_sheet
            linked=set(receipt_links(active_sheet(name)))
            needed={('Purchase Receipt',r['purchase_receipt']) for r in sig.get('warehouse',{}).get('receipts',[]) if r.get('purchase_receipt')}
            sig['cost']['receipt_coverage_verified']=bool(linked) and needed.issubset(linked)
        except Exception:
            if hasattr(frappe,'local'):frappe.local.message_log=prior_log
            sig['evidence_errors'].append('cost: không xác minh được phạm vi receipt của LCV.')
    result=decisions(persisted,sig,accounting(persisted))
    from logistics_wizard.exception_engine.operations import health
    if persisted.trade_type=='Export' and health(name,sig,excs)['status']=='Critical':
        result['can_close']=False
        result['reasons'].append('Critical Export: xử lý điều kiện Critical trước khi đóng Case hoặc chuyển chặng.')
    return result


def enforce(doc):
    doc.check_permission('write')
    result=evaluate(doc,lock=True)
    if not result['can_close']:
        frappe.throw('Không thể đóng Case: '+'; '.join(result['reasons']))
    return result



def critical_export_status(case_id):
    from logistics_wizard.exception_engine.operations import case, health
    doc=case(case_id)
    result=health(doc.name) if doc.trade_type=='Export' else {}
    blocked=result.get('status')=='Critical'
    return dict(blocked=blocked,reason=('Critical Export: xử lý điều kiện Critical trước khi đóng Case hoặc chuyển chặng.' if blocked else ''),
                reasons=result.get('reasons',[]) if blocked else [])


if frappe and hasattr(frappe,'whitelist'):
    get_case_transition_status=frappe.whitelist(allow_guest=False,methods=['GET','POST'])(critical_export_status)


def enforce_transition(doc,old):
    if not old or old.current_stage==doc.current_stage:
        return
    doc.check_permission('write')
    result=critical_export_status(doc.name)
    if result['blocked']:
        frappe.throw(result['reason']+' '+'; '.join(result['reasons']))
