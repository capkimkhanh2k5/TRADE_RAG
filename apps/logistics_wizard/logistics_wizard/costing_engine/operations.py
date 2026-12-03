"""Live M4 boundary: real receipt rows, explicit FX, native LCV, no commits."""
import hashlib
import json
from decimal import Decimal

import frappe
from frappe.model.meta import get_field_precision


def number(value, label="amount"):
    try:
        result = Decimal(str(value if value is not None else 0))
        if not result.is_finite() or result < 0:
            raise ValueError()
        return result
    except Exception:
        frappe.throw(f"{label}: enter a finite non-negative number.")


def money(value, precision=2):
    # Keep the site's ERPNext/Frappe rounding method; do not invent a policy.
    return frappe.utils.flt(value,precision)


def permission(doc, action="read"):
    if not frappe.session.user or frappe.session.user == "Guest" or not frappe.has_permission(doc.doctype, action, doc):
        raise frappe.PermissionError(f"Permission denied: {doc.doctype} ({action}).")
    return doc


def case_doc(case_id):
    return permission(frappe.get_doc("Trade Case", case_id))


def sheet_doc(name, action="read", lock=False):
    if lock:
        frappe.db.sql("SELECT name FROM `tabTrade Cost Sheet` WHERE name=%s FOR UPDATE", name)
    doc = permission(frappe.get_doc("Trade Cost Sheet", name), action)
    case_doc(doc.trade_case)
    if action=='write' and doc.status=='Cancelled':
        frappe.throw('Cancelled Cost Sheets cannot create/update LCV.')
    return doc


def active_sheet(case_id):
    case=case_doc(case_id)
    if not frappe.has_permission('Trade Cost Sheet','read'):
        raise frappe.PermissionError('Permission denied: Trade Cost Sheet (read).')
    names=frappe.get_all('Trade Cost Sheet',filters={'trade_case':case_id,'docstatus':['!=',2],'status':['!=','Cancelled']},pluck='name')
    if len(names)>1:
        raise frappe.ValidationError('UNVERIFIED: Cần xác định duy nhất Cost Sheet active thuộc Case.')
    doc=sheet_doc(names[0]) if names else None
    if doc and (doc.company!=case.company or doc.trade_type!=case.trade_type):
        raise frappe.ValidationError('UNVERIFIED: Cost Sheet không khớp company/loại hình của Case.')
    return doc


def currency_info(doc):
    base = frappe.get_cached_value("Company", doc.company, "default_currency")
    if not base:
        frappe.throw("Select the Trade Case company before costing.")
    rate = number(doc.conversion_rate, "Sheet conversion rate")
    if doc.currency == base:
        rate = Decimal(1)
    if rate <= 0:
        frappe.throw("An explicit positive sheet-to-company conversion rate is required.")
    precision = get_field_precision(frappe.get_meta("Landed Cost Taxes and Charges").get_field("amount"), currency=base)
    return base, rate, precision


def totals(doc):
    base, rate, precision = currency_info(doc)
    estimated = actual = Decimal(0)
    breakdown = {}
    for row in doc.get("cost_items") or []:
        if row.status == "Cancelled":
            continue
        row_currency = row.currency or doc.currency
        fx = number(row.exchange_rate, "Cost row exchange rate")
        if row_currency == base:
            fx = Decimal(1)
        if fx <= 0:
            frappe.throw("Supply the row-currency to company-currency exchange rate; no rate will be invented.")
        est = Decimal(str(money(number(row.estimated_cost) * fx, precision)))
        act = Decimal(str(money(number(row.actual_cost) * fx, precision)))
        estimated += est
        actual += act
        breakdown[row.cost_type] = breakdown.get(row.cost_type, Decimal(0)) + act
    return {"base_currency":base,"conversion_rate":float(rate),"precision":precision,
        "base_estimated_cost":money(estimated,precision),"base_actual_cost":money(actual,precision),
        "estimated_cost":money(estimated/rate,precision),"actual_cost":money(actual/rate,precision),
        "breakdown":[{"label":key,"amount":money(value/rate,precision)} for key,value in sorted(breakdown.items())]}


def is_service_invoice(source):
    return (source.get('doctype')=='Purchase Invoice' and not source.get('update_stock')
        and bool(source.get('items')) and all(row.get('item_code') and not row.get('is_fixed_asset')
            and not frappe.get_cached_value('Item',row.item_code,'is_stock_item') for row in source.get('items')))


def receipt_links(doc):
    case = case_doc(doc.trade_case)
    if case.trade_type != "Import" or doc.trade_type != "Import":
        frappe.throw("Landed Cost Voucher applies only to Import; Export uses profitability.")
    if case.company != doc.company:
        frappe.throw("Cost Sheet company must match its Trade Case.")
    links = {(r.document_type,r.document_name) for r in doc.document_links
        if r.is_active and r.document_type in ("Purchase Receipt","Purchase Invoice") and r.document_name}
    # Service invoices are cost/clearing evidence, never stock receipt rows.
    links = {(kind,name) for kind,name in links if kind!='Purchase Invoice'
        or not is_service_invoice(permission(frappe.get_doc(kind,name)))}
    if not links:
        name = frappe.db.get_value("Trade Warehouse Receipt", {"trade_case":doc.trade_case}, "purchase_receipt", order_by="modified desc")
        if name:
            links.add(("Purchase Receipt", name))
    if not links:
        frappe.throw("No linked Submitted Purchase Receipt / stock-updating Purchase Invoice. Orders are not allocation evidence.")
    for kind, name in sorted(links):
        source = permission(frappe.get_doc(kind,name))
        if source.docstatus != 1 or source.company != doc.company or source.get("is_return"):
            frappe.throw(f"{kind} {name}: require a non-return Submitted receipt in this company.")
        if kind == "Purchase Invoice" and not source.update_stock:
            frappe.throw(f"Purchase Invoice {name} has no stock impact (Update Stock required).")
        for row in source.items:
            po = row.get("purchase_order")
            if case.purchase_order and po != case.purchase_order:
                frappe.throw(f"{kind} {name}: source rows must reference this case's Purchase Order.")
    return sorted(links)


def receipt_items(doc):
    links = receipt_links(doc)
    native = frappe.new_doc("Landed Cost Voucher")
    native.company = doc.company
    for kind,name in links:
        native.append("purchase_receipts",{"receipt_document_type":kind,"receipt_document":name})
    native.get_items_from_purchase_receipts()
    output=[]
    for row in native.items:
        source=frappe.get_doc(row.receipt_document_type+" Item",row.purchase_receipt_item)
        qty=number(row.qty,"Receipt row quantity")
        if qty <= 0:
            frappe.throw("Allocation requires positive real source quantity.")
        data=row.as_dict()
        data.update(row_id=f"{row.receipt_document_type}:{row.receipt_document}:{row.purchase_receipt_item}",
            base_amount=row.amount, purchase_order=source.get("purchase_order"),
            purchase_order_item=source.get("purchase_order_item") or source.get("po_detail"),
            stock_qty=source.get("stock_qty"),stock_uom=source.get("stock_uom"),uom=source.get("uom"),
            weight=source.get("total_weight") or 0,volume=source.get("volume") or source.get("cbm") or 0)
        if not data['weight']:
            unit=source.get("weight_per_unit") or frappe.get_cached_value("Item",row.item_code,"weight_per_unit") or 0
            data['weight']=float(number(unit)*number(source.get("stock_qty") or qty))
        output.append(data)
    if not output:
        frappe.throw("No stock/fixed-asset goods rows eligible for ERPNext LCV.")
    return output


def preview(doc, rule=None, custom_weights=None):
    from logistics_wizard.costing_engine.allocation_engine import normalize_rule_name, hare_niemeyer_allocation, derive_item_basis
    if doc.status=='Cancelled':
        frappe.throw('Cancelled Cost Sheet cannot be allocated.')
    if rule and rule not in ("By Value","By Quantity","By Weight","By Volume","Custom Factor","Custom","value","qty","weight","volume","custom"):
        frappe.throw("Unknown allocation method.")
    rule=rule or doc.allocation_rule or "By Value"
    if isinstance(custom_weights,str):
        custom_weights=frappe.parse_json(custom_weights)
    rows=receipt_items(doc)
    financial=totals(doc)
    for row in doc.cost_items:
        if row.status != "Cancelled" and number(row.actual_cost)>0 and row.status not in ("Verified","Allocated"):
            frappe.throw("Verify actual cost rows before allocating. Estimates are not capitalized.")
    if financial['base_actual_cost'] <= 0:
        frappe.throw("No positive actual cost to allocate.")
    norm=normalize_rule_name(rule)
    if norm=="custom":
        if not isinstance(custom_weights,dict):
            frappe.throw("Supply explicit custom factors keyed by source row_id (or an unambiguous item code).")
        codes=[r['item_code'] for r in rows]
        for row in rows:
            value=custom_weights.get(row['row_id'])
            if value is None and codes.count(row['item_code'])==1:
                value=custom_weights.get(row['item_code'])
            if value is None:
                frappe.throw("Missing custom factor for "+row['row_id'])
            row['custom_factor']=float(number(value,"Custom factor"))
    for row in rows:
        if norm in ('weight','volume','qty') and derive_item_basis(row,norm)<=0:
            frappe.throw(f"Missing positive {norm} allocation data for {row['row_id']}; no synthetic/equal fallback.")
    if sum(derive_item_basis(row,norm) for row in rows)<=0:
        frappe.throw('Allocation basis total must be positive; no equal-distribution fallback.')
    allocated=hare_niemeyer_allocation(financial['base_actual_cost'],rows,norm,precision=financial['precision'])
    for original,result in zip(rows,allocated):
        for key in ('row_id','purchase_order','purchase_order_item','stock_qty','stock_uom','uom','is_fixed_asset'):
            result[key]=original.get(key)
    digest=hashlib.sha256(json.dumps({'rows':rows,'financial':financial,'rule':rule},sort_keys=True,default=str).encode()).hexdigest()
    return {'success':True,'rule':rule,'allocated_items':allocated,'items_to_allocate':rows,'preview_token':digest,
        'can_allocate':bool(frappe.has_permission('Trade Cost Sheet','write',doc) and frappe.has_permission('Landed Cost Voucher','create')),**financial}


def lcv_state(doc):
    name=doc.get('landed_cost_voucher')
    result={'lcv_id':name,'lcv_docstatus':None,'stock_cost_effective':False,'payment_verified':False,'clearing_verified':False}
    if not name:
        return result
    lcv=frappe.get_doc('Landed Cost Voucher',name)
    if not frappe.has_permission('Landed Cost Voucher','read',lcv):
        result['lcv_id']=None
        return result
    result['lcv_docstatus']=lcv.docstatus
    if lcv.docstatus!=1 or lcv.company!=doc.company:
        return result
    links=set(receipt_links(doc))
    if {(r.receipt_document_type,r.receipt_document) for r in lcv.purchase_receipts} != links:
        return result
    amounts=totals(doc)
    if money(lcv.total_taxes_and_charges,amounts['precision']) != amounts['base_actual_cost']:
        return result
    # Source identities must still exist, and core must have applied landed costs.
    native={r['row_id']:r for r in receipt_items(doc)}
    if len(lcv.items)!=len(native):
        return result
    applied=True
    for row in lcv.items:
        key=f'{row.receipt_document_type}:{row.receipt_document}:{row.purchase_receipt_item}'
        if key not in native:
            return result
        source=native[key]
        if row.item_code!=source['item_code'] or Decimal(str(row.qty))!=Decimal(str(source['qty'])) or money(row.amount,amounts['precision'])!=money(source['base_amount'],amounts['precision']):
            return result
        charge=frappe.db.get_value(row.receipt_document_type+' Item',row.purchase_receipt_item,'landed_cost_voucher_amount')
        if charge is None or float(charge)+10**(-amounts['precision']) < float(row.applicable_charges):
            applied=False
    result['stock_cost_effective']=applied
    return result


def summary(doc):
    from logistics_wizard.costing_engine.api import rollup_cost_sheet_status,calculate_variance
    financial=totals(doc)
    rollup=rollup_cost_sheet_status([r.as_dict() for r in doc.cost_items],sheet_status='')
    evidence=lcv_state(doc) if doc.trade_type=='Import' else {'lcv_id':None,'lcv_docstatus':None,'stock_cost_effective':False,'payment_verified':False,'clearing_verified':False}
    rollup['cost_finalization_status']='FINALIZED' if evidence['stock_cost_effective'] and rollup['invoices_total'] and rollup['costs_verified']==rollup['invoices_total'] else ('ALMOST READY' if rollup['costs_verified'] and rollup['costs_verified']==rollup['invoices_total'] else 'IN PROGRESS' if rollup['invoices_received'] or rollup['costs_verified'] else 'DRAFT')
    rollup['costs_allocated']=sum(1 for r in doc.cost_items if r.status in ('Verified','Allocated') and r.actual_cost>0) if evidence['stock_cost_effective'] else 0
    if doc.trade_type=='Export' and doc.status=='Finalized' and export_profit(doc)['evidence_complete'] and rollup['costs_verified']==rollup['invoices_total']:
        rollup['cost_finalization_status']='FINALIZED'
    variance,pct=calculate_variance(financial['estimated_cost'],financial['actual_cost'])
    return {**financial,**rollup,**evidence,'currency':doc.currency,'purchase_value':doc.total_purchase_value,
        'variance_amount':variance,'variance_pct':pct,'actual_landed_cost':money(doc.total_purchase_value+financial['actual_cost'],financial['precision'])}


def export_profit(doc):
    from logistics_wizard.costing_engine.export_tracker import compute_margins
    case=case_doc(doc.trade_case)
    if case.trade_type!='Export':
        frappe.throw('Export profitability requires an Export Case.')
    base,rate,precision=currency_info(doc)
    sources={kind:set() for kind in ('Sales Invoice','Delivery Note')}
    for row in doc.document_links:
        if row.is_active and row.document_type in sources and row.document_name:
            sources[row.document_type].add(row.document_name)
    so=case.sales_order
    if so:
        for kind,field in (('Sales Invoice','sales_order'),('Delivery Note','against_sales_order')):
            sources[kind].update(frappe.get_all(kind+' Item',filters={field:so,'docstatus':1},pluck='parent'))
    revenue=Decimal(0); cogs=Decimal(0); ledger_rows=0
    for kind,names in sources.items():
        for name in sorted(names):
            source=permission(frappe.get_doc(kind,name))
            if source.docstatus!=1 or source.company!=doc.company:
                frappe.throw(f'{kind} {name}: require a Submitted source in this company.')
            field='sales_order' if kind=='Sales Invoice' else 'against_sales_order'
            rows=[r for r in source.items if not so or r.get(field)==so]
            if not rows:
                frappe.throw(f'{kind} {name}: no rows belonging to the Case Sales Order.')
            if kind=='Sales Invoice':
                revenue+=sum((Decimal(str(r.base_net_amount or 0)) for r in rows),Decimal(0))
            if kind=='Delivery Note' or (kind=='Sales Invoice' and source.update_stock and not sources['Delivery Note']):
                ledger=frappe.get_all('Stock Ledger Entry',filters={'voucher_type':kind,'voucher_no':name,
                    'voucher_detail_no':['in',[r.name for r in rows]],'is_cancelled':0},fields=['stock_value_difference'])
                ledger_rows+=len(ledger)
                cogs-=sum((Decimal(str(r.stock_value_difference)) for r in ledger),Decimal(0))
    financial=totals(doc)
    complete=bool(sources['Sales Invoice'] and ledger_rows)
    result=compute_margins(float(revenue/rate),float(cogs/rate),financial['actual_cost'],financial['estimated_cost'])
    if not complete:
        for key in ('export_gross_margin','export_gross_margin_pct','export_net_profit','export_net_margin_pct'):
            result[key]=None
    return {**result,'currency':doc.currency,'base_currency':base,'evidence_complete':complete,
        'source_invoices':sorted(sources['Sales Invoice']),'source_deliveries':sorted(sources['Delivery Note']),
        'evidence_message':None if complete else 'Missing Submitted Sales Invoice or stock-ledger COGS. Sales Orders/master valuation are not actual profitability.'}


def sync(doc, rule=None, custom_weights=None, preview_token=None):
    permission(doc,'write')
    result=preview(doc,rule,custom_weights)
    if preview_token and preview_token!=result['preview_token']:
        frappe.throw('Costs or receipt rows changed since preview. Preview again before creating LCV.')
    old=frappe.get_doc('Landed Cost Voucher',doc.landed_cost_voucher) if doc.landed_cost_voucher else None
    if old and old.docstatus==1:
        if not lcv_state(doc)['stock_cost_effective']:
            frappe.throw('Submitted LCV differs from current cost evidence. Cancel/amend explicitly.')
        stored={r.purchase_receipt_item:float(r.applicable_charges) for r in old.items}
        if result['rule']!=doc.allocation_rule or any(stored.get(r['purchase_receipt_item'])!=r['allocated_charges'] for r in result['allocated_items']):
            frappe.throw('Requested allocation differs from Submitted LCV. Cancel/amend explicitly.')
        return {**result,'lcv_name':old.name,'lcv_docstatus':1,'stock_cost_effective':True,'reused':True}
    lcv=old if old and old.docstatus==0 else frappe.new_doc('Landed Cost Voucher')
    permission(lcv,'write' if old and old.docstatus==0 else 'create')
    if old and old.docstatus==2:
        lcv.amended_from=old.name
    lcv.company=doc.company
    lcv.posting_date=doc.posting_date
    lcv.distribute_charges_based_on='Distribute Manually'
    for field in ('purchase_receipts','taxes','items'):
        lcv.set(field,[])
    for kind,name in receipt_links(doc):
        lcv.append('purchase_receipts',{'receipt_document_type':kind,'receipt_document':name})
    charges={}
    configured=frappe.get_cached_value('Company',doc.company,'expenses_included_in_valuation')
    for row in doc.cost_items:
        if row.status=='Cancelled' or not row.base_actual_cost:
            continue
        account=row.expense_account or configured
        if not account:
            frappe.throw('Select an expense account per cost row or configure Company Expenses Included In Valuation. No account is invented.')
        charges[account]=charges.get(account,Decimal(0))+number(row.base_actual_cost)
    for account,amount in charges.items():
        lcv.append('taxes',{'expense_account':account,'description':f'Trade Cost Sheet {doc.name}',
            'amount':money(amount,result['precision'])})
    for row in result['allocated_items']:
        lcv.append('items',{'item_code':row['item_code'],'description':row['description'],'qty':row['qty'],
            'rate':row['base_amount']/row['qty'],'amount':row['base_amount'],'applicable_charges':row['allocated_charges'],
            'purchase_receipt_item':row['purchase_receipt_item'],'receipt_document_type':row['receipt_document_type'],
            'receipt_document':row['receipt_document'],'cost_center':row.get('cost_center'),'is_fixed_asset':row.get('is_fixed_asset')})
    lcv.save()
    # Native precision/distribution must agree with the preview before returning.
    for expected,actual in zip(result['allocated_items'],lcv.items):
        if money(actual.applicable_charges,result['precision'])!=expected['allocated_charges']:
            frappe.throw('ERPNext LCV distribution differs from preview; transaction rolled back.')
    doc.landed_cost_voucher=lcv.name
    doc.allocation_rule=result['rule'] if result['rule']!='Custom' else 'Custom Factor'
    doc.save()
    return {**result,'lcv_name':lcv.name,'lcv_docstatus':0,'stock_cost_effective':False,'reused':bool(old and old.docstatus==0)}


def validate_sheet(doc):
    case=case_doc(doc.trade_case)
    permission(doc,'create' if doc.is_new() else 'write')
    if doc.company and doc.company!=case.company:
        frappe.throw('Cost Sheet company must match Trade Case.')
    doc.company=case.company
    doc.trade_type=case.trade_type
    doc.currency=doc.currency or case.currency or frappe.get_cached_value('Company',doc.company,'default_currency')
    doc.posting_date=doc.posting_date or frappe.utils.today()
    doc.allocation_rule=doc.allocation_rule or 'By Value'
    if doc.allocation_rule not in ('By Value','By Quantity','By Weight','By Volume','Custom Factor'):
        frappe.throw('Unknown allocation method.')
    base,rate,precision=currency_info(doc)
    doc.conversion_rate=float(rate)
    doc.total_purchase_value=float(number(doc.total_purchase_value,'Purchase/order value'))
    case_rate=Decimal(1)
    if case.currency!=base:
        order_kind='Purchase Order' if case.trade_type=='Import' else 'Sales Order'
        order_name=case.purchase_order if case.trade_type=='Import' else case.sales_order
        order=frappe.get_doc(order_kind,order_name) if order_name else None
        if order and order.currency==case.currency and order.company==doc.company:
            case_rate=number(order.conversion_rate,'Order exchange rate')
        elif case.currency==doc.currency:
            case_rate=rate
        else:
            frappe.throw('Missing source exchange rate to express costing caches in Trade Case currency.')
        if case_rate<=0:
            frappe.throw('Source order conversion rate must be positive.')
    if doc.is_new() and not doc.total_purchase_value and case.order_amount:
        doc.total_purchase_value=money(Decimal(str(case.order_amount))*case_rate/rate,precision)
    for row in doc.cost_items:
        row.currency=row.currency or doc.currency
        fx=number(row.exchange_rate,'Row exchange rate')
        if row.currency==base:
            fx=Decimal(1)
        if fx<=0:
            frappe.throw('Supply a positive row exchange rate; it will not be guessed.')
        row.exchange_rate=float(fx)
        row.estimated_cost=money(number(row.estimated_cost),precision)
        row.actual_cost=money(number(row.actual_cost),precision)
        row.estimated_amount=row.estimated_cost
        row.actual_amount=row.actual_cost
        row.base_estimated_cost=row.estimated_amount_base=money(Decimal(str(row.estimated_cost))*fx,precision)
        row.base_actual_cost=row.actual_amount_base=money(Decimal(str(row.actual_cost))*fx,precision)
        row.variance_amount=money(row.base_actual_cost-row.base_estimated_cost,precision)
    old=doc.get_doc_before_save()
    if old and old.landed_cost_voucher and frappe.db.get_value('Landed Cost Voucher',old.landed_cost_voucher,'docstatus')==1:
        def fingerprint(sheet):
            return json.dumps({'header':[sheet.get(k) for k in ('trade_case','company','currency','conversion_rate','allocation_rule','landed_cost_voucher')],
                'costs':[[r.get(k) for k in ('cost_type','currency','exchange_rate','estimated_cost','actual_cost','expense_account','status')] for r in sheet.cost_items],
                'links':receipt_links(sheet)},sort_keys=True,default=str)
        if fingerprint(old)!=fingerprint(doc):
            frappe.throw('Cancel/amend the Submitted LCV before changing allocation inputs.')
    data=summary(doc)
    if doc.status=='Finalized' and not data['stock_cost_effective'] and doc.trade_type=='Import':
        frappe.throw('Finalized requires a matching Submitted LCV with applied landed cost; a Draft is not evidence.')
    for key in ('cost_finalization_status','invoices_total','invoices_received','costs_verified','costs_allocated','total_purchase_value'):
        if key in data:
            doc.set(key,data[key])
    doc.total_estimated_cost=data['estimated_cost']
    doc.total_actual_cost=data['actual_cost']
    doc.variance_amount=data['variance_amount']
    doc.variance_pct=data['variance_pct']
    doc.actual_landed_cost=data['actual_landed_cost']
    from logistics_wizard.costing_engine.audit_engine import audit_cost_sheet
    audit=audit_cost_sheet(doc,trade_case=case)
    doc.audit_warnings='\n'.join(str(v) for v in (audit.get('errors',[])+audit.get('warnings',[])))
    if doc.trade_type=='Export':
        profit=export_profit(doc)
        if profit['evidence_complete']:
            for key in ('export_revenue','export_cogs','export_logistics_cost','export_gross_margin','export_gross_margin_pct','export_net_profit','export_net_margin_pct'):
                doc.set(key,profit[key])
        else:
            doc.audit_warnings+='\n'+profit['evidence_message']
    # Update only costing caches; never save the whole shared Trade Case.
    case_factor=rate/case_rate
    frappe.db.set_value('Trade Case',case.name,{'estimated_landed_cost':money(Decimal(str(doc.total_purchase_value+doc.total_estimated_cost))*case_factor,precision),
        'actual_landed_cost':money(Decimal(str(doc.actual_landed_cost))*case_factor,precision),'cost_variance_pct':doc.variance_pct,
        'costs_finalized':int(data['cost_finalization_status']=='FINALIZED')},update_modified=False)


def on_lcv_event(lcv, method=None):
    # ERPNext has already validated/authorized this LCV transition. These are
    # system-owned derived caches, not a second human action on Trade Case.
    # Do not let lack of Case read rights block native accounting lifecycle;
    # keep this privileged context confined to exactly linked cache updates.
    actor=frappe.session.user
    try:
        frappe.set_user('Administrator')
        _sync_linked_lcv_caches(lcv)
    finally:
        frappe.set_user(actor)


def _sync_linked_lcv_caches(lcv):
    for name in frappe.get_all('Trade Cost Sheet',filters={'landed_cost_voucher':lcv.name,'docstatus':['!=',2],'status':['!=','Cancelled']},pluck='name'):
        doc=frappe.get_doc('Trade Cost Sheet',name)
        # The user has already passed ERPNext LCV permissions. Limit this hook to
        # derived fields on the directly linked sheet, never another module.
        data=summary(doc)
        frappe.db.set_value('Trade Cost Sheet',name,{k:data[k] for k in
            ('cost_finalization_status','costs_allocated')},update_modified=False)
        if not data['stock_cost_effective'] and doc.status=='Finalized':
            frappe.db.set_value('Trade Cost Sheet',name,'status','Verified',update_modified=False)
        frappe.db.set_value('Trade Case',doc.trade_case,'costs_finalized',int(data['cost_finalization_status']=='FINALIZED'),update_modified=False)
