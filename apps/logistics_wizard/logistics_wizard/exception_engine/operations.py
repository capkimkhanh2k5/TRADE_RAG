"""Live M6 operations. Real evidence, standard permissions and one caller transaction."""
from contextlib import contextmanager

import frappe
from html import escape as html_escape
from urllib.parse import urlencode
from frappe.utils import cint, getdate, get_datetime, now_datetime
from .rule_evaluator import evaluate_8_exception_rules, compute_trade_case_health

ACTIVE = ('Open','Investigating','Acknowledged','Pending Vendor','Escalated')
SEVERITY = {'Info':0,'Warning':1,'High':2,'Critical':3}
WAREHOUSE_RESPONSIBILITIES = ('Trưởng kho','Phụ trách bảo hiểm')
WAREHOUSE_ACTION_TITLES = tuple(label+': Xử lý chênh lệch nhập kho' for label in WAREHOUSE_RESPONSIBILITIES)


def live():
    return isinstance(getattr(frappe.local,'site',None),str)


def is_manager():
    user = getattr(getattr(frappe, 'session', None), 'user', None)
    if user == 'Administrator':
        return True
    roles = frappe.get_roles(user) if hasattr(frappe, 'get_roles') and user else []
    return any(r in ('System Manager', 'Logistics Manager') for r in (roles or []))


def build_hub_deep_link(case_id, tab='overview', exception_name=None, action_name=None):
    params = {'case_id': case_id, 'tab': tab or 'overview'}
    if exception_name:
        params['exception'] = exception_name
    if action_name:
        params['action'] = action_name
    return f'/desk/trade-case-overview?{urlencode(params)}'


def notify_assigned_user(user, subject, case_id, exception_name=None, action_name=None):
    if not live() or not user or user in ('Guest', frappe.session.user):
        return None
    deep_link = build_hub_deep_link(case_id, tab='overview', exception_name=exception_name, action_name=action_name)
    try:
        payload = {
            'doctype': 'Notification Log',
            'for_user': user,
            'from_user': frappe.session.user,
            'type': 'Alert',
            'document_type': 'Trade Case',
            'document_name': case_id,
            'subject': subject,
            'email_content': f'<p>{html_escape(str(subject))}</p><p><a href="{deep_link}">Mở trực tiếp trên Trade Case Overview &rarr;</a></p>',
        }
        if hasattr(frappe, 'get_meta') and frappe.get_meta('Notification Log').has_field('link'):
            payload['link'] = deep_link
        n = frappe.get_doc(payload)
        n.insert(ignore_permissions=True)
        return deep_link
    except Exception:
        if hasattr(frappe, 'log_error'):
            frappe.log_error(title='M6 Assignment Notification failed', message=frappe.get_traceback() if hasattr(frappe, 'get_traceback') else '')
        return None


def access(doc, action='read'):
    if frappe.session.user == 'Guest':
        frappe.throw('Authentication required', frappe.PermissionError)
    doc.check_permission(action)
    return doc


def case(case_id, lock=False):
    doc = access(frappe.get_doc('Trade Case',case_id))
    if lock:
        frappe.db.sql('select name from `tabTrade Case` where name=%s for update',(doc.name,))
    return doc


def require_assignment(owner,due):
    if not owner or not due:
        frappe.throw('Công việc được giao phải có User phụ trách và hạn xử lý; không tự đặt owner hoặc deadline.')
    enabled_user(owner)
    getdate(due)


def enabled_user(name):
    if name and (name in ('Guest',) or not frappe.db.get_value('User',name,'enabled')):
        frappe.throw('Người phụ trách phải là User đang hoạt động.')


def rows(doctype, case_id):
    # A hidden record makes the aggregate unverifiable, never silently Healthy.
    if not frappe.has_permission(doctype,'read'):
        frappe.throw('Không đủ quyền đọc '+doctype,frappe.PermissionError)
    return [access(frappe.get_doc(doctype,n)) for n in frappe.get_all(doctype,filters={'trade_case':case_id},pluck='name')]


def collect(case_id, as_of_date=None):
    tc=case(case_id)
    sig={'case_id':tc.name,'trade_type':tc.trade_type,'current_stage':tc.current_stage,
         'as_of_date':as_of_date,'shipments':[],'evidence_errors':[]}
    def evidence(key, loader):
        try:
            sig[key]=loader()
        except (frappe.PermissionError,frappe.DoesNotExistError):
            sig[key]={}
            sig['evidence_errors'].append(key+': không đủ quyền hoặc thiếu chứng từ để xác minh.')
        except Exception:
            sig[key]={}
            sig['evidence_errors'].append(key+': truy vấn thất bại; chưa xác minh được dữ liệu.')
    def shipments():
        names=set(frappe.get_all('Shipment Tracking',filters={'trade_case':tc.name},pluck='name'))
        names.update(r.shipment_tracking for r in tc.get('shipments',[]) if r.shipment_tracking)
        if tc.shipment_tracking:names.add(tc.shipment_tracking)
        result=[]
        now=get_datetime(as_of_date) if as_of_date else now_datetime()
        for name in sorted(names):
            doc=access(frappe.get_doc('Shipment Tracking',name))
            if doc.trade_case and doc.trade_case!=tc.name:
                frappe.throw('Shipment liên kết sai Trade Case.')
            if doc.status=='Cancelled':continue
            row={'shipment_id':name,'status':doc.status,'delay_days':doc.delay_days,
                 'current_eta':str(doc.eta) if doc.eta else None,'ata':str(doc.ata) if doc.ata else None,
                 'is_stale':bool(doc.is_stale)}
            if doc.last_synced_at:
                row['stale_hours']=max(0,(now-get_datetime(doc.last_synced_at)).total_seconds()/3600)
            elif doc.status not in ('Draft','Completed','Closed','Delivered'):
                sig['evidence_errors'].append('Shipment '+name+': chưa có last_synced_at.')
            if doc.status in ('Customs Clearance','Arrived Destination Port','Import Port','At Destination Port') and not doc.ata:
                sig['evidence_errors'].append('Shipment '+name+': thiếu ATA để xác minh thời gian lưu cảng.')
            result.append(row)
        return result
    evidence('shipments',shipments)
    if not isinstance(sig['shipments'],list):sig['shipments']=[]
    sig['shipment']=sig['shipments'][0] if sig['shipments'] else {}
    if not sig['shipments'] and tc.current_stage not in ('PO','SO','Booking'):
        sig['evidence_errors'].append('Shipment: chưa có evidence vận chuyển.')
    def documents():
        from logistics_wizard.document_engine.readiness_evaluator import compute_document_readiness_payload
        docs=rows('Trade Document',tc.name)
        if not docs:sig['evidence_errors'].append('Document: chưa có checklist để xác minh readiness.')
        return compute_document_readiness_payload(tc.name,[d.as_dict() for d in docs],tc.current_stage,as_of_date)
    evidence('documents',documents)
    def customs():
        from logistics_wizard.customs_engine.workflow_engine import compute_customs_readiness_payload
        docs=rows('Customs Declaration',tc.name)
        docs.sort(key=lambda d:str(d.modified),reverse=True)
        if not docs:
            sig['evidence_errors'].append('Customs: chưa có tờ khai để xác minh clearance.')
        by_shipment={}
        for doc in docs:
            key=doc.get('shipment_tracking') or ''
            if key not in by_shipment:
                by_shipment[key]=compute_customs_readiness_payload(tc.name,declaration=doc.as_dict(),
                    doc_readiness=sig.get('documents'),as_of_date=as_of_date)
        sig['customs_by_shipment']=by_shipment
        # Latest declaration per source; a clean primary must not hide another hold.
        values=list(by_shipment.values())
        return max(values,key=lambda c:(c.get('clearance_status')=='REJECTED' or (c.get('channel')=='Red' and c.get('clearance_status')!='CLEARED'),
                                       bool(c.get('is_overdue')),c.get('processing_days',0))) if values else compute_customs_readiness_payload(tc.name,None)
    evidence('customs',customs)
    def cost():
        from logistics_wizard.costing_engine.operations import summary,active_sheet
        doc=active_sheet(tc.name)
        if not doc:
            sig['evidence_errors'].append('Cost: chưa có Cost Sheet để xác minh chi phí.')
            return {}
        return summary(doc)
    evidence('cost',cost)
    if tc.trade_type=='Import':
        def warehouse():
            from logistics_wizard.warehouse_engine.api import _warehouse_status
            docs=rows('Trade Warehouse Receipt',tc.name)
            statuses=[_warehouse_status(tc.name,d.as_dict()) for d in docs]
            if not statuses:
                sig['evidence_errors'].append('Warehouse: chưa có phiếu để xác minh kiểm đếm/PR.')
                return {}
            # Preserve each discrepancy; never let a newer clean receipt hide it.
            bad=[s for s in statuses if s.get('discrepancy_alert') and not s.get('discrepancy_resolved')]
            result=dict((bad or statuses)[-1])
            if bad:
                result['discrepancy_details']='; '.join(s.get('discrepancy_details') or s['receipt_name'] for s in bad)
                result['damaged_qty']=sum(float(s.get('damaged_qty') or 0) for s in bad)
                result['container_seal_intact']=all(s.get('container_seal_intact',True) for s in bad)
            result['warehouse_ready']=all(s.get('warehouse_ready') for s in statuses)
            physical=[s for s in statuses if s.get('discrepancy_alert')]
            result['discrepancy_resolved']=bool(physical) and all(s.get('discrepancy_resolved') for s in physical)
            result['receipts']=statuses
            return result
        evidence('warehouse',warehouse)
    else:sig['warehouse']={}
    return sig


def exceptions(case_id):
    case(case_id)
    return [d.as_dict() for d in rows('Shipment Exception',case_id)]


def health(case_id, signals=None, excs=None):
    return compute_trade_case_health(signals if signals is not None else collect(case_id),
        excs if excs is not None else exceptions(case_id))


def sync_trade_case_exception_and_health(case_id, health_override=None):
    # Derived cache only. Ignore caller-supplied health: live evidence is authoritative.
    excs=exceptions(case_id)
    active=[e for e in excs if e['status'] in ACTIVE]
    data={'open_exceptions_count':len(active),'critical_exceptions_count':sum(e['severity']=='Critical' for e in active),
          'overall_health':health(case_id,excs=excs)['status']}
    frappe.db.set_value('Trade Case',case_id,data,update_modified=False)
    return dict(data,case_id=case_id)


@contextmanager
def batch():
    old=frappe.flags.m6_batch
    frappe.flags.m6_batch=True
    try:yield
    finally:frappe.flags.m6_batch=old


def raise_exception_from_rule(case_id, rule_code, exception_type, severity, title, description,
        department='Logistics', source_module='Manual', due_date=None, assigned_to=None,
        shipment_tracking=None, delay_days=0, reference_doctype=None, reference_name=None):
    tc=case(case_id,lock=True)
    if tc.status in ('Closed','Cancelled','Completed'):frappe.throw('Case đã đóng/hủy.')
    enabled_user(assigned_to)
    if exception_type=='Warehouse Discrepancy':
        responsibility_note='Trách nhiệm: '+' và '.join(WAREHOUSE_RESPONSIBILITIES)+'.'
        if responsibility_note not in (description or ''):
            description=(description or '')+'\n'+responsibility_note
    if shipment_tracking:
        st=access(frappe.get_doc('Shipment Tracking',shipment_tracking))
        linked=st.trade_case==case_id or tc.shipment_tracking==st.name or any(r.shipment_tracking==st.name for r in tc.get('shipments',[]))
        if not linked:frappe.throw('Shipment không thuộc Trade Case.')
    filters={'trade_case':case_id,'rule_code':rule_code,'shipment_tracking':shipment_tracking or ['is','not set']}
    names=frappe.get_all('Shipment Exception',filters=filters,pluck='name',order_by='creation desc') if rule_code else []
    docs=[access(frappe.get_doc('Shipment Exception',n)) for n in names]
    active=[d for d in docs if d.status in ACTIVE]
    if not active and docs:
        # No automatic reopen/recurrence policy has been approved.
        return {'success':True,'created':False,'suppressed':True,'name':docs[0].name,'case_id':case_id}
    from .api import _append_audit
    if active:
        doc=access(active[0],'write')
        # Evidence is refreshed without changing manual workflow/assignment/SLA.
        if doc.status!='Escalated' and not doc.escalation_level:doc.severity=severity
        elif SEVERITY.get(severity,0)>SEVERITY.get(doc.severity,0):doc.severity=severity
        doc.title=title;doc.description=description;doc.delay_days=cint(delay_days)
        doc.save()
        return {'success':True,'created':False,'name':doc.name,'case_id':case_id}
    doc=frappe.get_doc(dict(doctype='Shipment Exception',trade_case=case_id,rule_code=rule_code,
        exception_type=exception_type,severity=severity,title=title,description=description,department=department,
        source_module=source_module,status='Open',due_date=due_date,assigned_to=assigned_to,
        shipment_tracking=shipment_tracking,delay_days=cint(delay_days),reference_doctype=reference_doctype,
        reference_name=reference_name,audit_log=_append_audit('',f'Exception raised by {rule_code or "Manual"} ({severity})')))
    doc.insert()
    return {'success':True,'created':True,'name':doc.name,'case_id':case_id}


def evaluate_case_exceptions(case_id, signals=None, auto_create=True, as_of_date=None):
    auto_create=bool(cint(auto_create))
    if signals is not None:frappe.throw('Live M6 chỉ nhận evidence từ server; không nhận signals của client.')
    request=getattr(frappe.local,'request',None)
    if auto_create and request and request.method!='POST':frappe.throw('Mutation requires POST',frappe.PermissionError)
    case(case_id,lock=auto_create)
    sig=collect(case_id,as_of_date)
    candidates=evaluate_8_exception_rules(case_id,sig,as_of_date)
    created=[];updated=[];suppressed=[]
    if auto_create:
        with batch():
            for c in candidates:
                res=raise_exception_from_rule(case_id,**c)
                (suppressed if res.get('suppressed') else created if res['created'] else updated).append(res['name'])
    excs=exceptions(case_id)
    result_health=health(case_id,sig,excs)
    active=[e for e in excs if e['status'] in ACTIVE]
    if auto_create:
        frappe.db.set_value('Trade Case',case_id,{'open_exceptions_count':len(active),
            'critical_exceptions_count':sum(e['severity']=='Critical' for e in active),'overall_health':result_health['status']},update_modified=False)
    return dict(success=True,case_id=case_id,triggered_rules=[c['rule_code'] for c in candidates],triggered_count=len(candidates),
        created_count=len(created),updated_count=len(updated),created_exceptions=created,open_exceptions_count=len(active),
        health=result_health,suppressed_exceptions=suppressed,evidence_errors=sig['evidence_errors'])


def get_case_exceptions_summary(case_id,as_of_date=None):
    # Format through the existing contract, using permission-checked real rows.
    excs=exceptions(case_id)
    active=[e for e in excs if e['status'] in ACTIVE]
    today=getdate(as_of_date) if as_of_date else getdate()
    signals=collect(case_id,as_of_date)
    customs=signals.get('customs') or {}
    red_export=signals.get('trade_type')=='Export' and customs.get('channel')=='Red' and customs.get('clearance_status')!='CLEARED'
    def port_lead(e):
        return bool(red_export and e['rule_code']=='RULE_03_CUSTOMS_OVERDUE' and e['exception_type']=='Customs Hold' and e['severity']=='Critical')
    active.sort(key=lambda e:(not port_lead(e),-SEVERITY[e['severity']],str(e.get('due_date') or '9999'),e['name']))
    items=[dict(id=e['name'],rule_code=e['rule_code'],exception_type=e['exception_type'],severity=e['severity'].upper(),
        title=('Cần xác minh PR nhập kho và hoàn tất Landed Cost (LCV)' if e['rule_code']=='RULE_07_COST_NOT_FINALIZED' and not (signals.get('warehouse') or {}).get('stock_receipt_effective') else e['title']),owner=e['assigned_to'] or 'Unassigned',department=e['department'],due_date=str(e['due_date']) if e['due_date'] else None,
        status=e['status'],escalation_level=e['escalation_level'],source_module=e['source_module'],shipment_tracking=e['shipment_tracking'],
        port_lead_assignment=port_lead(e),
        responsibilities=[dict(label=label,action_title=title) for label,title in zip(WAREHOUSE_RESPONSIBILITIES,WAREHOUSE_ACTION_TITLES)] if e['exception_type']=='Warehouse Discrepancy' else [],
        can_write=bool(frappe.has_permission('Shipment Exception','write',frappe.get_doc('Shipment Exception',e['name'])))) for e in active]
    work = rows('Trade Action Item', case_id)
    for item in items:
        linked = [a for a in work if a.shipment_exception == item['id'] and a.status != 'Cancelled']
        item['action_progress'] = dict(completed=sum(a.status == 'Completed' for a in linked), total=len(linked))
        message_count = len(getattr(frappe.local, 'message_log', None) or [])
        try:
            item['resolution_blockers'] = resolution_blockers(frappe.get_doc('Shipment Exception', item['id']))
        except (frappe.PermissionError, frappe.DoesNotExistError):
            frappe.local.message_log = (getattr(frappe.local, 'message_log', None) or [])[:message_count]
            item['resolution_blockers'] = ['Chưa đủ quyền hoặc thiếu chứng từ để xác minh điều kiện giải quyết sự cố.']
        if linked and any(a.status != 'Completed' for a in linked):
            item['resolution_blockers'].append('Còn công việc chưa hoàn thành; cần rà soát trước khi xác nhận xử lý.')
    return dict(case_id=case_id,total_open=len(active),critical_count=sum(e['severity']=='Critical' for e in active),all_count=len(excs),items=items,
        overdue=sum(bool(e['due_date'] and getdate(e['due_date'])<today) for e in active),
        due_soon=sum(bool(e['due_date'] and 0<=(getdate(e['due_date'])-today).days<=2) for e in active),health=health(case_id,signals=signals,excs=excs))


def exception_doc(name):
    initial=access(frappe.get_doc('Shipment Exception',name))
    case(initial.trade_case,lock=True)
    return access(frappe.get_doc('Shipment Exception',name,for_update=True),'write')


def assign_exception(exception_name,assigned_to,department=None,due_date=None,status=None,notes=None):
    doc=exception_doc(exception_name)
    if doc.status not in ACTIVE:frappe.throw('Không phân công lại sự cố đã xử lý.')
    require_assignment(assigned_to,due_date or doc.due_date)
    if status and status not in ACTIVE:frappe.throw('Dùng thao tác Resolve/Close có kết quả xử lý.')
    if status=='Escalated' and doc.status!='Escalated':frappe.throw('Dùng thao tác Escalate.')
    if doc.status=='Escalated' and status and status!='Escalated':frappe.throw('Giữ trạng thái escalation hiện tại.')
    doc.assigned_to=assigned_to
    if department:doc.department=department
    if due_date:doc.due_date=getdate(due_date)
    doc.status=status or ('Investigating' if doc.status=='Open' else doc.status)
    from .api import _append_audit
    doc.audit_log=_append_audit(doc.audit_log,f'Assigned to {assigned_to}: {notes or ""}')
    doc.save()
    if notes:doc.add_comment('Comment',text=notes)
    deep_link = notify_assigned_user(
        assigned_to,
        f'[{doc.trade_case}] Bạn được phân công xử lý sự cố: {doc.title or doc.name}',
        doc.trade_case,
        exception_name=doc.name,
    )
    return dict(success=True,name=doc.name,status=doc.status,assigned_to=doc.assigned_to,deep_link=deep_link)


def escalate_exception(exception_name,escalated_to=None,reason=None):
    doc=exception_doc(exception_name)
    if doc.status not in ACTIVE:frappe.throw('Không escalate sự cố đã xử lý.')
    enabled_user(escalated_to)
    if escalated_to:require_assignment(escalated_to,doc.due_date)
    doc.escalation_level=min(2,cint(doc.escalation_level)+1);doc.status='Escalated'
    doc.severity='High' if doc.severity in ('Info','Warning') else 'Critical' if doc.severity=='High' else doc.severity
    if escalated_to:doc.escalated_to=escalated_to
    doc.escalated_at=now_datetime()
    from .api import _append_audit
    doc.audit_log=_append_audit(doc.audit_log,f'Escalated to Level {doc.escalation_level}: {reason or ""}')
    doc.save()
    if reason:doc.add_comment('Comment',text=reason)
    return dict(success=True,name=doc.name,status=doc.status,severity=doc.severity,escalation_level=doc.escalation_level)


def resolve_exception(exception_name,resolution_notes,status='Resolved',user=None):
    doc=exception_doc(exception_name)
    if status not in ('Resolved','Closed'):frappe.throw('Trạng thái đích phải là Resolved hoặc Closed.')
    if not str(resolution_notes or '').strip():frappe.throw('Kết quả xử lý là bắt buộc.')
    if doc.status=='Closed':frappe.throw('Sự cố đã Closed; giữ nguyên hồ sơ legacy.')
    doc.status=status;doc.resolution_notes=resolution_notes
    doc.resolved_by=frappe.session.user;doc.resolved_at=now_datetime()
    from .api import _append_audit
    doc.audit_log=_append_audit(doc.audit_log,f'Marked {status}: {resolution_notes}')
    doc.save()
    return dict(success=True,name=doc.name,case_id=doc.trade_case,status=doc.status,resolved_by=doc.resolved_by)


def warehouse_action_name(case_id,exception_name,title,exclude=None):
    # A locking read sees a concurrent commit even if this transaction already read the Case.
    names=frappe.db.sql('''select name from `tabTrade Action Item`
        where trade_case=%s and shipment_exception=%s and action_title=%s and name!=%s
        order by creation asc limit 1 for update''',(case_id,exception_name,title,exclude or ''))
    return names[0][0] if names else None


def create_action_item(case_id,action_title,department='Logistics',owner_user=None,owner_name=None,due_date=None,
                       priority='Medium',shipment_exception=None,notes=None):
    case(case_id,lock=True);enabled_user(owner_user)
    if not str(action_title or '').strip():frappe.throw('Nội dung hành động là bắt buộc.')
    action_title = str(action_title).strip()
    if not frappe.has_permission('Trade Action Item', 'create'):
        frappe.throw('Không đủ quyền tạo công việc.', frappe.PermissionError)
    if shipment_exception:
        exc=access(frappe.get_doc('Shipment Exception',shipment_exception))
        if exc.trade_case!=case_id:frappe.throw('Exception không thuộc Trade Case.')
        if exc.exception_type=='Warehouse Discrepancy' and action_title in WAREHOUSE_ACTION_TITLES:
            require_assignment(owner_user,due_date)
            if not frappe.has_permission('Trade Action Item','create'):
                frappe.throw('Không đủ quyền tạo Trade Action Item.',frappe.PermissionError)
            # The Case lock serializes retries; completed work is reused too, never reopened.
            existing_name=warehouse_action_name(case_id,shipment_exception,action_title)
            if existing_name:
                existing=access(frappe.get_doc('Trade Action Item',existing_name))
                return dict(success=True,name=existing.name,case_id=case_id,action_title=existing.action_title,status=existing.status,created=False)
            department=exc.department or 'Warehouse'
    existing = frappe.get_all('Trade Action Item', filters={'trade_case':case_id,
        'shipment_exception':shipment_exception or ['is','not set'], 'action_title':action_title,
        'status':['!=','Cancelled']}, pluck='name', limit=1)
    if existing:
        doc = access(frappe.get_doc('Trade Action Item', existing[0]))
        return dict(success=True, created=False, name=doc.name, case_id=case_id, status=doc.status)
    doc=frappe.get_doc(dict(doctype='Trade Action Item',trade_case=case_id,shipment_exception=shipment_exception,
        action_title=action_title,department=department,owner_user=owner_user,
        owner_name=frappe.db.get_value('User',owner_user,'full_name') if owner_user else None,
        due_date=getdate(due_date) if due_date else None,priority=priority,status='Open',notes=notes))
    doc.insert()
    deep_link = notify_assigned_user(
        owner_user,
        f'[{case_id}] Bạn được giao việc: {action_title}',
        case_id,
        exception_name=shipment_exception,
        action_name=doc.name,
    )
    return dict(success=True,name=doc.name,case_id=case_id,action_title=doc.action_title,status=doc.status,deep_link=deep_link)


def update_action_item(action_name,status=None,owner_user=None,due_date=None,notes=None):
    initial=access(frappe.get_doc('Trade Action Item',action_name))
    case(initial.trade_case,lock=True)
    doc=access(frappe.get_doc('Trade Action Item',action_name,for_update=True),'write')
    if doc.status in ('Completed','Cancelled') and status and status!=doc.status:frappe.throw('Chưa có policy reopen Action Item.')
    if owner_user is not None:
        enabled_user(owner_user);doc.owner_user=owner_user or None
    if due_date is not None:doc.due_date=getdate(due_date) if due_date else None
    if status:doc.status=status
    if notes is not None:doc.notes=notes
    if doc.status=='Completed':
        if not str(doc.notes or '').strip():frappe.throw('Ghi kết quả trước khi hoàn thành hành động.')
        doc.completed_by=frappe.session.user;doc.completed_at=now_datetime()
    doc.save()
    return dict(success=True,name=doc.name,status=doc.status,completed_by=doc.completed_by)


def complete_action_item(action_name,notes=None,user=None):
    return update_action_item(action_name,status='Completed',notes=notes)


def reopen_action_item(action_name, reason, due_date=None):
    """Manager-only audited reopen for Completed/Cancelled Trade Action Items."""
    if not is_manager():
        frappe.throw('Chỉ System Manager hoặc Logistics Manager mới có quyền mở lại Action Item đã đóng.', frappe.PermissionError)
    clean_reason = str(reason or '').strip()
    if not clean_reason:
        frappe.throw('Lý do mở lại Action Item là bắt buộc để lưu audit.')
    initial = access(frappe.get_doc('Trade Action Item', action_name))
    case(initial.trade_case, lock=True)
    doc = access(frappe.get_doc('Trade Action Item', action_name, for_update=True), 'write')
    if doc.status not in ('Completed', 'Cancelled'):
        frappe.throw('Chỉ mở lại được Action Item đang ở trạng thái Completed hoặc Cancelled.')
    prev_status = doc.status
    doc.status = 'Open'
    doc.completed_by = None
    doc.completed_at = None
    if due_date is not None:
        doc.due_date = getdate(due_date) if due_date else None
    audit_line = f'[REOPENED ({prev_status} -> Open) by {frappe.session.user} at {str(now_datetime())[:19]}]: {clean_reason}'
    doc.notes = f'{doc.notes}\n{audit_line}'.strip() if doc.notes else audit_line
    doc.flags.allow_manager_reopen = True
    doc.save()
    doc.add_comment('Comment', text=audit_line)
    return dict(success=True, name=doc.name, status=doc.status, audit_note=audit_line)


def get_admin_workload_sla(department=None):
    """Aggregate open/overdue Trade Action Items and active/critical Shipment Exceptions by assignee & department."""
    if frappe.session.user == 'Guest':
        frappe.throw('Authentication required', frappe.PermissionError)
    if not is_manager():
        frappe.throw('Chỉ System Manager hoặc Logistics Manager mới có quyền xem Workload & SLA toàn hệ thống.', frappe.PermissionError)
    today = getdate(str(now_datetime())[:10])
    act_filters = {'status': ['in', ['Open', 'In Progress']]}
    exc_filters = {'status': ['in', list(ACTIVE)]}
    if department:
        act_filters['department'] = department
        exc_filters['department'] = department

    actions = frappe.get_all(
        'Trade Action Item',
        filters=act_filters,
        fields=['name', 'trade_case', 'shipment_exception', 'action_title', 'department', 'owner_user', 'owner_name', 'due_date', 'priority', 'status'],
        order_by='due_date asc',
    ) or []
    exceptions = frappe.get_all(
        'Shipment Exception',
        filters=exc_filters,
        fields=['name', 'trade_case', 'exception_type', 'title', 'department', 'assigned_to', 'severity', 'status', 'due_date', 'escalation_level'],
        order_by='due_date asc',
    ) or []

    by_user = {}
    def _bucket(user_key, display_name, dept):
        k = user_key or 'Unassigned'
        if k not in by_user:
            by_user[k] = {
                'user': k,
                'display_name': display_name or k,
                'departments': set(),
                'open_actions': 0,
                'overdue_actions': 0,
                'open_exceptions': 0,
                'critical_exceptions': 0,
                'overdue_exceptions': 0,
            }
        if dept:
            by_user[k]['departments'].add(dept)
        return by_user[k]

    overdue_items = []
    for a in actions:
        b = _bucket(a.get('owner_user'), a.get('owner_name') or a.get('owner_user') or 'Chưa phân công', a.get('department'))
        b['open_actions'] += 1
        is_overdue = bool(a.get('due_date') and getdate(a.get('due_date')) < today)
        if is_overdue:
            b['overdue_actions'] += 1
            overdue_items.append({
                'kind': 'Action',
                'id': a.get('name'),
                'case_id': a.get('trade_case'),
                'exception_id': a.get('shipment_exception'),
                'title': a.get('action_title'),
                'owner': b['display_name'],
                'department': a.get('department') or 'Logistics',
                'due_date': str(a.get('due_date')),
                'severity': a.get('priority') or 'Medium',
                'deep_link': build_hub_deep_link(a.get('trade_case'), tab='overview', exception_name=a.get('shipment_exception'), action_name=a.get('name')),
            })

    for e in exceptions:
        b = _bucket(e.get('assigned_to'), e.get('assigned_to') or 'Chưa phân công', e.get('department'))
        b['open_exceptions'] += 1
        if str(e.get('severity') or '').lower() == 'critical':
            b['critical_exceptions'] += 1
        is_overdue = bool(e.get('due_date') and getdate(e.get('due_date')) < today)
        if is_overdue:
            b['overdue_exceptions'] += 1
            overdue_items.append({
                'kind': 'Exception',
                'id': e.get('name'),
                'case_id': e.get('trade_case'),
                'exception_id': e.get('name'),
                'title': e.get('title') or e.get('exception_type'),
                'owner': b['display_name'],
                'department': e.get('department') or 'Logistics',
                'due_date': str(e.get('due_date')),
                'severity': e.get('severity') or 'Warning',
                'deep_link': build_hub_deep_link(e.get('trade_case'), tab='overview', exception_name=e.get('name')),
            })

    workload = []
    for row in by_user.values():
        row['departments'] = sorted(row['departments'])
        row['total_overdue'] = row['overdue_actions'] + row['overdue_exceptions']
        workload.append(row)
    workload.sort(key=lambda r: (-r['total_overdue'], -(r['open_actions'] + r['open_exceptions']), r['user']))

    return {
        'success': True,
        'summary': {
            'total_open_actions': len(actions),
            'total_overdue_actions': sum(r['overdue_actions'] for r in workload),
            'total_open_exceptions': len(exceptions),
            'total_overdue_exceptions': sum(r['overdue_exceptions'] for r in workload),
            'total_critical_exceptions': sum(r['critical_exceptions'] for r in workload),
        },
        'workload': workload,
        'overdue_items': overdue_items[:30],
    }


def get_case_action_items(case_id,include_completed=False):
    case(case_id)
    docs=rows('Trade Action Item',case_id)
    docs.sort(key=lambda d:(str(d.due_date or '9999'),d.name))
    return [dict(id=d.name,date=str(d.due_date) if d.due_date else None,action=d.action_title,
        department=d.department,owner=d.owner_name or d.owner_user or 'Unassigned',priority=d.priority,status=d.status,
        notes=d.notes,shipment_exception=d.shipment_exception,can_write=bool(frappe.has_permission(d.doctype,'write',d)))
        for d in docs if cint(include_completed) or d.status in ('Open','In Progress')]


def scheduled_evaluate_all_active_cases(as_of_date=None,case_ids=None):
    """Existing hourly policy; optional internal QA scope, never exposed by whitelist."""
    if frappe.session.user!='Administrator':frappe.throw('Scheduler requires system context',frappe.PermissionError)
    from logistics_wizard.master_config import get_trade_thresholds
    if not get_trade_thresholds().get('auto_create_exceptions',True):
        return dict(success=True,skipped=True,cases_evaluated=0,exceptions_created=0,escalated_count=0)
    ids=case_ids if case_ids is not None else frappe.get_all('Trade Case',filters={'status':['not in',['Closed','Cancelled','Completed']]},pluck='name')
    result=dict(success=True,cases_evaluated=0,exceptions_created=0,escalated_count=0,failures=[])
    for cid in ids:
        frappe.db.savepoint('m6_case')
        try:
            res=evaluate_case_exceptions(cid,auto_create=True,as_of_date=as_of_date)
            escalations=0
            for doc in rows('Shipment Exception',cid):
                if doc.status in ('Open','Investigating','Pending Vendor') and not doc.escalation_level and doc.due_date and getdate(doc.due_date)<getdate(as_of_date):
                    escalate_exception(doc.name,reason='Tự động escalation do quá hạn xử lý (SLA Overdue)')
                    escalations+=1
            result['cases_evaluated']+=1;result['exceptions_created']+=res['created_count'];result['escalated_count']+=escalations
        except Exception:
            frappe.db.rollback(save_point='m6_case')
            result['success']=False;result['failures'].append(cid)
            frappe.log_error(title='M6 scheduled evaluation failed',message=frappe.get_traceback())
    # Frappe ScheduledJobType/worker owns commit/rollback; no hidden partial commit.
    if result['failures']:
        raise RuntimeError('M6 scheduler failed for Cases: '+', '.join(result['failures']))
    return result


def resolution_blockers(doc):
    """Same evidence gate for API and native form; completed work never auto-resolves."""
    if doc.exception_type == 'Warehouse Discrepancy' or doc.rule_code == 'RULE_08_WAREHOUSE_DISCREPANCY':
        actions = rows('Trade Action Item', doc.trade_case)
        blockers = ['Chưa hoàn thành công việc: '+title for title in WAREHOUSE_ACTION_TITLES
                if not any(a.shipment_exception == doc.name and a.action_title == title and a.status == 'Completed'
                           for a in actions)]
        if not doc.reference_name or doc.reference_doctype != 'Trade Warehouse Receipt':
            blockers.append('Cần liên kết sự cố với đúng phiếu kho có bằng chứng xử lý.')
        else:
            from logistics_wizard.warehouse_engine.discrepancy import status
            receipt = access(frappe.get_doc('Trade Warehouse Receipt', doc.reference_name))
            if receipt.trade_case != doc.trade_case:
                blockers.append('Phiếu kho không thuộc hồ sơ của sự cố.')
            else:
                recovery = status(receipt)
                if not recovery['verified']:blockers.append(recovery['reason'])
                elif recovery.get('exception_name') != doc.name:
                    blockers.append('Phương án được chấp thuận không thuộc sự cố này; không dùng bằng chứng của sự cố khác.')
        return blockers
    if doc.rule_code == 'RULE_07_COST_NOT_FINALIZED' or doc.exception_type in ('Cost Not Finalized', 'LCV Warning'):
        from logistics_wizard.stage_gate import evaluate
        result = evaluate(doc.trade_case)
        blockers = [i['reason'] for i in result['items'] if i['key'] == 'lcv_allocated' and not i['passed']]
        signals = collect(doc.trade_case)
        receipts = (signals.get('warehouse') or {}).get('receipts') or []
        if not receipts or not all(r.get('stock_receipt_effective') and r.get('purchase_receipt_docstatus') == 1 for r in receipts):
            blockers.insert(0, 'Chưa xác minh PR Submitted có hiệu lực; chưa thể xác nhận hàng đã nhập kho.')
        return blockers
    return []


def validate_exception(doc):
    if doc.shipment_tracking and not doc.trade_case:
        doc.trade_case=access(frappe.get_doc('Shipment Tracking',doc.shipment_tracking)).trade_case
    # Legacy shipment-only incidents belong to M1 and remain valid. Public M6
    # case APIs still require Case access; do not redefine M1's native contract.
    tc=case(doc.trade_case,lock=True) if doc.trade_case else None
    if doc.shipment_tracking:
        st=access(frappe.get_doc('Shipment Tracking',doc.shipment_tracking))
        if tc and not (st.trade_case==tc.name or tc.shipment_tracking==st.name or any(r.shipment_tracking==st.name for r in tc.get('shipments',[]))):
            frappe.throw('Shipment không thuộc Trade Case.')
    enabled_user(doc.assigned_to);enabled_user(doc.escalated_to)
    old=doc.get_doc_before_save()
    assignment_changed=not old or any(old.get(f)!=doc.get(f) for f in ('assigned_to','due_date','status'))
    if assignment_changed and doc.status in ACTIVE and (doc.assigned_to or doc.status in ('Investigating','Acknowledged','Pending Vendor')):
        require_assignment(doc.assigned_to,doc.due_date)
    if old:
        if old.trade_case!=doc.trade_case or old.shipment_tracking!=doc.shipment_tracking or old.rule_code!=doc.rule_code:
            frappe.throw('Không đổi định danh Case/Shipment/rule của sự cố đã tạo.')
        if old.status in ('Resolved','Closed') and doc.status not in ('Resolved','Closed'):
            frappe.throw('Chưa có policy reopen sự cố đã xử lý.')
        if old.status=='Closed' and doc.status!='Closed':frappe.throw('Sự cố đã Closed.')
        if cint(doc.escalation_level)<cint(old.escalation_level):frappe.throw('Không tự hạ escalation level.')
        if old.status=='Escalated' and doc.status in ACTIVE and doc.status!='Escalated':frappe.throw('Không tự hạ trạng thái Escalated.')
        doc.audit_log=old.audit_log
    if doc.status in ('Resolved','Closed'):
        if not old or (old.status != doc.status and old.status != 'Closed'):
            blockers = resolution_blockers(doc)
            if blockers:frappe.throw('Chưa thể xác nhận xử lý: '+'; '.join(blockers))
        if not str(doc.resolution_notes or '').strip():frappe.throw('Kết quả xử lý là bắt buộc.')
        if not old or old.status!=doc.status or old.resolution_notes!=doc.resolution_notes:
            doc.resolved_by=frappe.session.user;doc.resolved_at=now_datetime()
        else:doc.resolved_by=old.resolved_by;doc.resolved_at=old.resolved_at
    else:doc.resolved_by=None;doc.resolved_at=None
    if old:
        from .api import _append_audit
        changes=[f'{f}: {old.get(f)} → {doc.get(f)}' for f in ('status','assigned_to','due_date','severity','escalation_level') if old.get(f)!=doc.get(f)]
        if changes:doc.audit_log=_append_audit(doc.audit_log,'; '.join(changes))
        if doc.status in ('Resolved','Closed') and (old.status!=doc.status or old.resolution_notes!=doc.resolution_notes):
            doc.audit_log=_append_audit(doc.audit_log,f'Marked {doc.status}: {doc.resolution_notes}')
    if doc.is_new() and doc.rule_code and tc:
        filters={'trade_case':doc.trade_case,'rule_code':doc.rule_code,'shipment_tracking':doc.shipment_tracking or ['is','not set'],'status':['in',list(ACTIVE)]}
        if frappe.db.exists('Shipment Exception',filters):frappe.throw('Sự cố đang hoạt động đã tồn tại cho rule và nguồn này.')


def validate_action(doc):
    case(doc.trade_case,lock=True)
    enabled_user(doc.owner_user)
    if doc.shipment_exception:
        exc=access(frappe.get_doc('Shipment Exception',doc.shipment_exception))
        if exc.trade_case!=doc.trade_case:frappe.throw('Action Item và Exception phải cùng Trade Case.')
    doc.owner_name=frappe.db.get_value('User',doc.owner_user,'full_name') if doc.owner_user else None
    old=doc.get_doc_before_save()
    if doc.shipment_exception and exc.exception_type=='Warehouse Discrepancy':
        if old and old.action_title in WAREHOUSE_ACTION_TITLES and old.action_title!=doc.action_title:
            frappe.throw('Giữ nội dung định danh trách nhiệm kho/bảo hiểm; bổ sung chi tiết trong ghi chú.')
        if doc.action_title in WAREHOUSE_ACTION_TITLES:
            if warehouse_action_name(doc.trade_case,doc.shipment_exception,doc.action_title,exclude=doc.name):
                frappe.throw('Công việc cho trách nhiệm này đã tồn tại.')
    # Legacy unassigned records may retain notes; a new/formal assignment cannot omit its owner or deadline.
    if not old or (doc.status!='Cancelled' and any(old.get(f)!=doc.get(f) for f in ('owner_user','due_date','status'))):
        require_assignment(doc.owner_user,doc.due_date)
    if doc.due_date and doc.status not in ('Completed','Cancelled') and (not old or (old.due_date and getdate(old.due_date)!=getdate(doc.due_date)) or not old.due_date):
        if getdate(doc.due_date) < getdate(str(now_datetime())[:10]):
            frappe.throw('Hạn xử lý (Due Date) không được nhỏ hơn ngày hôm nay.')
    if old and (old.trade_case!=doc.trade_case or old.shipment_exception!=doc.shipment_exception):
        frappe.throw('Không đổi liên kết Case/Exception sau khi tạo Action Item.')
    if old and old.status in ('Completed','Cancelled') and doc.status!=old.status and not getattr(getattr(doc,'flags',None),'allow_manager_reopen',False):
        frappe.throw('Chưa có policy reopen Action Item đã kết thúc.')
    if doc.status=='Completed':
        if not str(doc.notes or '').strip():frappe.throw('Ghi kết quả xử lý trước khi Completed.')
        if not old or old.status!='Completed':doc.completed_by=frappe.session.user;doc.completed_at=now_datetime()
        else:doc.completed_by=old.completed_by;doc.completed_at=old.completed_at
    else:doc.completed_by=None;doc.completed_at=None
