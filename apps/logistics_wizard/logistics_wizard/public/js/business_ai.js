/* Dùng Copilot hiện có; mọi hành động được backend xác minh lại khi bấm. */
(function (root, frappe) {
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

    const AIModalManager = (() => {
        const sessions = new Map();

        function normalizeKey(key) {
            return String(key || '').trim();
        }

        function getState(key) {
            const entry = sessions.get(normalizeKey(key));
            return entry ? entry.status : 'idle';
        }

        function applyTriggerState(target, state, customTitle) {
            if (!target) return;
            const $el = target.jquery ? target : root.jQuery(target);
            if (!$el || !$el.length) return;
            $el.removeClass('lw-ai-running lw-ai-has-result');
            $el.each(function () {
                const $btn = root.jQuery(this);
                if (!$btn.attr('data-lw-orig-title')) {
                    $btn.attr('data-lw-orig-title', $btn.attr('title') || '');
                }
                const origTitle = $btn.attr('data-lw-orig-title') || '';
                if (state === 'loading') {
                    $btn.addClass('lw-ai-running');
                    $btn.attr('title', customTitle || (origTitle ? origTitle + ' (Đang chạy — bấm để mở lại)' : 'Đang phân tích AI — bấm để mở lại'));
                } else if (state === 'ready') {
                    $btn.addClass('lw-ai-has-result');
                    $btn.attr('title', customTitle || (origTitle ? origTitle + ' (Đã có kết quả — bấm để xem lại)' : 'Đã có kết quả AI — bấm để xem lại'));
                } else if (origTitle) {
                    $btn.attr('title', origTitle);
                }
            });
        }

        function enforceStaticBackdrop(dialog) {
            if (!dialog) return;
            dialog.static = true;
            if (dialog.$wrapper) {
                dialog.$wrapper.attr('data-backdrop', 'static').attr('data-keyboard', 'false');
                const inst = dialog.$wrapper.data('bs.modal');
                if (inst && inst._config) {
                    inst._config.backdrop = 'static';
                    inst._config.keyboard = false;
                } else if (typeof dialog.$wrapper.modal === 'function') {
                    dialog.$wrapper.modal({ backdrop: 'static', keyboard: false, show: false });
                }
            }
            if (typeof dialog.get_close_btn === 'function') {
                dialog.get_close_btn().show();
            }
        }

        function renderLoadingBox($wrap, opts) {
            const badgeHtml = opts.headerBadge ? `<span class="m46-ai-badge">${esc(opts.headerBadge)}</span>` : '';
            const titleSub = opts.subtitle ? `<strong style="margin-left:6px">${esc(opts.subtitle)}</strong>` : '';
            const docPart = opts.docLabel ? ` · <span class="text-muted">${esc(opts.docLabel)}</span>` : '';
            $wrap.html(
                `<div class="m46-ai-modal-head">` +
                `<div>${badgeHtml}${titleSub}${docPart}</div>` +
                `<span class="tc-badge-soft">Đang phân tích…</span>` +
                `</div>` +
                `<div class="m46-ai-section"><div class="text-muted"><i class="fa fa-spinner fa-spin"></i> ${esc(opts.loadingMessage || 'AI đang phân tích dữ liệu…')}</div></div>`
            );
        }

        function attachRerunButton($wrap, onRerun) {
            if (!onRerun || !$wrap || !$wrap.length) return;
            const $head = $wrap.find('.m46-ai-modal-head').first();
            const rerunHtml = `<button type="button" class="btn btn-xs btn-default lw-ai-rerun-btn" title="Gọi AI phân tích mới lại từ đầu"><i class="fa fa-refresh"></i> Phân tích lại</button>`;
            if ($head.length) {
                $head.find('.lw-ai-rerun-btn').remove();
                let $right = $head.find('.lw-ai-modal-head-right');
                if (!$right.length) {
                    const $badge = $head.find('.tc-badge-soft').first();
                    $right = root.jQuery('<div class="lw-ai-modal-head-right" style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;"></div>');
                    if ($badge.length) {
                        $badge.before($right);
                        $right.append($badge);
                    } else {
                        $head.append($right);
                    }
                }
                $right.append(rerunHtml);
            } else {
                $wrap.find('.lw-ai-rerun-bar').remove();
                $wrap.prepend(`<div class="lw-ai-rerun-bar" style="display:flex;justify-content:flex-end;margin-bottom:8px;">${rerunHtml}</div>`);
            }
            $wrap.off('click.lwRerun', '.lw-ai-rerun-btn').on('click.lwRerun', '.lw-ai-rerun-btn', function (e) {
                e.preventDefault();
                onRerun();
            });
        }

        function buildDialog(opts) {
            const fields = Array.isArray(opts.fields) && opts.fields.length
                ? opts.fields
                : [{ fieldname: 'ai_body', fieldtype: 'HTML' }];
            const dialogOpts = {
                title: opts.title,
                size: opts.size || 'large',
                static: true,
                fields
            };
            if (opts.primaryActionLabel) dialogOpts.primary_action_label = opts.primaryActionLabel;
            if (typeof opts.primaryAction === 'function') dialogOpts.primary_action = opts.primaryAction;
            return new frappe.ui.Dialog(dialogOpts);
        }

        async function runOrReopen(opts) {
            const key = normalizeKey(opts.key);
            const htmlField = opts.htmlFieldname || 'ai_body';
            const existing = sessions.get(key);
            const resolveTrigger = () => {
                if (typeof opts.triggerResolver === 'function') return opts.triggerResolver();
                if (opts.triggerSelector) return root.jQuery(opts.triggerSelector);
                return opts.triggerEl;
            };

            if (!opts.forceRefresh && existing && (existing.status === 'loading' || existing.status === 'ready')) {
                if (existing.dialog && existing.dialog.$wrapper && existing.dialog.$wrapper.closest('body').length) {
                    if (opts.onReopen) opts.onReopen(existing);
                    existing.dialog.show();
                    enforceStaticBackdrop(existing.dialog);
                    return existing.dialog;
                }
                if (existing.status === 'ready' && existing.result) {
                    const rebuilt = buildDialog(opts);
                    rebuilt.show();
                    enforceStaticBackdrop(rebuilt);
                    existing.dialog = rebuilt;
                    const $w = rebuilt.fields_dict[htmlField].$wrapper;
                    const rerunFn = () => runOrReopen({ ...opts, forceRefresh: true });
                    opts.renderFn(rebuilt, $w, existing.result, rerunFn);
                    attachRerunButton($w, rerunFn);
                    return rebuilt;
                }
            }

            const canReuse = existing && existing.dialog && existing.dialog.$wrapper && existing.dialog.$wrapper.closest('body').length;
            const dialog = canReuse ? existing.dialog : buildDialog(opts);
            if (opts.title && typeof dialog.set_title === 'function') {
                dialog.set_title(opts.title);
            }
            if (typeof opts.onBeforeFetch === 'function') {
                opts.onBeforeFetch(dialog);
            }

            const $wrap = dialog.fields_dict[htmlField].$wrapper;
            const runId = ((existing && existing.runId) || 0) + 1;
            const storedOpts = { ...opts, forceRefresh: false };
            const entry = {
                key,
                runId,
                status: 'loading',
                dialog,
                result: null,
                opts: storedOpts
            };
            sessions.set(key, entry);
            applyTriggerState(resolveTrigger(), 'loading');

            renderLoadingBox($wrap, opts);
            dialog.show();
            enforceStaticBackdrop(dialog);

            const rerunFn = () => runOrReopen({ ...storedOpts, forceRefresh: true });

            try {
                const data = await opts.fetchFn();
                const cur = sessions.get(key);
                if (!cur || cur.runId !== runId) return dialog;
                cur.status = 'ready';
                cur.result = data;
                applyTriggerState(resolveTrigger(), 'ready');

                opts.renderFn(dialog, $wrap, data, rerunFn);
                attachRerunButton($wrap, rerunFn);

                if (!dialog.$wrapper || !dialog.$wrapper.is(':visible')) {
                    notifyReady(key, opts.shortTitle || opts.title);
                }
            } catch (error) {
                const cur = sessions.get(key);
                if (!cur || cur.runId !== runId) return dialog;
                cur.status = 'error';
                applyTriggerState(resolveTrigger(), 'idle');
                const badgeHtml = opts.headerBadge ? `<span class="m46-ai-badge">${esc(opts.headerBadge)}</span>` : '';
                const titleSub = opts.subtitle ? `<strong style="margin-left:6px">${esc(opts.subtitle)}</strong>` : '';
                $wrap.html(
                    `<div class="m46-ai-modal-head"><div>${badgeHtml}${titleSub}</div><span class="tc-badge-soft danger">Lỗi phân tích</span></div>` +
                    `<div class="alert alert-danger" style="margin-bottom:10px;">${esc(error && error.message ? error.message : 'Không thể phân tích AI.')}</div>`
                );
                attachRerunButton($wrap, rerunFn);
                if (!dialog.$wrapper || !dialog.$wrapper.is(':visible')) {
                    notifyReady(key, opts.shortTitle || opts.title, { isError: true, indicator: 'red' });
                }
            }
            return dialog;
        }

        function reopen(key) {
            const entry = sessions.get(normalizeKey(key));
            if (!entry) return null;
            if (entry.dialog && entry.dialog.$wrapper && entry.dialog.$wrapper.closest('body').length) {
                if (entry.opts && typeof entry.opts.onReopen === 'function') {
                    entry.opts.onReopen(entry);
                }
                entry.dialog.show();
                enforceStaticBackdrop(entry.dialog);
                return entry.dialog;
            }
            if (entry.opts) {
                return runOrReopen({ ...entry.opts, forceRefresh: false });
            }
            return null;
        }

        function notifyReady(key, label, notifyOpts = {}) {
            const isError = Boolean(notifyOpts.isError);
            const titleText = isError ? 'AI gặp lỗi' : 'AI đã hoàn tất';
            const ctaText = isError
                ? 'Xem chi tiết hoặc thử lại →'
                : 'Xem kết quả suy luận →';
            const labelHtml = label ? ` (${esc(label)})` : '';
            const $content = root.jQuery(
                `<div class="lw-ai-toast-clickable" role="button" tabindex="0" style="cursor:pointer;">` +
                `<div><strong>${esc(titleText)}</strong>${labelHtml}</div>` +
                `<div class="lw-ai-toast-cta" style="font-size:12px;margin-top:3px;color:${isError ? '#b91c1c' : '#0284c7'};font-weight:600;text-decoration:underline;">${esc(ctaText)}</div>` +
                `</div>`
            );
            const $toast = frappe.show_alert(
                {
                    message: $content,
                    indicator: notifyOpts.indicator || (isError ? 'red' : 'blue')
                },
                notifyOpts.seconds || 12
            );
            const handleOpen = (e) => {
                if (root.jQuery(e.target).closest('.es-toast__close, .close, [aria-label="Close"]').length) {
                    return;
                }
                e.preventDefault();
                e.stopPropagation();
                reopen(key);
                if ($toast && $toast.length) {
                    const $close = $toast.find('.es-toast__close, .close').first();
                    if ($close.length) {
                        $close.trigger('click');
                    } else {
                        $toast.fadeOut(150, () => $toast.remove());
                    }
                }
            };
            $content.off('click.lwAiAlert keydown.lwAiAlert').on('click.lwAiAlert', handleOpen).on('keydown.lwAiAlert', (e) => {
                if (e.key === 'Enter' || e.key === ' ') handleOpen(e);
            });
            if ($toast && $toast.length) {
                $toast.css('cursor', 'pointer').off('click.lwAiAlert').on('click.lwAiAlert', handleOpen);
            }
            return $toast;
        }

        function keepDialogSession(key, factoryFn) {
            const k = normalizeKey(key);
            const existing = sessions.get(k);
            if (existing && existing.dialog && existing.dialog.$wrapper && existing.dialog.$wrapper.closest('body').length) {
                existing.dialog.show();
                enforceStaticBackdrop(existing.dialog);
                return existing.dialog;
            }
            const resetSession = () => {
                const cur = sessions.get(k);
                if (cur && cur.dialog) {
                    try { cur.dialog.hide(); } catch (_) { }
                }
                sessions.delete(k);
                return keepDialogSession(k, factoryFn);
            };
            const dialog = factoryFn({ resetSession, enforceStaticBackdrop });
            if (dialog) {
                sessions.set(k, { key: k, status: 'ready', dialog });
                dialog.show();
                enforceStaticBackdrop(dialog);
            }
            return dialog;
        }

        function clearSession(key) {
            sessions.delete(normalizeKey(key));
        }

        return { runOrReopen, reopen, notifyReady, keepDialogSession, clearSession, getState, enforceStaticBackdrop, applyTriggerState, attachRerunButton };
    })();

    root.LogisticsAIModalManager = AIModalManager;

    async function call(method, args) {
        const r = await frappe.call({ method, args, type: 'POST' });
        if (r.exc || !r.message || r.message.success === false) {
            throw new Error(r.message?.error || 'Không xác minh được phản hồi máy chủ.');
        }
        return r.message;
    }

    function button(task, caseId, document = '', customLabel, opts = {}) {
        const fullTitle = opts.title || (customLabel && customLabel !== 'AI' ? customLabel : labels[task]) || 'AI';
        const text = opts.compact ? 'AI' : (customLabel || labels[task]);
        const state = AIModalManager.getState(`business:${task}:${caseId}:${document || ''}`);
        const stateCls = state === 'loading' ? ' lw-ai-running' : (state === 'ready' ? ' lw-ai-has-result' : '');
        const extraCls = (opts.extraClass ? (' ' + opts.extraClass) : '') + stateCls;
        const stateTip = state === 'loading'
            ? (fullTitle + ' (Đang chạy — bấm để mở lại)')
            : (state === 'ready' ? (fullTitle + ' (Đã có kết quả — bấm để xem lại)') : fullTitle);
        return `<button type="button" class="btn btn-xs btn-default btn-lw-ai btn-m46-ai${extraCls}" data-business-ai="${esc(task)}" data-case="${esc(caseId)}" data-document="${esc(document)}" data-closed="${opts.closed ? '1' : ''}" data-lw-orig-title="${esc(fullTitle)}" title="${esc(stateTip)}" aria-label="${esc(fullTitle)}">${AI_SPARKLE_SVG}<span>${esc(text)}</span></button>`;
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
        let current = { title: 'Phân tích & căn cứ dữ liệu', nodes: [] };
        wrap.contents().each(function () {
            if (/^H[2-4]$/i.test(this.tagName || '')) {
                if (current.nodes.length) sections.push(current);
                current = { title: root.jQuery(this).text().trim() || 'Phân tích', nodes: [] };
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
            const findVisibleSection = (sectionId) => {
                if (!sectionId) return null;
                return Array.from(document.querySelectorAll('#' + sectionId)).find(el => el.offsetParent !== null) || null;
            };
            const resolveActiveOverviewController = (targetEl) => {
                if (targetEl) {
                    const $pageWrap = root.jQuery(targetEl).closest('.page-container, [data-page-container]');
                    const domNode = $pageWrap[0];
                    if (domNode && domNode.trade_case_overview) return domNode.trade_case_overview;
                }
                const page = frappe.pages && frappe.pages['trade-case-overview'];
                const wrapper = page?.wrapper || page;
                if (wrapper && wrapper.trade_case_overview) return wrapper.trade_case_overview;
                const pageArr = Object.values(frappe.pages || {});
                for (const p of pageArr) {
                    const w = p?.wrapper || p;
                    if (w && w.trade_case_overview && root.jQuery(w).is(':visible')) {
                        return w.trade_case_overview;
                    }
                }
                return null;
            };

            let target = findVisibleSection(action.section);
            let controller = resolveActiveOverviewController(target);
            const alreadyOnTargetCase = Boolean(
                target &&
                controller &&
                (!action.case_id || controller.currentCaseId === action.case_id)
            );

            if (!alreadyOnTargetCase) {
                frappe.route_options = { case_id: action.case_id };
                await frappe.set_route('trade-case-overview');
                target = findVisibleSection(action.section);
                controller = resolveActiveOverviewController(target);
                if (controller && action.case_id && controller.currentCaseId !== action.case_id) {
                    await controller.load_case(action.case_id, false);
                }
                await new Promise(resolve => setTimeout(resolve, 120));
                target = findVisibleSection(action.section);
            }

            if (target) {
                const focusBox = target.closest('.tc-card') || target;
                focusBox.scrollIntoView({ behavior: 'smooth', block: 'center' });
                const prevOutline = focusBox.style.outline;
                const prevOffset = focusBox.style.outlineOffset;
                const prevRadius = focusBox.style.borderRadius;
                focusBox.style.outline = '2px solid #0284c7';
                focusBox.style.outlineOffset = '2px';
                if (!focusBox.style.borderRadius) focusBox.style.borderRadius = '10px';
                setTimeout(() => {
                    focusBox.style.outline = prevOutline;
                    focusBox.style.outlineOffset = prevOffset;
                    focusBox.style.borderRadius = prevRadius;
                }, 1800);
            }
            return;
        }
        return root.LogisticsExceptionUI.executeStep({ currentCaseId: action.case_id }, action);
    }

    async function isCaseClosed(caseId, opts = {}) {
        if (typeof opts.closed === 'boolean') return opts.closed;
        try {
            if (frappe.db?.get_value && caseId) {
                const r = await frappe.db.get_value('Trade Case', caseId, 'status');
                const status = r?.message?.status;
                if (status) return ['Closed', 'Completed'].includes(status);
            }
        } catch (_) { }
        return false;
    }

    async function open(task, caseId, document, opts = {}) {
        const docKey = document || '';
        const sessionKey = `business:${task}:${caseId}:${docKey}`;
        const headerHtml = (statusText, badgeCls = '') =>
            `<div class="m46-ai-modal-head"><div><span class="m46-ai-badge">${esc(moduleBadges[task] || task)}</span> <strong style="margin-left:6px">${esc(caseId)}</strong>${docKey ? ' · <span class="text-muted">' + esc(docKey) + '</span>' : ''}</div><span class="tc-badge-soft ${badgeCls}">${esc(statusText)}</span></div>`;

        return AIModalManager.runOrReopen({
            key: sessionKey,
            title: (labels[task] || 'AI') + ' — ' + caseId,
            shortTitle: labels[task] || caseId,
            size: 'large',
            htmlFieldname: 'analysis',
            fields: [{ fieldname: 'analysis', fieldtype: 'HTML' }],
            headerBadge: moduleBadges[task] || task,
            subtitle: caseId,
            docLabel: docKey,
            loadingMessage: 'Copilot đang đọc dữ liệu ERPNext và đối chiếu điều kiện nghiệp vụ…',
            triggerEl: opts.triggerEl,
            triggerResolver: () => root.jQuery(`[data-business-ai="${task}"][data-case="${caseId}"]`).filter((_, node) => (root.jQuery(node).attr('data-document') || '') === docKey),
            forceRefresh: Boolean(opts.forceRefresh),
            async fetchFn() {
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
                return { result, caseClosed };
            },
            renderFn(dialog, box, payload) {
                const { result, caseClosed } = payload;
                const data = result.business_analysis;
                const statusText = caseClosed
                    ? 'Case đã đóng — Chỉ phân tích & tra cứu'
                    : (data.ai_available ? 'Đã sẵn sàng — chờ xác nhận' : 'AI chưa khả dụng');
                const applyActions = caseClosed
                    ? []
                    : (data.actions || []).map((a, i) => ({ ...a, _idx: i })).filter(a => !String(a.id || '').startsWith('nav:'));
                const navActions = (data.actions || []).map((a, i) => ({ ...a, _idx: i })).filter(a => {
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

                box.off('click.m46Choice').on('click.m46Choice', '[data-ai-choice]', async function () {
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
                        AIModalManager.enforceStaticBackdrop(dialog);
                        feedback.html('<div class="alert alert-danger" style="padding:8px 12px;font-size:12px">' + esc(error.message) + '</div>');
                    } finally {
                        el.prop('disabled', false);
                    }
                });
            }
        });
    }

    root.jQuery(document).on('click.m46BusinessAI', '[data-business-ai],[data-business-step]', async function () {
        const el = root.jQuery(this);
        const task = el.attr('data-business-ai') || el.attr('data-task');
        const caseId = el.attr('data-case');
        const closedAttr = el.attr('data-closed');
        if (el.attr('data-business-ai')) {
            try {
                await open(task, caseId, el.attr('data-document'), {
                    ...(closedAttr === '1' ? { closed: true } : {}),
                    triggerEl: el
                });
            } catch (error) {
                frappe.msgprint(esc(error.message));
            }
            return;
        }
        el.prop('disabled', true);
        try {
            await execute(await call(api + 'prepare_navigation', {
                case_id: caseId,
                task,
                step_id: el.attr('data-business-step')
            }));
        } catch (error) {
            frappe.msgprint(esc(error.message));
        } finally {
            el.prop('disabled', false);
        }
    });

    root.LogisticsBusinessAI = { open, button, controls, execute, structureAnswer, ensureHeaderRight, mountHeaderButton, AI_SPARKLE_SVG };
})(window, frappe);
