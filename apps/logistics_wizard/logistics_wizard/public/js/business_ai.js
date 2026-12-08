/* Dùng Copilot hiện có; mọi hành động được backend xác minh lại khi bấm. */
(function(root, frappe) {
    'use strict';
    const esc = v => frappe.utils.escape_html(String(v == null ? '' : v));
    const AI_SPARKLE_SVG = '<svg class="lw-ai-sparkle-icon" width="13" height="13" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2L14.4 8.6L21 11L14.4 13.4L12 20L9.6 13.4L3 11L9.6 8.6L12 2Z"/><path d="M19.5 2L20.4 4.6L23 5.5L20.4 6.4L19.5 9L18.6 6.4L16 5.5L18.6 4.6L19.5 2Z" opacity="0.85"/></svg>';
    const labels = {
        cost: 'AI phân tích chi phí',
        warehouse: 'AI hỗ trợ tiếp nhận',
        exception: 'AI hỗ trợ sự cố'
    };
    const moduleBadges = {
        cost: 'Chi phí & Phân bổ LCV',
        warehouse: 'Tiếp nhận & Kiểm đếm kho',
        exception: 'Sự cố & Công việc xử lý'
    };
    const api = 'logistics_wizard.copilot_engine.business_tasks.';

    async function call(method, args) {
        const r = await frappe.call({method, args, type: 'POST'});
        if (r.exc || !r.message || r.message.success === false) {
            throw new Error(r.message?.error || 'Không xác minh được phản hồi máy chủ.');
        }
        return r.message;
    }

    function button(task, caseId, document = '', customLabel, opts = {}) {
        const fullTitle = opts.title || (customLabel && customLabel !== 'AI' ? customLabel : labels[task]) || 'AI';
        const text = opts.compact ? 'AI' : (customLabel || labels[task]);
        const extraCls = opts.extraClass ? (' ' + opts.extraClass) : '';
        return `<button type="button" class="btn btn-xs btn-default btn-lw-ai btn-m46-ai${extraCls}" data-business-ai="${esc(task)}" data-case="${esc(caseId)}" data-document="${esc(document)}" data-closed="${opts.closed ? '1' : ''}" title="${esc(fullTitle)}" aria-label="${esc(fullTitle)}">${AI_SPARKLE_SVG}<span>${esc(text)}</span></button>`;
    }

    function ensureHeaderRight($hdr) {
        if (!$hdr || !$hdr.length || typeof $hdr.find !== 'function') return null;
        let $right = $hdr.find('> .tc-card-header-right');
        if (!$right.length) {
            $right = root.jQuery('<div class="tc-card-header-right"></div>');
            const $siblings = $hdr.children().not('.tc-card-title');
            $hdr.append($right);
            if ($siblings.length) $right.append($siblings);
        }
        return $right;
    }

    function mountHeaderButton($hdr, buttonHtml, removeSelector = '') {
        const $right = ensureHeaderRight($hdr);
        if (!$right) return;
        if (removeSelector) $right.find(removeSelector).remove();
        $right.find('[data-business-ai]').remove();
        if (buttonHtml) $right.append(buttonHtml);
    }

    function controls(task, caseId, document, steps = [], opts = {}) {
        const ids = {
            cost: ['cost-sheet', 'cost-dashboard'],
            warehouse: ['warehouse-plan', 'warehouse-count', 'purchase-receipt'],
            exception: ['actions']
        }[task];
        const filteredSteps = (steps || []).filter(s => {
            if (!ids.includes(s.id)) return false;
            if (opts.closed && (s.kind === 'new' || s.kind === 'inspection' || s.id === 'warehouse-count')) return false;
            return true;
        });
        const navBtns = filteredSteps.map(s =>
            `<button class="btn btn-xs btn-default" data-business-step="${esc(s.id)}" data-task="${esc(task)}" data-case="${esc(caseId)}" ${s.blocked ? 'disabled' : ''} title="${esc(s.reason || '')}">${esc(s.label)}</button>`
        ).join('');
        const extraHtml = opts.extraHtml || '';
        const aiHtml = opts.hideAi ? '' : button(task, caseId, document, opts.aiLabel, opts);
        return `<div class="m46-toolbar m46-business-controls"><div class="m46-actions-left">${navBtns}${extraHtml}</div><div class="m46-actions-right">${aiHtml}</div></div>`;
    }

    function structureAnswer(rawHtml) {
        if (!rawHtml) return '';
        const wrap = root.jQuery('<div>').html(rawHtml);
        const sections = [];
        let current = {title: 'Phân tích & căn cứ dữ liệu', nodes: []};
        wrap.contents().each(function() {
            if (/^H[2-4]$/i.test(this.tagName || '')) {
                if (current.nodes.length) sections.push(current);
                current = {title: root.jQuery(this).text().trim() || 'Phân tích', nodes: []};
            } else {
                current.nodes.push(this.outerHTML || esc(this.textContent || ''));
            }
        });
        if (current.nodes.length) sections.push(current);
        if (sections.length <= 1) {
            return `<div class="m46-ai-section"><div class="m46-ai-section-title">Phân tích nghiệp vụ & căn cứ dữ liệu</div><div class="m46-ai-body">${rawHtml}</div></div>`;
        }
        return sections.map(sec =>
            `<div class="m46-ai-section"><div class="m46-ai-section-title">${esc(sec.title)}</div><div class="m46-ai-body">${sec.nodes.join('')}</div></div>`
        ).join('');
    }

    async function execute(action) {
        if (action.kind === 'preview') {
            await frappe.require('cost_operations.bundle.js');
            return root.LogisticsCostUI.showPreview(action.preview);
        }
        if (action.kind === 'assignment') {
            await frappe.require('exception_operations.bundle.js');
            return root.LogisticsExceptionUI.newAction(action.case_id, action.exception_id, action);
        }
        if (action.kind === 'handling') {
            await frappe.set_route('Form', 'Trade Warehouse Receipt', action.name);
            await frappe.require('warehouse_receiving.bundle.js');
            await new Promise((resolve, reject) => {
                const started = Date.now();
                const loaded = () => {
                    if (root.cur_frm?.doc.name === action.name && root.cur_frm.doc.trade_case === action.case_id && !root.cur_frm.is_new()) return resolve();
                    if (Date.now() - started > 10000) return reject(new Error('Không mở được phiếu kho. Hãy thử lại từ Overview.'));
                    setTimeout(loaded, 100);
                };
                loaded();
            });
            if (root.cur_frm?.doc.name !== action.name || root.cur_frm.doc.trade_case !== action.case_id) {
                throw new Error('Chưa mở đúng phiếu kho. Hãy thử lại.');
            }
            return root.LogisticsWarehouseUI.draftHandling(root.cur_frm, action.notes);
        }
        await frappe.require('exception_operations.bundle.js');
        if (action.kind === 'section') {
            frappe.route_options = {case_id: action.case_id};
            await frappe.set_route('trade-case-overview');
            const page = frappe.pages['trade-case-overview'];
            const wrapper = page?.wrapper || page;
            const controller = wrapper?.trade_case_overview;
            if (controller) await controller.load_case(action.case_id, false);
            root.jQuery('#' + action.section).filter(':visible')[0]?.scrollIntoView({block: 'center'});
            return;
        }
        return root.LogisticsExceptionUI.executeStep({currentCaseId: action.case_id}, action);
    }

    async function isCaseClosed(caseId, opts = {}) {
        if (typeof opts.closed === 'boolean') return opts.closed;
        try {
            if (frappe.db?.get_value && caseId) {
                const r = await frappe.db.get_value('Trade Case', caseId, 'status');
                const status = r?.message?.status;
                if (status) return ['Closed', 'Completed'].includes(status);
            }
        } catch (_) {}
        return false;
    }

    async function open(task, caseId, document, opts = {}) {
        const dialog = new frappe.ui.Dialog({
            title: labels[task] + ' — ' + caseId,
            size: 'large',
            fields: [{fieldname: 'analysis', fieldtype: 'HTML'}]
        });
        const box = dialog.fields_dict.analysis.$wrapper;
        const headerHtml = (statusText, badgeCls = '') =>
            `<div class="m46-ai-modal-head"><div><span class="m46-ai-badge">${esc(moduleBadges[task] || task)}</span> <strong style="margin-left:6px">${esc(caseId)}</strong>${document ? ' · <span class="text-muted">' + esc(document) + '</span>' : ''}</div><span class="tc-badge-soft ${badgeCls}">${esc(statusText)}</span></div>`;
        box.html(headerHtml('Đang phân tích…') + '<div class="m46-ai-section"><div class="text-muted"><i class="fa fa-spinner fa-spin"></i> Copilot đang đọc dữ liệu ERPNext và đối chiếu điều kiện nghiệp vụ…</div></div>');
        dialog.show();
        try {
            const [result, caseClosed] = await Promise.all([
                call(api + 'analyze', {
                    case_id: caseId,
                    task: task,
                    document: document || undefined
                }),
                isCaseClosed(caseId, opts)
            ]);
            if (result.case_id !== caseId || !result.business_analysis) {
                throw new Error('Phản hồi AI không khớp hồ sơ.');
            }
            const data = result.business_analysis;
            const statusText = caseClosed
                ? 'Case đã đóng — Chỉ phân tích & tra cứu'
                : (data.ai_available ? 'Đã sẵn sàng — chờ xác nhận' : 'AI chưa khả dụng');
            const applyActions = caseClosed
                ? []
                : (data.actions || []).map((a, i) => ({...a, _idx: i})).filter(a => !String(a.id || '').startsWith('nav:'));
            const navActions = (data.actions || []).map((a, i) => ({...a, _idx: i})).filter(a => {
                if (!String(a.id || '').startsWith('nav:')) return false;
                if (caseClosed && (a.kind === 'new' || a.kind === 'inspection' || a.id === 'nav:warehouse-count')) return false;
                return true;
            });

            const noticeHtml = caseClosed
                ? '<div class="alert alert-info" style="padding:8px 12px;font-size:12px;margin-bottom:12px">Hồ sơ đã đóng. AI chỉ hỗ trợ phân tích và mở nhanh chứng từ để tra cứu, không hiển thị đề xuất thao tác làm thay đổi dữ liệu.</div>'
                : data.ai_available
                    ? '<div class="alert alert-info" style="padding:8px 12px;font-size:12px;margin-bottom:12px">Đây là đề xuất từ AI dựa trên dữ liệu ERP hiện tại. Hệ thống luôn kiểm tra lại quyền và điều kiện trước khi lưu.</div>'
                    : '<div class="alert alert-warning" style="padding:8px 12px;font-size:12px;margin-bottom:12px">AI chưa khả dụng. Chỉ hiển thị các lối tắt điều hướng đã xác minh từ ERPNext.</div>';

            const applyHtml = applyActions.length
                ? `<div class="m46-ai-section"><div class="m46-ai-section-title">Đề xuất xử lý có thể áp dụng</div>${applyActions.map(a =>
                    `<div class="m46-ai-choice-row"><div class="m46-ai-choice-info"><strong>${esc(a.label)}</strong>${a.reason ? '<div style="margin-top:3px">' + esc(a.reason) + '</div>' : ''}</div><button class="btn btn-sm btn-primary" data-ai-choice="${a._idx}" ${a.blocked ? 'disabled' : ''}>Áp dụng đề xuất</button></div>`
                ).join('')}</div>`
                : '';

            const navHtml = navActions.length
                ? `<div class="m46-ai-section"><div class="m46-ai-section-title">Mở nhanh chứng từ liên quan</div><div class="m46-ai-nav-row">${navActions.map(a =>
                    `<button class="btn btn-xs btn-default" data-ai-choice="${a._idx}" ${a.blocked ? 'disabled' : ''} title="${esc(a.reason || '')}">${esc(a.label)}</button>`
                ).join('')}</div></div>`
                : '';

            box.html(headerHtml(statusText, data.ai_available ? '' : 'danger') + noticeHtml + structureAnswer(result.answer) + applyHtml + navHtml + '<div id="m46-ai-apply-feedback"></div>');

            box.off('click.m46Choice').on('click.m46Choice', '[data-ai-choice]', async function() {
                const el = root.jQuery(this);
                const action = data.actions[Number(el.attr('data-ai-choice'))];
                if (caseClosed && !String(action.id || '').startsWith('nav:')) return;
                const feedback = box.find('#m46-ai-apply-feedback');
                el.prop('disabled', true);
                feedback.html('<div class="text-muted" style="font-size:12px"><i class="fa fa-spinner fa-spin"></i> Đang xác minh điều kiện thực thi trên máy chủ…</div>');
                try {
                    const verified = await call(api + 'prepare_action', {
                        analysis_id: data.analysis_id,
                        action_id: action.id
                    });
                    feedback.html('<div class="alert alert-success" style="padding:8px 12px;font-size:12px">Đã xác minh thành công, đang mở biểu mẫu xử lý…</div>');
                    await new Promise(resolve => {
                        dialog.$wrapper.one('hidden.bs.modal', resolve);
                        dialog.hide();
                    });
                    await execute(verified);
                } catch (error) {
                    dialog.show();
                    feedback.html('<div class="alert alert-danger" style="padding:8px 12px;font-size:12px">' + esc(error.message) + '</div>');
                } finally {
                    el.prop('disabled', false);
                }
            });
        } catch (error) {
            box.html(headerHtml('Lỗi phân tích', 'danger') + '<div class="alert alert-danger">' + esc(error.message) + '</div>');
        }
        return dialog;
    }

    root.jQuery(document).on('click.m46BusinessAI', '[data-business-ai],[data-business-step]', async function() {
        const el = root.jQuery(this);
        const task = el.attr('data-business-ai') || el.attr('data-task');
        const caseId = el.attr('data-case');
        const closedAttr = el.attr('data-closed');
        el.prop('disabled', true);
        try {
            if (el.attr('data-business-ai')) {
                await open(task, caseId, el.attr('data-document'), closedAttr === '1' ? {closed: true} : {});
            } else {
                await execute(await call(api + 'prepare_navigation', {
                    case_id: caseId,
                    task,
                    step_id: el.attr('data-business-step')
                }));
            }
        } catch (error) {
            frappe.msgprint(esc(error.message));
        } finally {
            el.prop('disabled', false);
        }
    });

    root.LogisticsBusinessAI = {open, button, controls, execute, structureAnswer, ensureHeaderRight, mountHeaderButton, AI_SPARKLE_SVG};
})(window, frappe);
