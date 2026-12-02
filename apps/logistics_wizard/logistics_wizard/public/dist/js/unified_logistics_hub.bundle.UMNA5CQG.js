(()=>{var se=Object.defineProperty,ae=Object.defineProperties;var ce=Object.getOwnPropertyDescriptors;var Y=Object.getOwnPropertySymbols;var le=Object.prototype.hasOwnProperty,oe=Object.prototype.propertyIsEnumerable;var J=(b,e,t)=>e in b?se(b,e,{enumerable:!0,configurable:!0,writable:!0,value:t}):b[e]=t,Z=(b,e)=>{for(var t in e||(e={}))le.call(e,t)&&J(b,t,e[t]);if(Y)for(var t of Y(e))oe.call(e,t)&&J(b,t,e[t]);return b},ee=(b,e)=>ae(b,ce(e));window.UNIFIED_LOGISTICS_HUB_HTML=`<div class="logistics-page-container">
    <!-- LEFT VERTICAL SIDEBAR TAB NAVIGATION (Hidden - replaced by top horizontal tab bar to remove redundancy with Frappe system sidebar) -->
    <aside class="logistics-tabs-nav" id="logistics-sidebar-nav" style="display: none !important;">
    </aside>

    <!-- RIGHT MAIN CONTENT AREA (Takes 100% full width) -->
    <div class="logistics-main-content" style="width: 100%; flex: 1;">
        <!-- TOP HORIZONTAL TAB BAR (Sleek Modern SaaS Style) -->
        <!-- HORIZONTAL TAB BAR REMOVED -->
        <!-- TAB 1: EXECUTIVE DASHBOARD (GLOBAL OPERATIONS COMMAND CENTER) -->
        <div class="logistics-tab-pane" id="tab-pane-executive">
            <!-- Header bar with filter and refresh -->
            <div class="exec-header-bar">
                <div class="exec-title-block">
                    <h2 class="exec-title">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#0284c7" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                            <rect x="3" y="3" width="7" height="9"></rect>
                            <rect x="14" y="3" width="7" height="5"></rect>
                            <rect x="14" y="12" width="7" height="9"></rect>
                            <rect x="3" y="16" width="7" height="5"></rect>
                        </svg>
                        Executive Logistics Command Center
                    </h2>
                    
                </div>
                <div class="exec-header-actions">
                    <div class="exec-filter-group">
                        <label for="exec-time-range" class="exec-filter-label"><i class="fa fa-calendar"></i> Chu k\u1EF3:</label>
                        <select id="exec-time-range" class="form-control exec-time-select">
                            <option value="30d" selected>30 ng\xE0y g\u1EA7n \u0111\xE2y</option>
                            <option value="90d">Qu\xFD hi\u1EC7n t\u1EA1i (Q4)</option>
                            <option value="ytd">N\u0103m 2026</option>
                        </select>
                    </div>
                    <button class="btn btn-default btn-sm" id="exec-btn-refresh" title="L\xE0m m\u1EDBi s\u1ED1 li\u1EC7u">
                        <i class="fa fa-refresh"></i> L\xE0m m\u1EDBi
                    </button>
                </div>
            </div>

            <!-- SECTION 1: 4 VISUAL METRIC TILES C\xD3 MINI PROGRESS BAR -->
            <div class="exec-kpi-grid">
                <!-- KPI 1: Active Cases -->
                <div class="exec-kpi-card">
                    <div class="exec-kpi-top">
                        <div class="exec-kpi-info">
                            <span class="exec-kpi-label">T\u1ED5ng \u0110\u01A1n H\xE0ng \u0110ang Ch\u1EA1y</span>
                            <div class="exec-kpi-val-row">
                                <span class="exec-kpi-value" id="exec-val-total-cases">--</span>
                                <span class="exec-badge exec-badge-success" id="exec-badge-growth">Live</span>
                            </div>
                        </div>
                        <div class="exec-kpi-icon-wrap icon-blue">
                            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path></svg>
                        </div>
                    </div>
                    <div class="exec-kpi-progress">
                        <div class="exec-progress-bar bg-blue" id="exec-bar-import" style="width: 71%;" title="Nh\u1EADp kh\u1EA9u: 20"></div>
                        <div class="exec-progress-bar bg-emerald" id="exec-bar-export" style="width: 29%;" title="Xu\u1EA5t kh\u1EA9u: 8"></div>
                    </div>
                    <div class="exec-kpi-footer">
                        <span><i class="fa fa-arrow-circle-down text-blue"></i> Nh\u1EADp kh\u1EA9u: <strong id="exec-sub-import">20</strong> (71%)</span>
                        <span><i class="fa fa-arrow-circle-up text-emerald"></i> Xu\u1EA5t kh\u1EA9u: <strong id="exec-sub-export">8</strong> (29%)</span>
                    </div>
                </div>

                <!-- KPI 2: In-Transit Shipments -->
                <div class="exec-kpi-card">
                    <div class="exec-kpi-top">
                        <div class="exec-kpi-info">
                            <span class="exec-kpi-label">L\xF4 H\xE0ng \u0110ang Di Chuy\u1EC3n</span>
                            <div class="exec-kpi-val-row">
                                <span class="exec-kpi-value" id="exec-val-in-transit">18</span>
                                <span class="exec-badge exec-badge-info">64% Lu\u1ED3ng h\xE0ng</span>
                            </div>
                        </div>
                        <div class="exec-kpi-icon-wrap icon-cyan">
                            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"></polygon></svg>
                        </div>
                    </div>
                    <div class="exec-kpi-progress">
                        <div class="exec-progress-bar bg-cyan" id="exec-bar-transit" style="width: 78%;"></div>
                    </div>
                    <div class="exec-kpi-footer">
                        <span><i class="fa fa-ship text-cyan"></i> 14 \u0110\u01B0\u1EDDng bi\u1EC3n</span>
                        <span><i class="fa fa-plane text-blue"></i> 4 H\xE0ng kh\xF4ng</span>
                    </div>
                </div>

                <!-- KPI 3: Actionable Alerts -->
                <div class="exec-kpi-card">
                    <div class="exec-kpi-top">
                        <div class="exec-kpi-info">
                            <span class="exec-kpi-label">C\u1EA3nh B\xE1o & R\u1EE7i Ro Ch\u1EADm Tr\u1EC5</span>
                            <div class="exec-kpi-val-row">
                                <span class="exec-kpi-value text-amber" id="exec-val-alerts">3</span>
                                <span class="exec-badge exec-badge-amber">C\u1EA7n ch\xFA \xFD</span>
                            </div>
                        </div>
                        <div class="exec-kpi-icon-wrap icon-amber">
                            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>
                        </div>
                    </div>
                    <div class="exec-kpi-progress">
                        <div class="exec-progress-bar bg-amber" style="width: 10%;"></div>
                    </div>
                    <div class="exec-kpi-footer">
                        <span><i class="fa fa-exclamation-triangle text-amber"></i> 1 Tr\u1EC5 l\u1ECBch ETA</span>
                        <span><i class="fa fa-clock-o text-amber"></i> 2 H\u1EA1n h\u1EA3i quan</span>
                    </div>
                </div>

                <!-- KPI 4: Total Spend & Budget -->
                <div class="exec-kpi-card">
                    <div class="exec-kpi-top">
                        <div class="exec-kpi-info">
                            <span class="exec-kpi-label">T\u1ED5ng Chi Ph\xED & Ng\xE2n S\xE1ch</span>
                            <div class="exec-kpi-val-row">
                                <span class="exec-kpi-value text-emerald" id="exec-val-spend">$1,245,500</span>
                                <span class="exec-badge exec-badge-success">-2.7% Ti\u1EBFt ki\u1EC7m</span>
                            </div>
                        </div>
                        <div class="exec-kpi-icon-wrap icon-emerald">
                            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="1" x2="12" y2="23"></line><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path></svg>
                        </div>
                    </div>
                    <div class="exec-kpi-progress">
                        <div class="exec-progress-bar bg-emerald" style="width: 97.3%;"></div>
                    </div>
                    <div class="exec-kpi-footer">
                        <span>D\u1EF1 to\xE1n: <strong>$1,280,000</strong></span>
                        <span>Ch\xEAnh l\u1EC7ch: <strong class="text-emerald">-$34,500</strong></span>
                    </div>
                </div>
            </div>

            <!-- SECTION 2: END-TO-END OPERATIONAL PIPELINE FUNNEL -->
            <div class="exec-pipeline-section">
                <div class="exec-section-header">
                    <div class="exec-section-title-wrap">
                        <h3 class="exec-section-title">
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0284c7" stroke-width="2"><polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"></polygon></svg>
                            D\xF2ng Ch\u1EA3y H\xE0ng H\xF3a To\xE0n H\u1EC7 Th\u1ED1ng (End-to-End Pipeline Funnel)
                        </h3>
                        
                    </div>
                </div>
                <div class="exec-pipeline-flow" id="exec-pipeline-container">
                    <!-- Populated dynamically via JS -->
                </div>
            </div>

            <!-- SECTION 3: 2-COLUMN GRID (RADAR S\u1EE8C KH\u1ECEE + C\u01A0 C\u1EA4U CHI PH\xCD) -->
            <div class="exec-grid-two-col">
                <!-- LEFT: OPERATIONAL HEALTH & MODALITY -->
                <div class="exec-card">
                    <div class="exec-card-header">
                        <h4 class="exec-card-title">
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0284c7" stroke-width="2"><path d="M22 12h-4l-3 9L9 3l-3 9H2"></path></svg>
                            S\u1EE9c Kh\u1ECFe V\u1EADn H\xE0nh & Ph\u01B0\u01A1ng Th\u1EE9c V\u1EADn Chuy\u1EC3n
                        </h4>
                    </div>
                    <div class="exec-card-body">
                        <div class="exec-health-wrap">
                            <!-- SVG Donut Chart -->
                            <div class="exec-donut-box">
                                <svg class="exec-donut-svg" viewBox="0 0 36 36">
                                    <path class="donut-ring" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" fill="none" stroke="#f1f5f9" stroke-width="3.8"/>
                                    <path class="donut-segment segment-ontime" id="donut-segment-ontime" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" fill="none" stroke="#10b981" stroke-width="3.8" stroke-dasharray="81, 100" stroke-dashoffset="0"/>
                                    <path class="donut-segment segment-atrisk" id="donut-segment-atrisk" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" fill="none" stroke="#f59e0b" stroke-width="3.8" stroke-dasharray="13, 100" stroke-dashoffset="-81"/>
                                    <path class="donut-segment segment-critical" id="donut-segment-critical" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" fill="none" stroke="#ef4444" stroke-width="3.8" stroke-dasharray="6, 100" stroke-dashoffset="-94"/>
                                </svg>
                                <div class="exec-donut-center">
                                    <span class="donut-score" id="exec-health-score">94.2%</span>
                                    <span class="donut-label">\u1ED4n \u0110\u1ECBnh</span>
                                </div>
                            </div>
                            <div class="exec-health-legend" id="exec-health-legend">
                                <div class="legend-item">
                                    <span class="legend-dot bg-emerald"></span>
                                    <span class="legend-text">\u0110\xFAng Ti\u1EBFn \u0110\u1ED9 (On-Time)</span>
                                    <strong class="legend-val" id="legend-ontime-val">26 \u0111\u01A1n (81%)</strong>
                                </div>
                                <div class="legend-item">
                                    <span class="legend-dot bg-amber"></span>
                                    <span class="legend-text">C\u1EA7n Theo D\xF5i (At Risk)</span>
                                    <strong class="legend-val" id="legend-atrisk-val">4 \u0111\u01A1n (13%)</strong>
                                </div>
                                <div class="legend-item">
                                    <span class="legend-dot bg-coral"></span>
                                    <span class="legend-text">S\u1EF1 C\u1ED1 / Ch\u1EADm Tr\u1EC5</span>
                                    <strong class="legend-val" id="legend-critical-val">2 \u0111\u01A1n (6%)</strong>
                                </div>
                            </div>
                        </div>

                        <div class="exec-divider"></div>

                        <!-- Modality Split Progress Bars -->
                        <div class="exec-modality-block">
                            <span class="exec-subhead">T\u1EF7 Tr\u1ECDng Ph\u01B0\u01A1ng Th\u1EE9c V\u1EADn Chuy\u1EC3n:</span>
                            <div class="modality-row">
                                <span class="modality-title"><i class="fa fa-ship text-cyan"></i> \u0110\u01B0\u1EDDng bi\u1EC3n (FCL/LCL)</span>
                                <div class="modality-bar-wrap">
                                    <div class="modality-bar bg-cyan" style="width: 70%;"></div>
                                </div>
                                <span class="modality-pct">70% (22 l\xF4)</span>
                            </div>
                            <div class="modality-row">
                                <span class="modality-title"><i class="fa fa-plane text-blue"></i> H\xE0ng kh\xF4ng (Air Cargo)</span>
                                <div class="modality-bar-wrap">
                                    <div class="modality-bar bg-blue" style="width: 20%;"></div>
                                </div>
                                <span class="modality-pct">20% (6 l\xF4)</span>
                            </div>
                            <div class="modality-row">
                                <span class="modality-title"><i class="fa fa-truck text-emerald"></i> V\u1EADn t\u1EA3i b\u1ED9 (Trucking)</span>
                                <div class="modality-bar-wrap">
                                    <div class="modality-bar bg-emerald" style="width: 10%;"></div>
                                </div>
                                <span class="modality-pct">10% (3 l\xF4)</span>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- RIGHT: FINANCIAL COST BREAKDOWN & BUDGET CONTROL -->
                <div class="exec-card">
                    <div class="exec-card-header">
                        <h4 class="exec-card-title">
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0284c7" stroke-width="2"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg>
                            C\u01A1 C\u1EA5u Chi Ph\xED Logistics Theo Nh\xF3m Nghi\u1EC7p V\u1EE5
                        </h4>
                        <span class="exec-badge exec-badge-success">Ti\u1EBFt ki\u1EC7m +$34,500</span>
                    </div>
                    <div class="exec-card-body">
                        <div class="exec-cost-bars-list" id="exec-cost-breakdown-list">
                            <!-- Populated dynamically via JS -->
                        </div>
                    </div>
                </div>
            </div>

            <!-- SECTION 4: 2-COLUMN GRID (H\xC0NH LANG V\u1EACN T\u1EA2I + TH\u1EBA C\u1EA2NH B\xC1O H\xC0NH \u0110\u1ED8NG NHANH) -->
            <div class="exec-grid-two-col">
                <!-- LEFT: KEY TRADE CORRIDORS -->
                <div class="exec-card">
                    <div class="exec-card-header">
                        <h4 class="exec-card-title">
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0284c7" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="2" y1="12" x2="22" y2="12"></line><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path></svg>
                            H\xE0nh Lang V\u1EADn T\u1EA3i Tr\u1ECDng \u0110i\u1EC3m & T\u1EA7n Su\u1EA5t
                        </h4>
                    </div>
                    <div class="exec-card-body" id="exec-corridors-container">
                        <!-- Populated dynamically via JS -->
                    </div>
                </div>

                <!-- RIGHT: ACTIONABLE RADAR ALERTS -->
                <div class="exec-card">
                    <div class="exec-card-header">
                        <h4 class="exec-card-title">
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#ef4444" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>
                            S\u1EF1 C\u1ED1 C\u1EA7n Can Thi\u1EC7p Ngay (Action Radar)
                        </h4>
                        <span class="exec-subhead-badge text-amber">3 V\u1EA5n \u0111\u1EC1</span>
                    </div>
                    <div class="exec-card-body" id="exec-alerts-container">
                        <!-- Populated dynamically via JS with action button linking to Tab 2 -->
                    </div>
                </div>
            </div>
        </div>

        <!-- TAB 2: TRADE CASE DOSSIER -->
        <div class="logistics-tab-pane active" id="tab-pane-trade-case">
        <!-- N\xDAT CH\u1ECCN H\u1ED2 S\u01A0 N\u1EB0M NGAY TRONG TAB N\xC0Y -->
        <div class="tc-tab-control-bar">
            <div class="tc-select-case-group">
                <label for="tc-case-selector" class="tc-select-label">
                    <i class="fa fa-folder-open" style="color: #0284c7;"></i> Ch\u1ECDn h\u1ED3 s\u01A1 Trade Case:
                </label>
                <div class="tc-select-wrapper">
                    <select id="tc-case-selector" class="form-control tc-case-select-dropdown">
                        <!-- Populated dynamically via API -->
                    </select>
                </div>
            </div>
            <div class="tc-tab-control-actions">
                <button class="btn btn-default btn-sm" id="tc-btn-refresh-case" title="L\xE0m m\u1EDBi t\u1ED5ng quan">
                    <i class="fa fa-refresh"></i> L\xE0m m\u1EDBi
                </button>
                <button class="btn btn-default btn-sm" id="tc-btn-edit-case" title="Ch\u1EC9nh s\u1EEDa h\u1ED3 s\u01A1 DocType">
                    <i class="fa fa-pencil"></i> Ch\u1EC9nh s\u1EEDa Case
                </button>
            </div>
        </div>

        <!-- KH\u1ED0I 1: HEADER IDENTIFICATION -->
        <div class="tc-card" id="tc-header-card">
            <div class="tc-header-top">
                <div class="tc-id-badges">
                    <span class="tc-badge-id" id="tc-id-text"><span id="tc-header-id">--</span></span>
                    <span class="tc-badge-status" id="tc-status-badge"><span id="tc-header-status">LOADING</span></span>
                    <span class="tc-badge-health warning" id="tc-health-badge"><span id="tc-header-health">Health: --</span></span>
                    <span class="tc-badge-priority" id="tc-priority-badge"><span id="tc-header-priority">Normal Priority</span></span>
                </div>
                <div class="tc-header-actions">
                    <button class="btn btn-xs btn-default" id="tc-btn-refresh" title="L\xE0m m\u1EDBi"><i class="fa fa-refresh"></i> L\xE0m m\u1EDBi</button>
                </div>
            </div>
            <div class="tc-master-grid" id="tc-master-details">
                <div class="tc-detail-col">
                    <div class="tc-detail-label">Lo\u1EA1i h\xECnh / \u0110\u1ED1i t\xE1c:</div>
                    <div class="tc-detail-val" id="tc-party-text"><span id="tc-meta-party">Import Case \u2014 ABC Electronics Co., Ltd</span></div>
                </div>
                <div class="tc-detail-col">
                    <div class="tc-detail-label">\u0110\u01A1n mua h\xE0ng (PO/SO):</div>
                    <div class="tc-detail-val" id="tc-docref-text"><span id="tc-meta-po">--</span></div>
                </div>
                <div class="tc-detail-col">
                    <div class="tc-detail-label">Ph\u01B0\u01A1ng th\u1EE9c & Incoterm:</div>
                    <div class="tc-detail-val" id="tc-mode-incoterm"><span id="tc-meta-mode-incoterm">Ocean \u2022 FOB</span></div>
                </div>
                <div class="tc-detail-col">
                    <div class="tc-detail-label">Tuy\u1EBFn \u0111\u01B0\u1EDDng (Origin \u2794 Dest):</div>
                    <div class="tc-detail-val" id="tc-route-text"><span id="tc-meta-route">Shanghai Port, China \u2794 Da Nang Port, Vietnam</span></div>
                </div>
                <div class="tc-detail-col">
                    <div class="tc-detail-label">Ng\u01B0\u1EDDi ph\u1EE5 tr\xE1ch ch\xEDnh:</div>
                    <div class="tc-detail-val" id="tc-owner-text"><span id="tc-meta-owner">Nguyen Van A (Logistics)</span></div>
                </div>
                <div class="tc-detail-col">
                    <div class="tc-detail-label">Th\u1EDDi h\u1EA1n d\u1EF1 ki\u1EBFn \u0111\xF3ng:</div>
                    <div class="tc-detail-val" id="tc-expected-close"><span id="tc-meta-expected-close">2026-10-15</span></div>
                </div>
            </div>
        </div>

        <!-- KH\u1ED0I 2: LIFECYCLE STEPPER -->
        <div class="tc-card" id="tc-lifecycle-card">
            <div class="tc-card-header">
                <div class="tc-card-title">
                    <i class="fa fa-map-signs" style="color: #0284c7;"></i> Ti\u1EBFn Tr\xECnh Nghi\u1EC7p V\u1EE5 To\xE0n V\xF2ng \u0110\u1EDDi (Trade Case Lifecycle)
                </div>
                <div class="tc-current-stage-callout" id="tc-current-stage-callout">
                    <span id="tc-lifecycle-current-label">Giai \u0111o\u1EA1n hi\u1EC7n t\u1EA1i: <strong>In Transit</strong></span>
                </div>
            </div>
            <div class="tc-lifecycle-stepper" id="tc-lifecycle-stepper">
                <!-- Rendered dynamically via JS -->
            </div>
            <div class="tc-milestone-subgrid">
                <div class="tc-milestone-box prev">
                    <div class="tc-ms-tag">M\u1ED0C V\u1EEAA QUA (PREVIOUS)</div>
                    <div class="tc-ms-title" id="tc-prev-ms-title"><span id="tc-ms-prev-title">Vessel Departed Shanghai Port</span></div>
                    <div class="tc-ms-date" id="tc-prev-ms-date"><span id="tc-ms-prev-date">01/10/2026</span></div>
                </div>
                <div class="tc-milestone-box next">
                    <div class="tc-ms-tag">M\u1ED0C K\u1EBE TI\u1EBEP (NEXT)</div>
                    <div class="tc-ms-title" id="tc-next-ms-title"><span id="tc-ms-next-title">Arrival Da Nang Port</span></div>
                    <div class="tc-ms-date" id="tc-next-ms-date"><span id="tc-ms-next-date">08/10/2026 (Tr\u1EC5 +2 ng\xE0y)</span></div>
                </div>
            </div>
        </div>

        <!-- KH\u1ED0I 3: OVERALL HEALTH & READINESS GRID -->
        <div class="tc-health-grid" id="tc-health-grid">
            <!-- 6 th\u1EBB tr\u1EA1ng th\xE1i Rendered dynamically via JS -->
        </div>

        <!-- KH\u1ED0I 4 & 5: SHIPMENT SUMMARY & DOCUMENT READINESS -->
        <div class="tc-two-col-grid">
            <!-- KH\u1ED0I 4: SHIPMENT SUMMARY -->
            <div class="tc-card" id="tc-shipment-card">
                <div class="tc-card-header">
                    <div class="tc-card-title">
                        <i class="fa fa-ship" style="color: #0284c7;"></i> V\u1EADn \u0110\u01A1n & H\xE0nh Tr\xECnh (Shipment Summary)
                    </div>
                    <button class="btn btn-xs btn-primary font-weight-bold tc-btn-goto-shipment tc-drill-down-shipment" id="tc-btn-goto-shipment" name="tc-btn-goto-shipment">
                        Xem Shipment Tracking <i class="fa fa-arrow-right"></i>
                    </button>
                </div>
                <div class="tc-shipment-summary-content" id="tc-shipment-body">
                    <div id="tc-shipment-summary-body"></div>
                    <!-- Rendered dynamically via JS -->
                </div>
            </div>

            <!-- KH\u1ED0I 5: DOCUMENT READINESS -->
            <div class="tc-card" id="tc-documents-card">
                <div class="tc-card-header">
                    <div class="tc-card-title">
                        <i class="fa fa-file-text-o" style="color: #0284c7;"></i> H\u1ED3 S\u01A1 & Ch\u1EE9ng T\u1EEB (Document Readiness)
                    </div>
                    <span class="tc-badge-soft" id="tc-docs-pct-badge"><span id="tc-doc-readiness-badge">8 / 10 S\u1EB5n s\xE0ng (80%)</span></span>
                </div>
                <div class="tc-docs-content" id="tc-docs-body"><div id="tc-doc-readiness-body"></div>
                    <!-- Rendered dynamically via JS -->
                </div>
            </div>
        </div>

        <!-- KH\u1ED0I 6 & 7: CUSTOMS & LANDED COST -->
        <div class="tc-two-col-grid">
            <!-- KH\u1ED0I 6: CUSTOMS & COMPLIANCE -->
            <div class="tc-card" id="tc-customs-card">
                <div class="tc-card-header">
                    <div class="tc-card-title">
                        <i class="fa fa-gavel" style="color: #0284c7;"></i> H\u1EA3i Quan & Tu\xE2n Th\u1EE7 (Customs & Compliance)
                    </div>
                    <span class="tc-badge-soft" id="tc-customs-status-badge"><span id="tc-customs-badge">PREPARING (70%)</span></span>
                </div>
                <div class="tc-customs-content" id="tc-customs-body">
                    <!-- Rendered dynamically via JS -->
                </div>
            </div>

            <!-- KH\u1ED0I 7: COST SUMMARY (LANDED COST) -->
            <div class="tc-card" id="tc-cost-card">
                <div class="tc-card-header">
                    <div class="tc-card-title">
                        <i class="fa fa-calculator" style="color: #0284c7;"></i> Chi Ph\xED & Gi\xE1 Th\xE0nh Nh\u1EADp Kh\u1EA9u (Landed Cost Summary)
                    </div>
                    <span class="tc-badge-soft" id="tc-cost-status-badge">IN PROGRESS (+7.9%)</span>
                </div>
                <div class="tc-cost-content" id="tc-cost-body">
                    <!-- Rendered dynamically via JS -->
                </div>
            </div>
        </div>

        <!-- KH\u1ED0I 8 & 9: WAREHOUSE & OPEN EXCEPTIONS -->
        <div class="tc-two-col-grid">
            <!-- KH\u1ED0I 8: WAREHOUSE READINESS -->
            <div class="tc-card" id="tc-warehouse-card">
                <div class="tc-card-header">
                    <div class="tc-card-title">
                        <i class="fa fa-building-o" style="color: #0284c7;"></i> Kho H\xE0ng & Giao Nh\u1EADn (Warehouse Readiness)
                    </div>
                    <span class="tc-badge-soft" id="tc-warehouse-status-badge"><span id="tc-wh-badge">NOT READY</span></span>
                </div>
                <div class="tc-warehouse-content" id="tc-warehouse-body"><div id="tc-wh-body"></div>
                    <!-- Rendered dynamically via JS -->
                </div>
            </div>

            <!-- KH\u1ED0I 9: OPEN EXCEPTIONS -->
            <div class="tc-card" id="tc-exceptions-card">
                <div class="tc-card-header">
                    <div class="tc-card-title">
                        <i class="fa fa-exclamation-triangle" style="color: #d97706;"></i> S\u1EF1 C\u1ED1 & Ngo\u1EA1i L\u1EC7 \u0110ang M\u1EDF (Top Open Exceptions)
                    </div>
                    <span class="tc-badge-soft danger" id="tc-open-exceptions-badge"><span id="tc-exceptions-badge">3 Open (1 Qu\xE1 h\u1EA1n)</span></span>
                </div>
                <div class="tc-exceptions-content" id="tc-exceptions-body"><div id="tc-exceptions-body-inner"></div>
                    <!-- Rendered dynamically via JS -->
                </div>
            </div>
        </div>

        <!-- KH\u1ED0I 10 & 11: UPCOMING ACTIONS & ERP DOCUMENTS -->
        <div class="tc-two-col-grid">
            <!-- KH\u1ED0I 10: UPCOMING ACTIONS & DEADLINES -->
            <div class="tc-card" id="tc-actions-card">
                <div class="tc-card-header">
                    <div class="tc-card-title">
                        <i class="fa fa-calendar-check-o" style="color: #0284c7;"></i> H\xE0nh \u0110\u1ED9ng Ti\u1EBFp Theo & H\u1EA1n \u0110\u1ECBnh (Upcoming Actions)
                    </div>
                    <span class="tc-subtitle-tag">B\xE2y gi\u1EDD c\u1EA7n l\xE0m g\xEC ti\u1EBFp theo?</span>
                </div>
                <div class="tc-actions-content" id="tc-actions-body">
                    <!-- Rendered dynamically via JS -->
                </div>
            </div>

            <!-- KH\u1ED0I 11: RELATED ERP DOCUMENTS -->
            <div class="tc-card" id="tc-erp-docs-card">
                <div class="tc-card-header">
                    <div class="tc-card-title">
                        <i class="fa fa-link" style="color: #0284c7;"></i> Ch\u1EE9ng T\u1EEB ERPNext Li\xEAn K\u1EBFt (Related ERP Documents)
                    </div>
                </div>
                <div class="tc-erp-docs-content" id="tc-related-erp-body">
                    <!-- Rendered dynamically via JS -->
                </div>
            </div>
        </div>

        <!-- KH\u1ED0I 12 & 13: RESPONSIBILITY MATRIX & ACTIVITY TIMELINE -->
        <div class="tc-two-col-grid">
            <!-- KH\u1ED0I 12: RESPONSIBILITY MATRIX -->
            <div class="tc-card" id="tc-responsibility-card">
                <div class="tc-card-header">
                    <div class="tc-card-title">
                        <i class="fa fa-users" style="color: #0284c7;"></i> Ph\xE2n C\xF4ng Tr\xE1ch Nhi\u1EC7m (Responsibility Matrix)
                    </div>
                </div>
                <div class="tc-responsibility-content" id="tc-responsibility-body">
                    <!-- Rendered dynamically via JS -->
                </div>
            </div>

            <!-- KH\u1ED0I 13: ACTIVITY TIMELINE -->
            <div class="tc-card" id="tc-timeline-card">
                <div class="tc-card-header">
                    <div class="tc-card-title">
                        <i class="fa fa-history" style="color: #0284c7;"></i> Nh\u1EADt K\xFD Ho\u1EA1t \u0110\u1ED9ng & L\u1ECBch S\u1EED (Activity Audit Timeline)
                    </div>
                </div>
                <div class="tc-timeline-content" id="tc-activity-body">
                    <!-- Rendered dynamically via JS -->
                </div>
            </div>
        </div>

        <!-- KH\u1ED0I 14: QUICK ACTIONS & STAGE GATE -->
        <div class="tc-card" id="tc-stage-gate-card">
            <div class="tc-card-header">
                <div class="tc-card-title">
                    <i class="fa fa-bolt" style="color: #0284c7;"></i> Thao T\xE1c Nhanh & Ch\u1ED1t Ch\u1EB7n H\u1ED3 S\u01A1 (Quick Actions & Stage Gate)
                </div>
            </div>
            <div class="tc-stage-gate-content" id="tc-stage-gate-body">
                <!-- Rendered dynamically via JS -->
            </div>
        </div>
    </div>

    <!-- TAB 2: SHIPMENT TRACKING HUB (100% NGUY\xCAN B\u1EA2N C\u1EE6A 7d1ef41) -->
    <div class="logistics-tab-pane" id="tab-pane-shipment-tracking">
        <div class="shipment-tracking-hub-container">
            <!-- Top Action Header -->
            <div class="hub-header-bar">
                <div class="hub-title-block">
                    <h2 class="hub-title">
                        <span class="hub-title-icon">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#0071E3" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                                <polygon points="3 11 22 2 13 21 11 13 3 11"/>
                            </svg>
                        </span>
                        <span class="hub-title-text">Trung T\xE2m Qu\u1EA3n Tr\u1ECB V\u1EADn Chuy\u1EC3n To\xE0n C\u1EA7u</span>
                    </h2>
                    
                </div>
                <div class="hub-header-actions">
                    <button class="btn btn-default btn-sm hub-btn-refresh" id="hub-btn-refresh" title="L\xE0m m\u1EDBi d\u1EEF li\u1EC7u">
                        <i class="fa fa-refresh"></i> L\xE0m m\u1EDBi
                    </button>
                    <button class="btn btn-primary btn-sm hub-btn-sync" id="hub-btn-sync-now" title="\u0110\u1ED3ng b\u1ED9 d\u1EEF li\u1EC7u t\u1EE9c th\xEC t\u1EEB h\xE3ng v\u1EADn t\u1EA3i">
                        <i class="fa fa-cloud-download"></i> \u0110\u1ED3ng b\u1ED9 t\u1EE9c th\xEC (Sync Now)
                    </button>
                </div>
            </div>

            <!-- KH\u1ED0I 1: 4 Th\u1EBB KPI Metrics (Icon Vector SVG Monoline) -->
            <div class="hub-kpi-grid">
                <div class="hub-kpi-card kpi-total" data-filter="all">
                    <div class="kpi-icon-wrap">
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#0071E3" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                            <line x1="16.5" y1="9.4" x2="7.5" y2="4.21"/>
                            <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/>
                            <polyline points="3.27 6.96 12 12.01 20.73 6.96"/>
                            <line x1="12" y1="22.08" x2="12" y2="12"/>
                        </svg>
                    </div>
                    <div class="kpi-data">
                        <div class="kpi-label">T\u1ED5ng s\u1ED1 l\xF4 h\xE0ng</div>
                        <div class="kpi-value" id="kpi-val-total">0</div>
                        <div class="kpi-desc">T\u1EA5t c\u1EA3 v\u1EADn \u0111\u01A1n trong h\u1EC7 th\u1ED1ng</div>
                    </div>
                </div>
                <div class="hub-kpi-card kpi-transit active" data-filter="In Transit">
                    <div class="kpi-icon-wrap">
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#0071E3" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                            <polygon points="12 2 19 21 12 17 5 21 12 2"/>
                        </svg>
                    </div>
                    <div class="kpi-data">
                        <div class="kpi-label">\u0110ang v\u1EADn chuy\u1EC3n</div>
                        <div class="kpi-value" id="kpi-val-transit">0</div>
                        <div class="kpi-desc">T\xE0u bi\u1EC3n & m\xE1y bay \u0111ang h\xE0nh tr\xECnh</div>
                    </div>
                </div>
                <div class="hub-kpi-card kpi-delayed" data-filter="Delayed">
                    <div class="kpi-icon-wrap">
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#DC2626" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
                            <line x1="12" y1="9" x2="12" y2="13"/>
                            <line x1="12" y1="17" x2="12.01" y2="17"/>
                        </svg>
                    </div>
                    <div class="kpi-data">
                        <div class="kpi-label">Ch\u1EADm ti\u1EBFn \u0111\u1ED9</div>
                        <div class="kpi-value" id="kpi-val-delayed">0</div>
                        <div class="kpi-desc">H\xE0nh tr\xECnh b\u1ECB l\u1EC7ch ETA > 1 ng\xE0y</div>
                    </div>
                </div>
                <div class="hub-kpi-card kpi-stale" data-filter="Stale">
                    <div class="kpi-icon-wrap">
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#D97706" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                            <circle cx="12" cy="12" r="10"/>
                            <polyline points="12 6 12 12 16 14"/>
                        </svg>
                    </div>
                    <div class="kpi-data">
                        <div class="kpi-label">C\u1EA3nh b\xE1o ngo\u1EA1i l\u1EC7</div>
                        <div class="kpi-value" id="kpi-val-stale">0</div>
                        <div class="kpi-desc">Ch\u01B0a c\xF3 t\xEDn hi\u1EC7u m\u1EDBi t\u1EEB carrier</div>
                    </div>
                </div>
            </div>

            <!-- KH\u1ED0I 2: B\u1EA3n \u0111\u1ED3 Gi\xE1m s\xE1t To\xE0n c\u1EA7u T\u01B0\u01A1ng t\xE1c -->
            <div class="hub-map-card">
                <div class="hub-card-header">
                    <div class="card-header-title">
                        <span class="header-icon">
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0071E3" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                                <circle cx="12" cy="12" r="10"/>
                                <line x1="2" y1="12" x2="22" y2="12"/>
                                <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
                            </svg>
                        </span>
                        <span class="header-text" id="hub-map-title">B\u1EA3n \u0111\u1ED3 Gi\xE1m s\xE1t To\xE0n c\u1EA7u (Fleet Overview)</span>
                    </div>
                    <div class="card-header-controls">
                        <span class="badge badge-info" id="hub-selected-shipment-badge" style="display:none;"></span>
                        <button class="btn btn-xs btn-default" id="hub-map-reset-btn" title="Tr\u1EDF v\u1EC1 g\xF3c nh\xECn to\xE0n c\u1EA7u">
                            <i class="fa fa-globe"></i> To\xE0n c\u1EA3nh
                        </button>
                    </div>
                </div>
                <div class="hub-map-wrapper">
                    <div id="lw-hub-map" class="lw-hub-map-canvas"></div>
                    <div id="hub-map-loading" class="hub-map-loading-overlay" style="display:none;">
                        <div class="spinner-border text-primary" role="status"></div>
                        <span>\u0110ang t\u1EA3i l\u1ED9 tr\xECnh & \u0111\u1ECBnh v\u1ECB ph\u01B0\u01A1ng ti\u1EC7n...</span>
                    </div>
                </div>
            </div>

            <!-- KH\u1ED0I 4: Visual Milestones Timeline Stepper (9 M\u1ED1c DCSA) -->
            <div class="hub-timeline-card" id="hub-stepper-card">
                <div class="hub-card-header">
                    <div class="card-header-title">
                        <span class="header-icon">
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0071E3" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                                <circle cx="12" cy="12" r="4"/>
                                <line x1="1.05" y1="12" x2="8" y2="12"/>
                                <line x1="16" y1="12" x2="22.95" y2="12"/>
                            </svg>
                        </span>
                        <span class="header-text">Ti\u1EBFn Tr\xECnh 9 M\u1ED1c S\u1EF1 Ki\u1EC7n Qu\u1ED1c T\u1EBF DCSA (Milestones Stepper)</span>
                    </div>
                    <div class="card-header-actions">
                        <span class="hub-stepper-shipment-name" id="stepper-shipment-name">Ch\u01B0a ch\u1ECDn l\xF4 h\xE0ng</span>
                    </div>
                </div>
                <div class="hub-stepper-container">
                    <div class="hub-stepper-track" id="hub-stepper-track">
                        <!-- S\u1EBD \u0111\u01B0\u1EE3c render \u0111\u1ED9ng qua JS (9 m\u1ED1c: BOOKED, GATE_IN, LOADED, DEPARTED, TRANSSHIPMENT, ARRIVED, DISCHARGED, GATE_OUT, DELIVERED) -->
                    </div>
                </div>
            </div>

            <!-- T\u1EA6NG D\u01AF\u1EDAI: Chia 2 C\u1ED9t (B\u1EA3ng l\xF4 h\xE0ng chi ti\u1EBFt 65% + Trung t\xE2m C\u1EA3nh b\xE1o 35%) -->
            <div class="hub-split-section">
                <!-- KH\u1ED0I 3: B\u1EA3ng Qu\u1EA3n tr\u1ECB L\xF4 h\xE0ng Chi ti\u1EBFt (65%) -->
                <div class="hub-table-panel">
                    <div class="hub-card-header">
                        <div class="card-header-title">
                            <span class="header-icon">
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0071E3" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                                    <line x1="8" y1="6" x2="21" y2="6"/>
                                    <line x1="8" y1="12" x2="21" y2="12"/>
                                    <line x1="8" y1="18" x2="21" y2="18"/>
                                    <line x1="3" y1="6" x2="3.01" y2="6"/>
                                    <line x1="3" y1="12" x2="3.01" y2="12"/>
                                    <line x1="3" y1="18" x2="3.01" y2="18"/>
                                </svg>
                            </span>
                            <span class="header-text">Danh S\xE1ch L\xF4 H\xE0ng Qu\u1ED1c T\u1EBF</span>
                        </div>
                        <div class="hub-search-box">
                            <i class="fa fa-search hub-search-icon"></i>
                            <input type="text" id="hub-search-input" class="form-control input-sm" placeholder="T\xECm m\xE3 v\u1EADn \u0111\u01A1n, container, B/L, PO, h\xE3ng t\xE0u...">
                        </div>
                    </div>

                    <!-- Filter Tabs -->
                    <div class="hub-filter-tabs">
                        <button class="hub-tab-btn active" data-tab="all">T\u1EA5t c\u1EA3 (<span id="tab-cnt-all">0</span>)</button>
                        <button class="hub-tab-btn" data-tab="In Transit">\u0110ang v\u1EADn chuy\u1EC3n (<span id="tab-cnt-transit">0</span>)</button>
                        <button class="hub-tab-btn" data-tab="Delayed">Tr\u1EC5 h\u1EA1n (<span id="tab-cnt-delayed">0</span>)</button>
                        <button class="hub-tab-btn" data-tab="Stale">M\u1EA5t t\xEDn hi\u1EC7u (<span id="tab-cnt-stale">0</span>)</button>
                        <button class="hub-tab-btn" data-tab="Delivered">\u0110\xE3 giao h\xE0ng (<span id="tab-cnt-delivered">0</span>)</button>
                    </div>

                    <!-- Shipment Data Table -->
                    <div class="hub-table-wrapper">
                        <table class="table table-hover hub-data-table" id="hub-shipments-table">
                            <thead>
                                <tr>
                                    <th style="width: 22%;">V\u1EADn \u0111\u01A1n / Container</th>
                                    <th style="width: 18%;">H\xE3ng t\xE0u & Ph\u01B0\u01A1ng ti\u1EC7n</th>
                                    <th style="width: 20%;">C\u1EA3ng \u0110i \u2794 \u0110\u1EBFn</th>
                                    <th style="width: 15%;">L\u1ECBch tr\xECnh (ETD / ETA)</th>
                                    <th style="width: 13%;">\u0110\u1ED9 tr\u1EC5</th>
                                    <th style="width: 12%; text-align: center;">Thao t\xE1c</th>
                                </tr>
                            </thead>
                            <tbody id="hub-shipments-tbody">
                                <tr>
                                    <td colspan="6" class="text-center text-muted" style="padding: 30px;">
                                        <i class="fa fa-spinner fa-spin"></i> \u0110ang t\u1EA3i d\u1EEF li\u1EC7u v\u1EADn chuy\u1EC3n...
                                    </td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                </div>

                <!-- KH\u1ED0I 5: Trung T\xE2m C\u1EA3nh B\xE1o Ngo\u1EA1i L\u1EC7 & Bi\u1EBFn \u0110\u1ED9ng ETA (35%) -->
                <div class="hub-exceptions-panel">
                    <div class="hub-card-header">
                        <div class="card-header-title">
                            <span class="header-icon">
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#DC2626" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                                    <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
                                    <line x1="12" y1="8" x2="12" y2="12"/>
                                    <line x1="12" y1="16" x2="12.01" y2="16"/>
                                </svg>
                            </span>
                            <span class="header-text">Trung T\xE2m Ngo\u1EA1i L\u1EC7 & C\u1EA3nh B\xE1o (Exception Center)</span>
                        </div>
                        <span class="badge badge-warning" id="hub-exception-count-badge">0 s\u1EF1 c\u1ED1</span>
                    </div>
                    <div class="hub-exceptions-list" id="hub-exceptions-list">
                        <!-- S\u1EBD \u0111\u01B0\u1EE3c render \u0111\u1ED9ng qua JS -->
                        <div class="text-center text-muted" style="padding: 35px 15px;">
                            <i class="fa fa-check-circle text-success" style="font-size: 28px; margin-bottom: 8px;"></i>
                            <p style="margin: 0; font-size: 13px;">Kh\xF4ng c\xF3 s\u1EF1 c\u1ED1 ho\u1EB7c c\u1EA3nh b\xE1o ngo\u1EA1i l\u1EC7 \u0111ang m\u1EDF.</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- TAB 3: TRADE COST & LANDED COST MANAGEMENT DASHBOARD -->
    <div class="logistics-tab-pane" id="tab-pane-trade-cost">
            <!-- 1. Top Control Bar (matching tc-tab-control-bar) -->
            <div class="tc-tab-control-bar">
                <div class="tc-select-case-group">
                    <label for="tcd-case-selector" class="tc-select-label">
                        <i class="fa fa-calculator" style="color: #0284c7;"></i> Ch\u1ECDn h\u1ED3 s\u01A1 Trade Case:
                    </label>
                    <div class="tc-select-wrapper">
                        <select id="tcd-case-selector" class="form-control tc-case-select-dropdown">
                            <!-- Populated dynamically via API -->
                        </select>
                    </div>
                </div>
                <div class="tc-tab-control-actions">
                    <div class="hub-filter-tabs" style="border: 1px solid #e2e8f0; border-radius: 6px; background: #ffffff; padding: 2px;">
                        <button class="hub-tab-btn active tcd-type-btn" data-type="all">T\u1EA5t c\u1EA3</button>
                        <button class="hub-tab-btn tcd-type-btn" data-type="import">Nh\u1EADp kh\u1EA9u (Landed Cost)</button>
                        <button class="hub-tab-btn tcd-type-btn" data-type="export">Xu\u1EA5t kh\u1EA9u (Export Margin)</button>
                    </div>
                    <button class="btn btn-default btn-sm" id="tcd-btn-refresh" title="L\xE0m m\u1EDBi"><i class="fa fa-refresh"></i> L\xE0m m\u1EDBi</button>
                    <button class="btn btn-primary btn-sm hub-btn-sync" id="tcd-btn-new-sheet"><i class="fa fa-plus"></i> L\u1EADp Cost Sheet</button>
                    <button class="btn btn-default btn-sm" id="tcd-btn-sync-lcv" title="\u0110\u1ED3ng b\u1ED9 sang ERPNext Landed Cost Voucher"><i class="fa fa-exchange"></i> \u0110\u1ED3ng b\u1ED9 LCV</button>
                </div>
            </div>

            <!-- 2. KPI Summary Grid (4 Cards matching Hub style) -->
            <div class="hub-kpi-grid">
                <div class="hub-kpi-card kpi-total">
                    <div class="kpi-icon-wrap">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#475569" stroke-width="2">
                            <rect x="2" y="4" width="20" height="16" rx="2"></rect>
                            <line x1="12" y1="8" x2="12" y2="16"></line>
                            <line x1="8" y1="12" x2="16" y2="12"></line>
                        </svg>
                    </div>
                    <div class="kpi-data">
                        <div class="kpi-label">Tr\u1ECB gi\xE1 h\xE0ng mua (FOB)</div>
                        <div class="kpi-value" id="tcd-kpi-po-val">$125,000.00</div>
                        <div class="kpi-desc">Tr\u1ECB gi\xE1 tr\xEAn h\u1EE3p \u0111\u1ED3ng ngo\u1EA1i th\u01B0\u01A1ng</div>
                    </div>
                </div>

                <div class="hub-kpi-card kpi-transit">
                    <div class="kpi-icon-wrap">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#0284c7" stroke-width="2">
                            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                            <polyline points="14 2 14 8 20 8"></polyline>
                        </svg>
                    </div>
                    <div class="kpi-data">
                        <div class="kpi-label">Chi ph\xED d\u1EF1 to\xE1n (Estimated)</div>
                        <div class="kpi-value" id="tcd-kpi-est-val" style="color: #0284c7;">$16,800.00</div>
                        <div class="kpi-desc">\u0110\u1ECBnh m\u1EE9c chi ph\xED logistics d\u1EF1 ki\u1EBFn</div>
                    </div>
                </div>

                <div class="hub-kpi-card">
                    <div class="kpi-icon-wrap" style="background-color: #ecfdf5;">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#059669" stroke-width="2">
                            <line x1="12" y1="1" x2="12" y2="23"></line>
                            <path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path>
                        </svg>
                    </div>
                    <div class="kpi-data">
                        <div class="kpi-label">Chi ph\xED th\u1EF1c t\u1EBF (Actual)</div>
                        <div class="kpi-value" id="tcd-kpi-act-val" style="color: #059669;">$18,350.00</div>
                        <div class="kpi-desc">T\u1ED5ng chi ph\xED theo h\xF3a \u0111\u01A1n nh\xE0 cung c\u1EA5p</div>
                    </div>
                </div>

                <div class="hub-kpi-card kpi-delayed">
                    <div class="kpi-icon-wrap">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#dc2626" stroke-width="2">
                            <polyline points="23 6 13.5 15.5 8.5 10.5 1 18"></polyline>
                            <polyline points="17 6 23 6 23 12"></polyline>
                        </svg>
                    </div>
                    <div class="kpi-data">
                        <div class="kpi-label">Ch\xEAnh l\u1EC7ch chi ph\xED (Variance)</div>
                        <div class="kpi-value" id="tcd-kpi-var-val" style="color: #dc2626;">+$1,550.00 (+9.2%)</div>
                        <div class="kpi-desc">C\u1EA3nh b\xE1o: V\u01B0\u1EE3t d\u1EF1 to\xE1n ban \u0111\u1EA7u</div>
                    </div>
                </div>
            </div>

            <!-- 3. Split Section (65% / 35%) -->
            <div class="hub-split-section">
                <!-- C\u1ED8T TR\xC1I (65%): B\u1EA3ng K\xEA Chi Ti\u1EBFt 11 Kho\u1EA3n Chi Ph\xED & Custom Allocation Engine -->
                <div class="hub-table-panel">
                    <div class="hub-card-header">
                        <div class="card-header-title">
                            <span class="header-icon">
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0284c7" stroke-width="2">
                                    <rect x="2" y="3" width="20" height="14" rx="2" ry="2"></rect>
                                    <line x1="8" y1="21" x2="16" y2="21"></line>
                                    <line x1="12" y1="17" x2="12" y2="21"></line>
                                </svg>
                            </span>
                            <span class="header-text">B\u1EA3ng K\xEA Chi Ti\u1EBFt 11 Kho\u1EA3n Chi Ph\xED Logistics (Cost Sheet Items)</span>
                        </div>
                        <div class="card-header-controls">
                            <span class="badge-status badge-in-transit" id="tcd-status-badge">\u0110ang \u0110\u1ED1i So\xE1t</span>
                        </div>
                    </div>

                    <div class="hub-table-wrapper" style="max-height: 380px;">
                        <table class="table hub-data-table">
                            <thead>
                                <tr>
                                    <th>Kho\u1EA3n Chi Ph\xED (Cost Type)</th>
                                    <th>Nh\xE0 Cung C\u1EA5p</th>
                                    <th>S\u1ED1 H\xF3a \u0110\u01A1n</th>
                                    <th class="text-right">D\u1EF1 To\xE1n</th>
                                    <th class="text-right">Th\u1EF1c T\u1EBF</th>
                                    <th class="text-right">Ch\xEAnh L\u1EC7ch</th>
                                    <th class="text-center">Tr\u1EA1ng Th\xE1i</th>
                                </tr>
                            </thead>
                            <tbody id="tcd-cost-items-tbody">
                                <!-- Rendered dynamically -->
                            </tbody>
                        </table>
                    </div>

                    <!-- Custom Landed Cost Allocation Engine Card inside Panel -->
                    <div style="border-top: 1px solid #e2e8f0; padding: 16px 18px; background: #ffffff;">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; flex-wrap: wrap; gap: 8px;">
                            <div>
                                <h4 style="margin: 0; font-size: 13.5px; font-weight: 700; color: #0f172a; display: flex; align-items: center; gap: 8px;">
                                    <i class="fa fa-sliders" style="color: #0d9488;"></i>
                                    Custom Cost Allocation Engine (Ph\xE2n B\u1ED5 Gi\xE1 V\u1ED1n Landed Cost)
                                </h4>
                                <span style="font-size: 11.5px; color: #64748b;">T\u1EF1 \u0111\u1ED9ng ph\xE2n b\u1ED5 chi ph\xED v\xE0o t\u1EEBng m\u1EB7t h\xE0ng trong Purchase Receipt theo chu\u1EA9n k\u1EBF to\xE1n ERPNext</span>
                            </div>
                            <div style="display: flex; gap: 6px;">
                                <button class="btn btn-xs btn-default tcd-alloc-btn active" data-rule="weight"><i class="fa fa-balance-scale"></i> Tr\u1ECDng l\u01B0\u1EE3ng (Weight)</button>
                                <button class="btn btn-xs btn-default tcd-alloc-btn" data-rule="value"><i class="fa fa-dollar"></i> Tr\u1ECB gi\xE1 (Value)</button>
                                <button class="btn btn-xs btn-default tcd-alloc-btn" data-rule="qty"><i class="fa fa-cubes"></i> S\u1ED1 l\u01B0\u1EE3ng (Qty)</button>
                                <button class="btn btn-xs btn-default tcd-alloc-btn" data-rule="volume"><i class="fa fa-cube"></i> Th\u1EC3 t\xEDch (CBM)</button>
                            </div>
                        </div>

                        <div class="table-responsive" style="max-height: 240px; overflow-y: auto;">
                            <table class="table table-bordered hub-data-table" style="font-size: 12px;">
                                <thead>
                                    <tr style="background: #f8fafc;">
                                        <th>M\xE3 H\xE0ng (Item)</th>
                                        <th>T\xEAn M\u1EB7t H\xE0ng</th>
                                        <th class="text-center">S\u1ED1 L\u01B0\u1EE3ng</th>
                                        <th class="text-right">\u0110\u01A1n Gi\xE1 Mua</th>
                                        <th class="text-right">Ph\xED Ph\xE2n B\u1ED5</th>
                                        <th class="text-right">Gi\xE1 V\u1ED1n Th\u1EF1c T\u1EBF (Landed Cost)</th>
                                        <th class="text-center">% T\u0103ng</th>
                                    </tr>
                                </thead>
                                <tbody id="tcd-allocation-tbody">
                                    <!-- Rendered dynamically -->
                                </tbody>
                            </table>
                        </div>

                        <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 10px; padding-top: 8px; border-top: 1px dashed #e2e8f0; font-size: 12px; flex-wrap: wrap; gap: 8px;">
                            <span style="color: #059669; font-weight: 600;"><i class="fa fa-check-circle"></i> \u0110\u1ED9 l\u1EC7ch l\xE0m tr\xF2n: 0.00 USD (Kh\u1EDBp 100% chi ph\xED th\u1EF1c t\u1EBF)</span>
                            <button class="btn btn-xs btn-primary hub-btn-sync" id="tcd-btn-apply-lcv"><i class="fa fa-check"></i> C\u1EADp Nh\u1EADt Gi\xE1 V\u1ED1n V\xE0o ERPNext LCV</button>
                        </div>
                    </div>
                </div>

                <!-- C\u1ED8T PH\u1EA2I (35%): Audit, LCV Sync, Export Margin -->
                <div class="hub-exceptions-panel">
                    <!-- 1. Audit & Anomaly Detection -->
                    <div class="hub-card-header">
                        <div class="card-header-title">
                            <span class="header-icon">
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#d97706" stroke-width="2">
                                    <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path>
                                    <line x1="12" y1="9" x2="12" y2="13"></line>
                                    <line x1="12" y1="17" x2="12.01" y2="17"></line>
                                </svg>
                            </span>
                            <span class="header-text">Ki\u1EC3m To\xE1n & R\u1EE7i Ro Chi Ph\xED (Cost Audit)</span>
                        </div>
                        <span class="badge-status badge-stale" id="tcd-audit-badge">1 L\u01B0u \xFD</span>
                    </div>
                    <div class="hub-exceptions-list" id="tcd-audit-list">
                        <!-- Duplicate Check -->
                        <div class="hub-exception-card" style="border-left: 4px solid #10b981;">
                            <div class="exception-card-header">
                                <span class="exception-title" style="color: #047857;"><i class="fa fa-check"></i> Tr\xF9ng L\u1EB7p H\xF3a \u0110\u01A1n (Duplicate Check)</span>
                                <span class="delay-tag-ontime">H\u1EE3p l\u1EC7</span>
                            </div>
                            <div class="exception-card-body">Kh\xF4ng ph\xE1t hi\u1EC7n h\xF3a \u0111\u01A1n tr\xF9ng l\u1EB7p s\u1ED1 ch\u1EE9ng t\u1EEB ho\u1EB7c nh\xE0 cung c\u1EA5p.</div>
                        </div>

                        <!-- Missing Critical Cost Check -->
                        <div class="hub-exception-card warning">
                            <div class="exception-card-header">
                                <span class="exception-title" style="color: #b45309;"><i class="fa fa-exclamation-triangle"></i> Chi Ph\xED Tr\u1ECDng Y\u1EBFu (Missing Cost Check)</span>
                                <span class="delay-tag-positive">C\u1EA7n r\xE0 so\xE1t</span>
                            </div>
                            <div class="exception-card-body">Ch\u01B0a nh\u1EADn h\xF3a \u0111\u01A1n n\xE2ng h\u1EA1 c\u1EA3ng \u0111\xEDch (Port Handling D/O). C\u1EA7n li\xEAn h\u1EC7 \u0111\u1EA1i l\xFD h\xE3ng t\xE0u tr\u01B0\u1EDBc ng\xE0y 14/10.</div>
                        </div>

                        <!-- Wrong-case Check -->
                        <div class="hub-exception-card" style="border-left: 4px solid #10b981;">
                            <div class="exception-card-header">
                                <span class="exception-title" style="color: #047857;"><i class="fa fa-check"></i> G\xE1n \u0110\xFAng V\u1EE5 Vi\u1EC7c (Association Check)</span>
                                <span class="delay-tag-ontime">Kh\u1EDBp 100%</span>
                            </div>
                            <div class="exception-card-body">T\u1EA5t c\u1EA3 6 h\xF3a \u0111\u01A1n d\u1ECBch v\u1EE5 \u0111\u1EC1u tham chi\u1EBFu ch\xEDnh x\xE1c s\u1ED1 PO-2026-0042 v\xE0 Trade Case IMP-2026-001.</div>
                        </div>
                    </div>

                    <!-- 2. ERPNext Landed Cost Voucher Status Card -->
                    <div style="border-top: 1px solid #e2e8f0; padding: 14px 16px; background: #ffffff;">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                            <span style="font-size: 12.5px; font-weight: 700; color: #0f172a;"><i class="fa fa-link" style="color: #0284c7;"></i> ERPNext Landed Cost Voucher</span>
                            <span class="tc-badge-erp submitted" id="tcd-lcv-badge">LCV-2026-0004</span>
                        </div>
                        <div style="font-size: 11.5px; color: #64748b; line-height: 1.45; margin-bottom: 10px;">
                            D\u1EEF li\u1EC7u ph\xE2n b\u1ED5 \u0111\u01B0\u1EE3c ghi nh\u1EADn t\u1EF1 \u0111\u1ED9ng v\xE0o ch\u1EE9ng t\u1EEB ti\xEAu chu\u1EA9n c\u1EE7a ERPNext, c\u1EADp nh\u1EADt tr\u1EF1c ti\u1EBFp v\xE0o \u0111\u1ECBnh gi\xE1 t\u1ED3n kho (Inventory Valuation) v\xE0 gi\xE1 v\u1ED1n (COGS).
                        </div>
                        <div style="display: flex; gap: 8px;">
                            <a href="/app/landed-cost-voucher" class="btn btn-default btn-xs" style="flex: 1; text-align: center;"><i class="fa fa-external-link"></i> M\u1EDF LCV ERPNext</a>
                        </div>
                    </div>

                    <!-- 3. Export Profitability Card -->
                    <div id="tcd-export-profitability-box" style="border-top: 1px solid #e2e8f0; padding: 14px 16px; background: #ffffff;">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                            <span style="font-size: 12.5px; font-weight: 700; color: #0f172a;"><i class="fa fa-bar-chart" style="color: #059669;"></i> Hi\u1EC7u Qu\u1EA3 L\xF4 Xu\u1EA5t Kh\u1EA9u (Export Margin)</span>
                            <span class="delay-tag-ontime">+24.3% Bi\xEAn L\u1EE3i Nhu\u1EADn</span>
                        </div>
                        <table class="table tc-table" style="margin-bottom: 0;">
                            <tr>
                                <td class="label-col">Doanh thu xu\u1EA5t kh\u1EA9u:</td>
                                <td class="val-col text-right">$65,000.00</td>
                            </tr>
                            <tr>
                                <td class="label-col">Gi\xE1 v\u1ED1n h\xE0ng b\xE1n (COGS):</td>
                                <td class="val-col text-right">$45,000.00</td>
                            </tr>
                            <tr>
                                <td class="label-col">Chi ph\xED logistics xu\u1EA5t kh\u1EA9u:</td>
                                <td class="val-col text-right">$4,200.00</td>
                            </tr>
                            <tr style="border-top: 1px solid #e2e8f0; font-weight: 700;">
                                <td class="label-col" style="color: #059669;">L\u1EE3i nhu\u1EADn g\u1ED9p th\u1EF1c t\u1EBF:</td>
                                <td class="val-col text-right" style="color: #059669; font-size: 13.5px;">$15,800.00</td>
                            </tr>
                        </table>
                    </div>
                </div>
            </div>
        </div>

                <!-- TAB 4: LOGISTICS AI COPILOT WORKSPACE (MODERN GEMINI/CLAUDE/CHATGPT STYLE) -->
        <div class="logistics-tab-pane" id="tab-pane-ai-copilot">
            <div class="lw-copilot-container">
                <!-- Left: Modern Chat Sessions Sidebar (Collapsible) -->
                <aside class="lw-copilot-sessions-panel">
                    <div class="lw-copilot-sessions-header">
                        <button id="copilot-btn-new-chat" class="lw-btn-new-chat" title="T\u1EA1o cu\u1ED9c h\u1ED9i tho\u1EA1i m\u1EDBi">
                            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                                <line x1="12" y1="5" x2="12" y2="19"></line>
                                <line x1="5" y1="12" x2="19" y2="12"></line>
                            </svg>
                            <span>Cu\u1ED9c h\u1ED9i tho\u1EA1i m\u1EDBi</span>
                        </button>
                    </div>
                    <div class="lw-copilot-search-wrap">
                        <svg class="lw-copilot-search-icon" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2">
                            <circle cx="11" cy="11" r="8"></circle>
                            <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
                        </svg>
                        <input type="text" id="copilot-session-search" class="form-control lw-copilot-search-input" placeholder="T\xECm ki\u1EBFm h\u1ED9i tho\u1EA1i...">
                    </div>
                    <div class="lw-copilot-sessions-list" id="copilot-sessions-list">
                        <div class="lw-session-group-title">G\u1EA7n \u0111\xE2y</div>
                        <div class="lw-session-item active" data-prompt="Ph\xE2n t\xEDch chi ti\u1EBFt nguy\xEAn nh\xE2n sai l\u1EC7ch chi ph\xED th\u1EF1c t\u1EBF so v\u1EDBi ng\xE2n s\xE1ch d\u1EF1 to\xE1n c\u1EE7a h\u1ED3 s\u01A1 IMP-2026-001">
                            <svg class="lw-session-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                            </svg>
                            <div class="lw-session-info">
                                <span class="lw-session-title">Ph\xE2n t\xEDch sai l\u1EC7ch chi ph\xED IMP-2026-001</span>
                                <span class="lw-session-time">10:45 AM</span>
                            </div>
                        </div>
                        <div class="lw-session-item" data-prompt="Cho bi\u1EBFt t\u1ECDa \u0111\u1ED9 AIS hi\u1EC7n t\u1EA1i, v\u1EADn t\u1ED1c h\u1EA3i l\xFD v\xE0 d\u1EF1 b\xE1o th\u1EDDi gian c\u1EADp c\u1EA3ng \u0110\xE0 N\u1EB5ng c\u1EE7a t\xE0u Maersk Mc-Kinney Moller">
                            <svg class="lw-session-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                            </svg>
                            <div class="lw-session-info">
                                <span class="lw-session-title">Tra c\u1EE9u l\u1ECBch t\xE0u Maersk Mc-Kinney</span>
                                <span class="lw-session-time">09:12 AM</span>
                            </div>
                        </div>
                        <div class="lw-session-item" data-prompt="Theo Th\xF4ng t\u01B0 85/2026/TT-BTC, m\xE1y m\xF3c thi\u1EBFt b\u1ECB th\xE1o r\u1EDDi ho\u1EB7c ch\u01B0a l\u1EAFp r\xE1p \u0111\u01B0\u1EE3c ph\xE2n lo\u1EA1i theo quy t\u1EAFc n\xE0o v\xE0 th\u1EE7 t\u1EE5c tr\u1EEB l\xF9i ra sao?">
                            <svg class="lw-session-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                            </svg>
                            <div class="lw-session-info">
                                <span class="lw-session-title">Th\xF4ng t\u01B0 85/2026 m\xE1y m\xF3c th\xE1o r\u1EDDi</span>
                                <span class="lw-session-time">14 Oct</span>
                            </div>
                        </div>
                    </div>
                    <!-- Bottom Knowledge Corpus Badge -->
                    <div class="lw-copilot-sidebar-footer">
                        <a href="/app/rag-knowledge-base#knowledge" class="lw-kb-status-link" title="Xem Kho tri th\u1EE9c RAG">
                            <span class="lw-status-indicator-dot"></span>
                            <span class="lw-status-text" id="copilot-rag-status-text"><strong>RAG Corpus:</strong> \u0110ang k\u1EBFt n\u1ED1i...</span>
                        </a>
                    </div>
                </aside>

                <!-- Right: Modern Chat Conversation Canvas -->
                <main class="lw-copilot-chat-workspace">
                    <!-- Modern Clean Header Bar -->
                    <div class="lw-copilot-chat-header">
                        <div class="lw-copilot-title-group">
                            <div class="lw-copilot-avatar">
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                                    <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
                                </svg>
                            </div>
                            <div>
                                <div class="lw-model-badge">
                                    <span class="lw-model-name">Logistics AI Copilot</span>
                                    <span class="lw-model-tag">v2.4 \u2022 Hybrid RAG</span>
                                </div>
                            </div>
                        </div>
                        <div class="lw-copilot-actions">
                            <div class="tc-select-case-group" style="margin: 0; display: flex; align-items: center; gap: 6px;">
                                <span style="font-size: 12px; font-weight: 600; color: #64748b;">H\u1ED3 s\u01A1:</span>
                                <select id="copilot-context-case" class="form-control tc-case-select-dropdown" style="height: 32px; font-size: 12px; min-width: 160px; border-radius: 6px;">
                                    <!-- Populated dynamically via API -->
                                </select>
                            </div>
                            <button class="btn btn-default btn-xs" id="copilot-btn-clear" title="X\xF3a m\xE0n h\xECnh tr\xF2 chuy\u1EC7n" style="border-radius: 6px; padding: 5px 10px;">
                                <i class="fa fa-trash-o"></i> X\xF3a
                            </button>
                        </div>
                    </div>

                    <!-- Messages stream thread -->
                    <div class="lw-copilot-messages-thread" id="copilot-messages-thread">
                        <!-- Welcome hero banner with ChatGPT/Claude style prompt cards -->
                        <div class="lw-copilot-welcome-box">
                            <div class="lw-welcome-hero-badge">
                                <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#0284c7" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                                    <path d="M12 2L2 7l10 5 10-5-10-5z"></path>
                                    <path d="M2 17l10 5 10-5"></path>
                                    <path d="M2 12l10 5 10-5"></path>
                                </svg>
                            </div>
                            <h3 class="lw-welcome-title">Tr\u1EE3 L\xFD AI Nghi\u1EC7p V\u1EE5 Logistics & Ngo\u1EA1i Th\u01B0\u01A1ng</h3>
                            <p class="lw-welcome-sub">
                                K\u1EBFt n\u1ED1i d\u1EEF li\u1EC7u th\u1EDDi gian th\u1EF1c t\u1EEB Bi\u1EC3u thu\u1EBF XNK, Th\xF4ng t\u01B0 85/2026/TT-BTC, V\u1EADn \u0111\u01A1n DCSA v\xE0 Ph\xE2n b\u1ED5 Landed Cost ERPNext.
                            </p>
                            <div class="lw-starter-cards-grid">
                                <div class="lw-starter-card" data-prompt="Theo Th\xF4ng t\u01B0 85/2026/TT-BTC, m\xE1y m\xF3c thi\u1EBFt b\u1ECB th\xE1o r\u1EDDi ho\u1EB7c ch\u01B0a l\u1EAFp r\xE1p \u0111\u01B0\u1EE3c ph\xE2n lo\u1EA1i theo quy t\u1EAFc n\xE0o v\xE0 th\u1EE7 t\u1EE5c tr\u1EEB l\xF9i ra sao?">
                                    <div class="lw-card-icon icon-blue">
                                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>
                                    </div>
                                    <div class="lw-card-title">Th\xF4ng t\u01B0 85/2026/TT-BTC & GIR 2(a)</div>
                                    <div class="lw-card-desc">Quy t\u1EAFc ph\xE2n lo\u1EA1i m\xE1y m\xF3c th\xE1o r\u1EDDi v\xE0 th\u1EE7 t\u1EE5c phi\u1EBFu tr\u1EEB l\xF9i linh ki\u1EC7n.</div>
                                </div>

                                <div class="lw-starter-card" data-prompt="Ph\xE2n t\xEDch chi ti\u1EBFt nguy\xEAn nh\xE2n sai l\u1EC7ch chi ph\xED th\u1EF1c t\u1EBF so v\u1EDBi ng\xE2n s\xE1ch d\u1EF1 to\xE1n c\u1EE7a h\u1ED3 s\u01A1 IMP-2026-001">
                                    <div class="lw-card-icon icon-emerald">
                                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="1" x2="12" y2="23"></line><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path></svg>
                                    </div>
                                    <div class="lw-card-title">Ph\xE2n t\xEDch sai l\u1EC7ch Landed Cost</div>
                                    <div class="lw-card-desc">Ki\u1EC3m tra ch\xEAnh l\u1EC7ch chi ph\xED th\u1EF1c t\u1EBF vs d\u1EF1 to\xE1n l\xF4 h\xE0ng IMP-2026-001 (+9.2%).</div>
                                </div>

                                <div class="lw-starter-card" data-prompt="Cho bi\u1EBFt t\u1ECDa \u0111\u1ED9 AIS hi\u1EC7n t\u1EA1i, v\u1EADn t\u1ED1c h\u1EA3i l\xFD v\xE0 d\u1EF1 b\xE1o th\u1EDDi gian c\u1EADp c\u1EA3ng \u0110\xE0 N\u1EB5ng c\u1EE7a t\xE0u Maersk Mc-Kinney Moller">
                                    <div class="lw-card-icon icon-cyan">
                                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"></polygon></svg>
                                    </div>
                                    <div class="lw-card-title">Theo d\xF5i t\xE0u Maersk v\u1EC1 \u0110\xE0 N\u1EB5ng</div>
                                    <div class="lw-card-desc">T\u1ECDa \u0111\u1ED9 AIS th\u1EF1c t\u1EBF, v\u1EADn t\u1ED1c h\u1EA3i l\xFD v\xE0 d\u1EF1 b\xE1o th\u1EDDi gian c\u1EADp c\u1EA3ng Ti\xEAn Sa.</div>
                                </div>

                                <div class="lw-starter-card" data-prompt="Gi\u1EA3i th\xEDch Ch\xFA gi\u1EA3i 4 v\xE0 5 Ph\u1EA7n XVI v\u1EC1 ph\xE2n lo\u1EA1i t\u1ED5 h\u1EE3p thi\u1EBFt b\u1ECB m\xE1y m\xF3c li\xEAn k\u1EBFt ch\u1EE9c n\u0103ng">
                                    <div class="lw-card-icon icon-amber">
                                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"></path><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"></path></svg>
                                    </div>
                                    <div class="lw-card-title">Ch\xFA gi\u1EA3i Ph\u1EA7n XVI & Bi\u1EC3u thu\u1EBF</div>
                                    <div class="lw-card-desc">Ch\xFA gi\u1EA3i 4 & 5 Ph\u1EA7n XVI v\u1EC1 t\u1ED5 h\u1EE3p thi\u1EBFt b\u1ECB v\xE0 quy tr\xECnh tr\u1EEB l\xF9i h\u1EA3i quan.</div>
                                </div>
                            </div>
                        </div>

                        <!-- Chat Messages List -->
                        <div id="copilot-chat-history"></div>
                    </div>

                    <!-- Modern Claude/ChatGPT style bottom floating input box -->
                    <div class="lw-copilot-input-area">
                        <div class="lw-copilot-input-box">
                            <textarea id="copilot-input-textarea" class="lw-copilot-textarea" placeholder="H\u1ECFi AI Copilot v\u1EC1 Th\xF4ng t\u01B0 85, ph\xE2n b\u1ED5 gi\xE1 v\u1ED1n, h\xE0nh tr\xECnh t\xE0u... (Enter g\u1EEDi, Shift+Enter xu\u1ED1ng d\xF2ng)" rows="1"></textarea>
                            <button id="copilot-btn-send" class="lw-copilot-send-btn" title="G\u1EEDi c\xE2u h\u1ECFi" disabled>
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                                    <line x1="12" y1="19" x2="12" y2="5"></line>
                                    <polyline points="5 12 12 5 19 12"></polyline>
                                </svg>
                            </button>
                        </div>
                        <div class="lw-copilot-disclaimer">
                            Logistics AI Copilot v2.4 \u2022 K\u1EBFt n\u1ED1i tr\u1EF1c ti\u1EBFp RAG Knowledge Base & D\u1EEF li\u1EC7u ERPNext.
                        </div>
                    </div>
                </main>
            </div>
        </div>
    </div>
</div>`;var B=class{constructor(e){this.wrapper=e,this.currentTab="executive",this.currentCaseId="",this.executiveDashboard=e?e.executive_dashboard:null,this.trackingHub=e?e.shipment_tracking_hub:null,this.overviewController=e?e.trade_case_overview:null,this.tradeCostDashboard=e?e.trade_cost_dashboard:null,this.aiCopilot=e?e.logistics_ai_copilot:null}switch_tab(e,t){t=t||{},this.currentTab=e;let i=this.wrapper?$(this.wrapper):$(document),n="executive";e==="overview"||e==="trade-case"||e==="dossier"?n="overview":e==="tracking"||e==="shipment-tracking-hub"?n="tracking":e==="cost"||e==="trade-cost"||e==="trade-cost-dashboard"?n="cost":e==="copilot"||e==="ai-copilot"||e==="logistics-ai-chatbot"?n="copilot":(e==="executive"||e==="exec"||e==="command-center")&&(n="executive"),i.find(".logistics-nav-tab").removeClass("active"),n==="executive"?i.find("#btn-tab-executive").addClass("active"):n==="overview"?i.find("#btn-tab-overview").addClass("active"):n==="tracking"?i.find("#btn-tab-tracking").addClass("active"):n==="cost"?i.find("#btn-tab-cost").addClass("active"):n==="copilot"&&i.find("#btn-tab-copilot").addClass("active"),i.find(".logistics-tab-pane").removeClass("active").removeAttr("style");let a="#tab-pane-executive";n==="overview"?a="#tab-pane-trade-case":n==="tracking"?a="#tab-pane-shipment-tracking":n==="cost"?a="#tab-pane-trade-cost":n==="copilot"&&(a="#tab-pane-ai-copilot"),n==="copilot"||typeof frappe!="undefined"&&frappe.get_route&&(frappe.get_route()[1]==="logistics-ai-copilot"||frappe.get_route()[1]==="logistics_ai_copilot")?($("#logistics-ai-fab-container").hide(),$("#logistics-ai-drawer").hide()):$("#logistics-ai-fab-container").show();let l=i.find(a);if(l.length&&(l[0].offsetWidth,l.addClass("active")),this.wrapper&&this.wrapper.shipment_tracking_hub&&this.wrapper.shipment_tracking_hub.page){let c={executive:__("Executive Logistics Command Center"),overview:__("Trade Case Dossier"),tracking:__("Shipment Tracking Hub"),cost:__("Trade Cost & Landed Cost Dashboard"),copilot:__("Logistics AI Copilot")};this.wrapper.shipment_tracking_hub.page.set_title(c[n]||c.executive)}if(n==="executive")this.executiveDashboard&&this.executiveDashboard.load_data();else if(n==="tracking")this.trackingHub&&(this.trackingHub&&this.trackingHub.map&&setTimeout(()=>{this.trackingHub.map.invalidateSize()},150),t.shipment_id?this.trackingHub.data?(this.trackingHub.select_shipment(t.shipment_id),this.trackingHub.refresh(t.shipment_id)):this.trackingHub.refresh(t.shipment_id):this.trackingHub.data||this.trackingHub.refresh());else if(n==="overview")this.overviewController&&(t.case_id?this.overviewController.load_case(t.case_id):this.overviewController.currentData||this.overviewController.load_case(this.currentCaseId||""));else if(n==="cost"){if(this.tradeCostDashboard){let c=t.case_id||this.currentCaseId||"";this.tradeCostDashboard.load_data(c)}}else n==="copilot"&&this.aiCopilot&&this.aiCopilot.on_tab_shown(t)}};function z(b){if(!!b)try{let e=$(b);e.addClass("logistics-full-bleed-page");let t=e.closest(".page-container");t.length&&(t.addClass("logistics-full-width"),t.css({"max-width":"100%",padding:"0",margin:"0",width:"100%","background-color":"#f8fafc"}),t.find(".page-head").hide(),t.find(".page-body, .page-content, .layout-main-section-wrapper, .layout-main-section, .layout-main, .container-fluid, .container").css({"max-width":"100%",width:"100%",padding:"0",margin:"0",border:"none","box-shadow":"none",background:"#f8fafc","background-color":"#f8fafc"})),e.find(".page-content.container").removeClass("container").addClass("container-fluid"),e.find(".container").removeClass("container").addClass("container-fluid"),e.find(".page-head").hide(),e.find(".page-body, .page-content, .container-fluid, .layout-main-section-wrapper, .layout-main-section, .layout-main").css({"max-width":"100%",width:"100%",padding:"0",margin:"0",border:"none","box-shadow":"none",background:"#f8fafc","background-color":"#f8fafc"})}catch(e){console.warn("make_page_full_bleed warning:",e)}}function X(b,e,t){!t||(z(t),t.unifiedHub||(t.executive_dashboard=new Q(t),t.shipment_tracking_hub=new q(t,b),t.trade_case_overview=new V(t,t.shipment_tracking_hub),t.trade_cost_dashboard=new F(t),t.logistics_ai_copilot=new G(t),t.unifiedHub=new B(t),t.unifiedHub.executiveDashboard=t.executive_dashboard,t.unifiedHub.trackingHub=t.shipment_tracking_hub,t.unifiedHub.overviewController=t.trade_case_overview,t.unifiedHub.tradeCostDashboard=t.trade_cost_dashboard,t.unifiedHub.aiCopilot=t.logistics_ai_copilot,t.executive_dashboard.unifiedHub=t.unifiedHub,t.trade_case_overview.unifiedHub=t.unifiedHub,t.trade_cost_dashboard.unifiedHub=t.unifiedHub,t.logistics_ai_copilot.unifiedHub=t.unifiedHub,t.switch_to_tab=function(i,n){typeof n=="string"?i==="shipment-tracking-hub"||i==="tracking"?t.unifiedHub.switch_tab("tracking",{shipment_id:n}):i==="cost"||i==="trade-cost"||i==="trade-cost-dashboard"?t.unifiedHub.switch_tab("cost",{case_id:n}):i==="copilot"||i==="ai-copilot"?t.unifiedHub.switch_tab("copilot"):i==="executive"||i==="exec"?t.unifiedHub.switch_tab("executive"):t.unifiedHub.switch_tab("overview",{case_id:n}):t.unifiedHub.switch_tab(i,n)},re(t),t.executive_dashboard.init(),t.trade_case_overview.init(),t.trade_cost_dashboard.init(),t.logistics_ai_copilot.init(),typeof window!="undefined"&&window.initLogisticsAIWidget&&window.initLogisticsAIWidget(),z(t)),U(t,e))}function U(b,e){if(!b||!b.unifiedHub)return;z(b);let t=null,i=null,n=e||"overview";frappe.route_options&&(frappe.route_options.shipment&&(t=frappe.route_options.shipment,n="tracking"),frappe.route_options.case_id&&(i=frappe.route_options.case_id,frappe.route_options.tab||(n="overview")),frappe.route_options.tab&&(n=frappe.route_options.tab),frappe.route_options=null),t&&b.switch_to_tab?b.switch_to_tab("tracking",t):i&&b.switch_to_tab?b.switch_to_tab(n,i):b.switch_to_tab&&b.switch_to_tab(n)}function te(b,e){typeof frappe!="undefined"&&frappe.pages&&frappe.pages[b]&&(frappe.pages[b].on_page_load=function(t){X(b,e,t)},frappe.pages[b].on_page_show=function(t){U(t,e)})}var Q=class{constructor(e){this.wrapper=e,this.data=null,this.currentTimeRange="30d",this.bind_events()}bind_events(){let e=this;$(document).off("click","#exec-btn-refresh").on("click","#exec-btn-refresh",function(t){t.preventDefault(),e.load_data()}),$(document).off("change","#exec-time-range").on("change","#exec-time-range",function(){e.currentTimeRange=$(this).val(),e.load_data()}),$(document).off("click",".exec-action-btn").on("click",".exec-action-btn",function(t){t.preventDefault();let i=$(this).data("case");typeof frappe!="undefined"&&frappe.set_route?(frappe.route_options={case_id:i,tab:"overview"},frappe.set_route("trade-case-overview")):i&&e.wrapper&&e.wrapper.unifiedHub&&e.wrapper.unifiedHub.switch_tab("overview",{case_id:i})}),$(document).off("click",".pipeline-step").on("click",".pipeline-step",function(t){t.preventDefault();let i=$(this).find(".pipeline-step-name").text();frappe&&frappe.show_alert&&frappe.show_alert({message:__("\u0110ang quan s\xE1t ch\u1EB7ng: ")+i,indicator:"blue"},3)})}init(){this.load_data()}load_data(){let e=this;frappe.call({method:"logistics_wizard.api.get_executive_dashboard_summary",args:{time_range:e.currentTimeRange},callback:function(t){t&&t.message&&t.message.status==="success"?(e.data=t.message.data,e.render()):t&&t.message&&t.message.metrics&&(e.data=t.message,e.render())}})}render(){var t,i,n,s,a,l,c,o,r,u,h,d,v,_,k,x,m;if(!this.data)return;let e=this.data;if(e.metrics){let g=e.metrics,p=Number((t=g.total_cases)!=null?t:0),f=Number((i=g.import_cases)!=null?i:0),y=Number((n=g.export_cases)!=null?n:0),C=p>0?Math.round(f/p*100):0,I=p>0?100-C:0;$("#exec-val-total-cases").text(p),$("#exec-bar-import").css("width",C+"%").attr("title",`Nh\u1EADp kh\u1EA9u: ${f}`),$("#exec-bar-export").css("width",I+"%").attr("title",`Xu\u1EA5t kh\u1EA9u: ${y}`);let w=$("#tab-pane-executive .exec-kpi-card");if(w.length>=4){w.eq(0).find(".exec-badge").text(`${Number((s=g.active_cases)!=null?s:p)} \u0111ang x\u1EED l\xFD`),w.eq(0).find(".exec-kpi-footer").html(`<span><i class="fa fa-arrow-circle-down text-blue"></i> Nh\u1EADp kh\u1EA9u: <strong id="exec-sub-import">${f}</strong> (${C}%)</span><span><i class="fa fa-arrow-circle-up text-emerald"></i> Xu\u1EA5t kh\u1EA9u: <strong id="exec-sub-export">${y}</strong> (${I}%)</span>`);let T=Number((a=g.in_transit_shipments)!=null?a:0),L=p>0?Math.min(100,Math.round(T/p*100)):0,D=e.modality_split||{},M=Number((l=D.sea&&D.sea.count)!=null?l:0),S=Number((c=D.air&&D.air.count)!=null?c:0);$("#exec-val-in-transit").text(T),$("#exec-bar-transit").css("width",L+"%"),w.eq(1).find(".exec-badge").text(`${L}% Lu\u1ED3ng h\xE0ng`),w.eq(1).find(".exec-kpi-footer").html(`<span><i class="fa fa-ship text-cyan"></i> ${M} \u0110\u01B0\u1EDDng bi\u1EC3n</span><span><i class="fa fa-plane text-blue"></i> ${S} H\xE0ng kh\xF4ng</span>`);let A=Number((o=g.active_exceptions)!=null?o:0),H=Number((r=g.delayed_shipments)!=null?r:0),E=Number((u=g.customs_stuck)!=null?u:0),R=p>0?Math.min(100,Math.round(A/Math.max(p,1)*100)):0;$("#exec-val-alerts").text(A),w.eq(2).find(".exec-progress-bar").css("width",R+"%"),w.eq(2).find(".exec-badge").text(A>0?"C\u1EA7n ch\xFA \xFD":"\u1ED4n \u0111\u1ECBnh"),w.eq(2).find(".exec-kpi-footer").html(`<span><i class="fa fa-exclamation-triangle text-amber"></i> ${H} Tr\u1EC5 l\u1ECBch ETA</span><span><i class="fa fa-clock-o text-amber"></i> ${E} H\u1EA1n h\u1EA3i quan</span>`);let O=Number((h=g.total_spend)!=null?h:0),P=Number((v=(d=g.total_estimated_spend)!=null?d:e.cost_breakdown&&e.cost_breakdown.total_estimated)!=null?v:0),N=O-P,j=P>0?Math.round(N/P*1e3)/10:0,K=N>0,ie=N>0?"+":"-",W=j>0?"+":"",ne=P>0?Math.min(100,Math.round(O/P*100)):0;$("#exec-val-spend").text("$"+O.toLocaleString("en-US")),w.eq(3).find(".exec-badge").attr("class","exec-badge "+(K?"exec-badge-amber":"exec-badge-success")).text(K?`${W}${j}% V\u01B0\u1EE3t d\u1EF1 to\xE1n`:`${W}${j}% Ti\u1EBFt ki\u1EC7m`),w.eq(3).find(".exec-progress-bar").attr("class","exec-progress-bar "+(K?"bg-amber":"bg-emerald")).css("width",ne+"%"),w.eq(3).find(".exec-kpi-footer").html(`<span>D\u1EF1 to\xE1n: <strong>$${P.toLocaleString("en-US")}</strong></span><span>Ch\xEAnh l\u1EC7ch: <strong class="${K?"text-amber":"text-emerald"}">${N===0?"$0":ie+"$"+Math.abs(N).toLocaleString("en-US")}</strong></span>`)}else $("#exec-sub-import").text(f),$("#exec-sub-export").text(y),$("#exec-val-in-transit").text((_=g.in_transit_shipments)!=null?_:0),$("#exec-val-alerts").text((k=g.active_exceptions)!=null?k:0),$("#exec-val-spend").text("$"+Number((x=g.total_spend)!=null?x:0).toLocaleString("en-US"))}if(e.modality_split){let g=e.modality_split,f=[{key:"sea",icon:"fa-ship text-cyan",label:"\u0110\u01B0\u1EDDng bi\u1EC3n (FCL/LCL)",bar:"bg-cyan"},{key:"air",icon:"fa-plane text-blue",label:"H\xE0ng kh\xF4ng (Air Cargo)",bar:"bg-blue"},{key:"road",icon:"fa-truck text-emerald",label:"V\u1EADn t\u1EA3i b\u1ED9 (Trucking)",bar:"bg-emerald"}].map(C=>{let I=g[C.key]||{pct:0,count:0};return`
                    <div class="modality-row">
                        <span class="modality-title"><i class="fa ${C.icon}"></i> ${C.label}</span>
                        <div class="modality-bar-wrap">
                            <div class="modality-bar ${C.bar}" style="width: ${Number(I.pct||0)}%;"></div>
                        </div>
                        <span class="modality-pct">${Number(I.pct||0)}% (${Number(I.count||0)} l\xF4)</span>
                    </div>
                `}).join(""),y=$("#tab-pane-executive .exec-modality-block");y.length&&y.html('<span class="exec-subhead">T\u1EF7 Tr\u1ECDng Ph\u01B0\u01A1ng Th\u1EE9c V\u1EADn Chuy\u1EC3n:</span>'+f)}if(e.pipeline&&e.pipeline.length>0){let g=e.pipeline.map(p=>`
                    <div class="pipeline-step ${p.status==="warning"?"step-warning":""}" data-step="${p.key}">
                        <div class="pipeline-step-header">
                            <span class="pipeline-step-num">${p.step_no}</span>
                            <span class="pipeline-step-count">${p.count} \u0111\u01A1n</span>
                        </div>
                        <div class="pipeline-step-name">${p.label}</div>
                        <span class="pipeline-step-sub">${p.sub_label}</span>
                        <div class="pipeline-step-bar">
                            <div class="pipeline-step-fill ${p.status==="warning"?"bg-amber":"bg-blue"}" style="width: ${p.pct}%;"></div>
                        </div>
                    </div>
                `).join("");$("#exec-pipeline-container").html(g)}if(e.health_donut){let g=e.health_donut;$("#exec-health-score").text(g.score_pct+"%");let p=g.segments||[],f=0;p.forEach(y=>{y.key==="on_time"?($("#donut-segment-ontime").attr("stroke-dasharray",`${y.pct}, 100`).attr("stroke-dashoffset",f),$("#legend-ontime-val").text(`${y.count} \u0111\u01A1n (${y.pct}%)`)):y.key==="at_risk"?($("#donut-segment-atrisk").attr("stroke-dasharray",`${y.pct}, 100`).attr("stroke-dashoffset",-f),$("#legend-atrisk-val").text(`${y.count} \u0111\u01A1n (${y.pct}%)`)):y.key==="critical"&&($("#donut-segment-critical").attr("stroke-dasharray",`${y.pct}, 100`).attr("stroke-dashoffset",-f),$("#legend-critical-val").text(`${y.count} \u0111\u01A1n (${y.pct}%)`)),f+=y.pct})}if(e.cost_breakdown){let g=e.cost_breakdown,p=$("#exec-cost-breakdown-list").closest(".exec-card").find(".exec-card-header .exec-badge");if(p.length){let f=Number((m=g.savings_amount)!=null?m:(g.total_estimated||0)-(g.total_actual||0)),y=f<0;p.attr("class","exec-badge "+(y?"exec-badge-amber":"exec-badge-success")).text(y?`V\u01B0\u1EE3t +$${Math.abs(f).toLocaleString("en-US")}`:`Ti\u1EBFt ki\u1EC7m +$${f.toLocaleString("en-US")}`)}}if(e.cost_breakdown&&e.cost_breakdown.categories){let g=e.cost_breakdown.categories.map(p=>{let f=p.variance_pct>0?"+":"",y=p.variance_pct<=0?"bg-emerald":"bg-amber";return`
                    <div class="cost-bar-item">
                        <div class="cost-bar-header">
                            <span class="cost-bar-name">${p.name}</span>
                            <div class="cost-bar-figures">
                                <span class="cost-bar-amount">$${Number(p.amount).toLocaleString()}</span>
                                <span class="exec-badge ${p.variance_pct<=0?"exec-badge-success":"exec-badge-amber"}">${f}${p.variance_pct}%</span>
                            </div>
                        </div>
                        <div class="cost-bar-progress">
                            <div class="cost-bar-fill ${y}" style="width: ${p.pct_of_total}%;"></div>
                        </div>
                    </div>
                `}).join("");$("#exec-cost-breakdown-list").html(g)}if(e.corridors&&e.corridors.length>0){let g=e.corridors.map(p=>{let f=p.mode==="Air"?"fa-plane":"fa-ship",y=p.health_level==="warning"?"exec-badge-amber":"exec-badge-success";return`
                    <div class="corridor-item">
                        <div class="corridor-main">
                            <div class="corridor-mode-icon">
                                <i class="fa ${f}"></i>
                            </div>
                            <div>
                                <span class="corridor-name">${p.route}</span>
                                <span class="corridor-meta">${p.active_voyages} chuy\u1EBFn \u0111ang ch\u1EA1y \u2022 Th\u1EDDi gian: ${p.avg_transit}</span>
                            </div>
                        </div>
                        <div class="corridor-status">
                            <span class="exec-badge ${y}">${p.status}</span>
                        </div>
                    </div>
                `}).join("");$("#exec-corridors-container").html(g)}if(e.action_alerts&&e.action_alerts.length>0){let g=e.action_alerts.map(p=>{let f=p.severity==="critical",y=f?"alert-critical":"alert-warning",C=f?"text-coral":"text-amber",I=f?"fa-exclamation-circle":"fa-exclamation-triangle",w=f?"btn-primary":"btn-default";return`
                    <div class="exec-alert-card ${y}">
                        <div class="exec-alert-top">
                            <span class="exec-alert-title">
                                <i class="fa ${I} ${C}"></i>
                                ${p.title}
                            </span>
                            <span class="exec-badge ${f?"exec-badge-amber":"exec-badge-info"}">${p.badge_label}</span>
                        </div>
                        <p class="exec-alert-desc">${p.description}</p>
                        <div class="exec-alert-footer">
                            <span class="exec-alert-tags">H\u1ED3 s\u01A1: <strong>${p.case_id}</strong> (${p.shipment_id})</span>
                            <button class="btn btn-xs ${w} exec-action-btn" data-case="${p.case_id}">
                                ${p.action_text} &rarr;
                            </button>
                        </div>
                    </div>
                `}).join("");$("#exec-alerts-container").html(g)}}};function re(b){(b&&b.shipment_tracking_hub&&b.shipment_tracking_hub.page?$(b.shipment_tracking_hub.page.body):$(document)).off("click",".logistics-nav-tab").on("click",".logistics-nav-tab",function(t){t.preventDefault();let i=$(this).data("tab"),n=$(this).attr("data-route")||$(this).data("route");if(n){let s=typeof frappe!="undefined"&&frappe.get_route_str?frappe.get_route_str():"";if(s!==n&&s!=="logistics-wizard/"+n){frappe.set_route(n);return}}if(i==="rag-admin"||i==="rag-admin-center"){typeof frappe!="undefined"&&frappe.set_route?frappe.set_route("rag-admin-center"):window.location.href="/app/rag-admin-center";return}i&&b.unifiedHub&&b.unifiedHub.switch_tab(i)})}var V=class{constructor(e,t){this.wrapper=e,this.trackingHub=t,this.currentCaseId="",this.availableCases=[],this.currentData=null,this.bind_events()}init(){let e=this;frappe.call({method:"logistics_wizard.api.get_trade_case_list",callback:function(t){if(t&&t.message&&t.message.length>0){e.availableCases=t.message;let i=t.message.map(s=>`<option value="${s.case_id}">${s.label||s.case_id+" - "+s.party}</option>`).join("");e.$el("#tc-case-selector").html(i),e.currentCaseId&&t.message.some(s=>s.case_id===e.currentCaseId)||(e.currentCaseId=t.message[0].case_id),e.$el("#tc-case-selector").val(e.currentCaseId),e.load_case(e.currentCaseId)}else e.load_case(e.currentCaseId||"")}})}$root(){return this.wrapper?$(this.wrapper):$(document)}$el(e){return this.wrapper?$(this.wrapper).find(e):$(e)}bind_events(){let e=this,t=this.$root(),i=".lwOverview";t.off("change"+i,"#tc-case-selector").on("change"+i,"#tc-case-selector",function(){let n=$(this).val();n&&e.load_case(n)}),t.off("click"+i,"#tc-btn-refresh-case").on("click"+i,"#tc-btn-refresh-case",function(){let n=$(this);n.find("i").addClass("fa-spin"),e.load_case(e.currentCaseId),setTimeout(()=>{n.find("i").removeClass("fa-spin")},600)}),t.off("click"+i,"#tc-btn-refresh").on("click"+i,"#tc-btn-refresh",function(){let n=$(this);n.find("i").addClass("fa-spin"),e.load_case(e.currentCaseId),setTimeout(()=>{n.find("i").removeClass("fa-spin")},600)}),t.off("click"+i,"#tc-btn-edit-case").on("click"+i,"#tc-btn-edit-case",function(){e.currentData&&e.currentData.case_id&&frappe.set_route("Form","Trade Case",e.currentData.case_id)}),t.off("click"+i,"#tc-btn-goto-shipment, #tc-drill-down-shipment").on("click"+i,"#tc-btn-goto-shipment, #tc-drill-down-shipment",function(){let n=null;e.currentData&&e.currentData.shipment_summary&&(n=e.currentData.shipment_summary.shipment_id),typeof frappe!="undefined"&&frappe.set_route?(frappe.route_options={shipment:n,tab:"tracking"},frappe.set_route("shipment-tracking-hub")):e.unifiedHub?e.unifiedHub.switch_tab("tracking",{shipment_id:n}):e.wrapper&&e.wrapper.switch_to_tab&&e.wrapper.switch_to_tab("shipment-tracking-hub",n)}),t.off("click"+i,"#tc-btn-close-case").on("click"+i,"#tc-btn-close-case",function(){e.attempt_close_case()}),t.off("click"+i,"#btn-upload-doc").on("click"+i,"#btn-upload-doc",function(){let n=e.currentData&&e.currentData.case_id||e.currentCaseId;frappe.prompt([{fieldname:"document_code",fieldtype:"Select",label:"Lo\u1EA1i ch\u1EE9ng t\u1EEB (Document Code)",options:`DOC-CI
DOC-PL
DOC-BL
DOC-AWB
DOC-CO
DOC-INS
DOC-DO
DOC-CUS-IMP
DOC-CUS-EXP
DOC-LIC`,default:"DOC-CO",reqd:1},{fieldname:"file_url",fieldtype:"Attach",label:"T\u1EC7p \u0111\xEDnh k\xE8m (File)",reqd:1},{fieldname:"document_number",fieldtype:"Data",label:"S\u1ED1 ch\u1EE9ng t\u1EEB"},{fieldname:"expiry_date",fieldtype:"Date",label:"Ng\xE0y h\u1EBFt h\u1EA1n (n\u1EBFu c\xF3)"},{fieldname:"change_notes",fieldtype:"Data",label:"Ghi ch\xFA phi\xEAn b\u1EA3n",default:"Uploaded from Trade Case Overview"}],function(s){frappe.call({method:"logistics_wizard.document_engine.api.upload_trade_document_version",args:{case_id:n,document_code:s.document_code,file_url:s.file_url,document_number:s.document_number,expiry_date:s.expiry_date,change_notes:s.change_notes},callback:function(a){let l=a.message||{};l.success?(frappe.show_alert({message:__(`\u0110\xE3 t\u1EA3i l\xEAn ${l.document_code} (v${l.current_version}) \u2014 Tr\u1EA1ng th\xE1i: ${l.status}`),indicator:"green"}),e.load_case(n)):frappe.msgprint({title:__("L\u1ED7i t\u1EA3i ch\u1EE9ng t\u1EEB"),message:l.error||"Kh\xF4ng th\u1EC3 l\u01B0u ch\u1EE9ng t\u1EEB.",indicator:"red"})}})},__("T\u1EA3i l\xEAn Ch\u1EE9ng t\u1EEB Xu\u1EA5t Nh\u1EADp Kh\u1EA9u"),__("L\u01B0u ch\u1EE9ng t\u1EEB"))}),t.off("click"+i,"#btn-update-customs").on("click"+i,"#btn-update-customs",function(){let n=e.currentData&&e.currentData.case_id||e.currentCaseId,s=e.currentData&&e.currentData.customs_readiness&&e.currentData.customs_readiness.declaration_name||"";if(!s){frappe.prompt([{fieldname:"customs_office_code",fieldtype:"Data",label:"M\xE3 Chi c\u1EE5c H\u1EA3i quan (VD: 02CI, 03CC)",default:"02CI"},{fieldname:"co_form",fieldtype:"Select",label:"M\u1EABu C/O \u01B0u \u0111\xE3i",options:`None
Form E (ACFTA)
Form D (ATIGA)
EUR.1 (EVFTA)
CPTPP
Form B (Non-Preferential)`,default:"None"},{fieldname:"item_name",fieldtype:"Data",label:"T\xEAn m\u1EB7t h\xE0ng ch\xEDnh",reqd:1},{fieldname:"qty",fieldtype:"Float",label:"S\u1ED1 l\u01B0\u1EE3ng",default:1,reqd:1},{fieldname:"unit_price",fieldtype:"Currency",label:"\u0110\u01A1n gi\xE1 khai b\xE1o",default:100,reqd:1},{fieldname:"suggested_hs_code",fieldtype:"Data",label:"M\xE3 HS \u0111\u1EC1 xu\u1EA5t (8 ch\u1EEF s\u1ED1)"}],function(a){frappe.call({method:"logistics_wizard.customs_engine.api.create_customs_declaration",args:{case_id:n,customs_office_code:a.customs_office_code,co_form:a.co_form,items:JSON.stringify([{item_name:a.item_name,qty:a.qty,unit_price:a.unit_price,suggested_hs_code:a.suggested_hs_code||"",hs_approval_status:a.suggested_hs_code?"Proposed":"Pending",vat_rate:10}])},callback:function(l){let c=l.message||{};c.success?(frappe.show_alert({message:__(`\u0110\xE3 l\u1EADp t\u1EDD khai H\u1EA3i quan ${c.name}`),indicator:"green"}),e.load_case(n)):frappe.msgprint({title:__("L\u1ED7i l\u1EADp t\u1EDD khai"),message:c.error||"Kh\xF4ng th\u1EC3 t\u1EA1o t\u1EDD khai.",indicator:"red"})}})},__("Kh\u1EDFi t\u1EA1o T\u1EDD khai H\u1EA3i quan"),__("T\u1EA1o t\u1EDD khai"));return}frappe.prompt([{fieldname:"action_mode",fieldtype:"Select",label:"Nghi\u1EC7p v\u1EE5 H\u1EA3i quan c\u1EA7n th\u1EF1c hi\u1EC7n",options:`C\u1EADp nh\u1EADt tr\u1EA1ng th\xE1i t\u1EDD khai
G\u1EE3i \xFD m\xE3 HS b\u1EB1ng AI/RAG
Ph\xEA duy\u1EC7t / T\u1EEB ch\u1ED1i HS (Chuy\xEAn vi\xEAn)`,default:"C\u1EADp nh\u1EADt tr\u1EA1ng th\xE1i t\u1EDD khai",reqd:1},{fieldname:"target_status",fieldtype:"Select",label:"Chuy\u1EC3n tr\u1EA1ng th\xE1i quy tr\xECnh",options:`Ready
Declared
Processing
Cleared
Rejected
Preparing`,default:"Ready",depends_on:'eval:doc.action_mode=="C\u1EADp nh\u1EADt tr\u1EA1ng th\xE1i t\u1EDD khai"'},{fieldname:"declaration_no",fieldtype:"Data",label:"S\u1ED1 t\u1EDD khai VNACCS/VCIS",default:e.currentData.customs_readiness&&e.currentData.customs_readiness.declaration_no||"",depends_on:'eval:doc.action_mode=="C\u1EADp nh\u1EADt tr\u1EA1ng th\xE1i t\u1EDD khai"'},{fieldname:"customs_lane",fieldtype:"Select",label:"Ph\xE2n lu\u1ED3ng H\u1EA3i quan",options:`Not Declared
Green
Yellow
Red`,default:e.currentData.customs_readiness&&e.currentData.customs_readiness.channel||"Green",depends_on:'eval:doc.action_mode=="C\u1EADp nh\u1EADt tr\u1EA1ng th\xE1i t\u1EDD khai"'},{fieldname:"rejection_reason",fieldtype:"Small Text",label:"L\xFD do t\u1EEB ch\u1ED1i / Ghi ch\xFA (n\u1EBFu Rejected)",depends_on:'eval:doc.action_mode=="C\u1EADp nh\u1EADt tr\u1EA1ng th\xE1i t\u1EDD khai"'},{fieldname:"item_idx",fieldtype:"Int",label:"S\u1ED1 th\u1EE9 t\u1EF1 d\xF2ng h\xE0ng (1-based)",default:1,depends_on:'eval:doc.action_mode!="C\u1EADp nh\u1EADt tr\u1EA1ng th\xE1i t\u1EDD khai"'},{fieldname:"item_description",fieldtype:"Small Text",label:"M\xF4 t\u1EA3 k\u1EF9 thu\u1EADt h\xE0ng h\xF3a (AI/RAG)",depends_on:'eval:doc.action_mode=="G\u1EE3i \xFD m\xE3 HS b\u1EB1ng AI/RAG"'},{fieldname:"use_llm",fieldtype:"Check",label:"K\u1EBFt h\u1EE3p LLM gi\u1EA3i tr\xECnh GIR",default:0,depends_on:'eval:doc.action_mode=="G\u1EE3i \xFD m\xE3 HS b\u1EB1ng AI/RAG"'},{fieldname:"approval_action",fieldtype:"Select",label:"Quy\u1EBFt \u0111\u1ECBnh Chuy\xEAn vi\xEAn",options:`approve
reject`,default:"approve",depends_on:'eval:doc.action_mode=="Ph\xEA duy\u1EC7t / T\u1EEB ch\u1ED1i HS (Chuy\xEAn vi\xEAn)"'},{fieldname:"approved_hs_code",fieldtype:"Data",label:"M\xE3 HS ph\xEA duy\u1EC7t (\u0111\u1EC3 tr\u1ED1ng = x\xE1c nh\u1EADn m\xE3 \u0111\u1EC1 xu\u1EA5t)",depends_on:'eval:doc.action_mode=="Ph\xEA duy\u1EC7t / T\u1EEB ch\u1ED1i HS (Chuy\xEAn vi\xEAn)"'},{fieldname:"approval_notes",fieldtype:"Small Text",label:"Ghi ch\xFA th\u1EA9m \u0111\u1ECBnh chuy\xEAn vi\xEAn",default:"\u0110\xE3 \u0111\u1ED1i chi\u1EBFu bi\u1EC3u thu\u1EBF TT31/2022/TT-BTC.",depends_on:'eval:doc.action_mode=="Ph\xEA duy\u1EC7t / T\u1EEB ch\u1ED1i HS (Chuy\xEAn vi\xEAn)"'}],function(a){if(a.action_mode==="G\u1EE3i \xFD m\xE3 HS b\u1EB1ng AI/RAG"){frappe.call({method:"logistics_wizard.customs_engine.api.suggest_hs_code_with_rag",args:{declaration_name:s,item_idx:a.item_idx||1,item_description:a.item_description||void 0,auto_propose:1,use_llm:a.use_llm?1:0},freeze:!0,freeze_message:__("\u0110ang tra c\u1EE9u AI/RAG & bi\u1EC3u thu\u1EBF HS..."),callback:function(l){let c=l.message||{};if(c.success&&c.primary_recommendation){let o=c.primary_recommendation;frappe.msgprint({title:__(`AI/RAG \u0110\u1EC1 xu\u1EA5t HS: ${o.hs_code} (${o.confidence_score}%)`),indicator:"blue",message:`<p><b>M\xF4 t\u1EA3:</b> ${frappe.utils.escape_html(o.description||"")}</p><p><b>C\u0103n c\u1EE9 ph\xE1p l\xFD:</b> ${frappe.utils.escape_html(o.legal_basis||"")}</p><p style="color:#b45309;"><b>L\u01B0u \xFD ki\u1EC3m so\xE1t:</b> Tr\u1EA1ng th\xE1i \u0111\xE3 l\u01B0u l\xE0 <b>Proposed</b>. Chuy\xEAn vi\xEAn H\u1EA3i quan c\u1EA7n b\u1EA5m <b>Ph\xEA duy\u1EC7t HS</b> tr\u01B0\u1EDBc khi truy\u1EC1n t\u1EDD khai.</p>`}),e.load_case(n)}else frappe.msgprint({title:__("K\u1EBFt qu\u1EA3 AI/RAG"),message:c.error||c.message||"Kh\xF4ng t\xECm th\u1EA5y m\xE3 HS ph\xF9 h\u1EE3p.",indicator:"orange"})}});return}if(a.action_mode==="Ph\xEA duy\u1EC7t / T\u1EEB ch\u1ED1i HS (Chuy\xEAn vi\xEAn)"){frappe.call({method:"logistics_wizard.customs_engine.api.approve_hs_code",args:{declaration_name:s,item_idx:a.item_idx||1,action:a.approval_action||"approve",approved_hs_code:a.approved_hs_code||void 0,notes:a.approval_notes||void 0},callback:function(l){let c=l.message||{};c.success?(frappe.show_alert({message:__(`\u0110\xE3 c\u1EADp nh\u1EADt th\u1EA9m \u0111\u1ECBnh HS d\xF2ng #${c.item_idx}: ${c.hs_approval_status} (${c.approved_hs_code||"N/A"})`),indicator:"green"}),e.load_case(n)):frappe.msgprint({title:__("L\u1ED7i ph\xEA duy\u1EC7t HS"),message:c.error||"Kh\xF4ng th\u1EC3 ph\xEA duy\u1EC7t HS.",indicator:"red"})}});return}frappe.call({method:"logistics_wizard.customs_engine.api.advance_customs_workflow",args:{declaration_name:s,target_status:a.target_status,declaration_no:a.declaration_no||void 0,customs_lane:a.customs_lane,rejection_reason:a.rejection_reason||void 0},callback:function(l){let c=l.message||{};c.success?(frappe.show_alert({message:__(`\u0110\xE3 c\u1EADp nh\u1EADt ${s} \u2192 ${c.workflow_status} (${c.customs_lane})`),indicator:"green"}),e.load_case(n)):frappe.msgprint({title:__("Ch\u1EB7n c\u1EADp nh\u1EADt H\u1EA3i quan"),message:c.error||"Kh\xF4ng th\u1EC3 chuy\u1EC3n tr\u1EA1ng th\xE1i t\u1EDD khai.",indicator:"red"})}})},__(`Thao t\xE1c H\u1EA3i quan & AI/RAG \u2014 ${s}`),__("Th\u1EF1c hi\u1EC7n"))}),t.off("click"+i,"#btn-add-cost").on("click"+i,"#btn-add-cost",function(){let n=e.currentData&&e.currentData.case_id||e.currentCaseId;frappe.prompt([{fieldname:"cost_type",fieldtype:"Select",label:"Lo\u1EA1i chi ph\xED (Cost Type)",options:`Freight
Insurance
Duty
Tax
Port
Handling
Storage
Demurrage/Detention
Trucking
Broker Fee
Other`,default:"Freight",reqd:1},{fieldname:"cost_description",fieldtype:"Data",label:"Di\u1EC5n gi\u1EA3i chi ph\xED",reqd:1},{fieldname:"invoice_number",fieldtype:"Data",label:"S\u1ED1 h\xF3a \u0111\u01A1n"},{fieldname:"estimated_cost",fieldtype:"Currency",label:"Chi ph\xED d\u1EF1 to\xE1n (Estimated)",default:0},{fieldname:"actual_cost",fieldtype:"Currency",label:"Chi ph\xED th\u1EF1c t\u1EBF (Actual)",default:0,reqd:1},{fieldname:"status",fieldtype:"Select",label:"Tr\u1EA1ng th\xE1i \u0111\u1ED1i so\xE1t",options:`Draft
Verified`,default:"Verified"}],function(s){frappe.call({method:"logistics_wizard.costing_engine.api.add_cost_item_to_case",args:{case_id:n,cost_type:s.cost_type,cost_description:s.cost_description,invoice_number:s.invoice_number,estimated_cost:s.estimated_cost,actual_cost:s.actual_cost,status:s.status},callback:function(a){let l=a.message||{};l.success?(frappe.show_alert({message:__(`\u0110\xE3 ghi nh\u1EADn chi ph\xED v\xE0o ${l.cost_sheet_name}`),indicator:"green"}),e.load_case(n)):frappe.msgprint({title:__("L\u1ED7i ghi nh\u1EADn chi ph\xED"),message:l.error||"Kh\xF4ng th\u1EC3 l\u01B0u d\xF2ng chi ph\xED.",indicator:"red"})}})},__("Ghi nh\u1EADn H\xF3a \u0111\u01A1n Chi ph\xED (Trade Cost)"),__("L\u01B0u chi ph\xED"))}),t.off("click"+i,"#btn-create-exception").on("click"+i,"#btn-create-exception",function(){let n=e.currentData&&e.currentData.case_id||e.currentCaseId;frappe.prompt([{fieldname:"exception_type",fieldtype:"Select",label:"Lo\u1EA1i s\u1EF1 c\u1ED1",options:`ETA Delay
Missing Document
Customs Hold
Customs Overdue
Cost Variance
Demurrage/Detention Risk
Warehouse Discrepancy
Warehouse Not Ready
Stale Tracking`,default:"ETA Delay",reqd:1},{fieldname:"severity",fieldtype:"Select",label:"M\u1EE9c \u0111\u1ED9 nghi\xEAm tr\u1ECDng",options:`Info
Warning
High
Critical`,default:"High",reqd:1},{fieldname:"department",fieldtype:"Select",label:"Ph\xF2ng ban ph\u1EE5 tr\xE1ch",options:`Logistics
Purchasing
Customs
Accounting
Warehouse
Sales`,default:"Logistics"},{fieldname:"title",fieldtype:"Data",label:"Ti\xEAu \u0111\u1EC1 s\u1EF1 c\u1ED1",reqd:1},{fieldname:"description",fieldtype:"Small Text",label:"M\xF4 t\u1EA3 chi ti\u1EBFt",reqd:1},{fieldname:"due_date",fieldtype:"Date",label:"H\u1EA1n x\u1EED l\xFD",default:frappe.datetime.nowdate()}],function(s){frappe.call({method:"logistics_wizard.exception_engine.api.raise_exception_from_rule",args:{case_id:n,rule_code:"",exception_type:s.exception_type,severity:s.severity,title:s.title,description:s.description,department:s.department,source_module:"Manual",due_date:s.due_date},callback:function(a){let l=a.message||{};l.success?(frappe.show_alert({message:__(`\u0110\xE3 khai b\xE1o s\u1EF1 c\u1ED1 ${l.name}`),indicator:"orange"}),e.load_case(n)):frappe.msgprint({title:__("L\u1ED7i t\u1EA1o s\u1EF1 c\u1ED1"),message:l.error||"Kh\xF4ng th\u1EC3 l\u01B0u s\u1EF1 c\u1ED1.",indicator:"red"})}})},__("Khai b\xE1o S\u1EF1 c\u1ED1 V\u1EADn h\xE0nh M\u1EDBi"),__("T\u1EA1o s\u1EF1 c\u1ED1"))}),t.off("click"+i,"#btn-add-action").on("click"+i,"#btn-add-action",function(){let n=e.currentData&&e.currentData.case_id||e.currentCaseId;frappe.prompt([{fieldname:"action",fieldtype:"Data",label:"N\u1ED9i dung h\xE0nh \u0111\u1ED9ng",reqd:1},{fieldname:"department",fieldtype:"Select",label:"Ph\xF2ng ban",options:`Logistics
Customs
Purchasing
Accounting
Warehouse
Sales`,default:"Logistics"},{fieldname:"owner_name",fieldtype:"Data",label:"Ng\u01B0\u1EDDi ph\u1EE5 tr\xE1ch",default:frappe.session&&frappe.session.user||"Administrator"},{fieldname:"priority",fieldtype:"Select",label:"\u01AFu ti\xEAn",options:`Low
Medium
High
Urgent`,default:"Medium"},{fieldname:"due_date",fieldtype:"Date",label:"H\u1EA1n x\u1EED l\xFD",default:frappe.datetime.nowdate()}],function(s){frappe.call({method:"logistics_wizard.exception_engine.api.create_action_item",args:{case_id:n,action_title:s.action,department:s.department,owner_name:s.owner_name,priority:s.priority,due_date:s.due_date},callback:function(a){let l=a.message||{};l.success?(frappe.show_alert({message:__(`\u0110\xE3 th\xEAm \u0111\u1EA7u vi\u1EC7c ${l.name}: ${s.action}`),indicator:"green"}),e.load_case(n)):frappe.msgprint({title:__("L\u1ED7i th\xEAm \u0111\u1EA7u vi\u1EC7c"),message:l.error||"Kh\xF4ng th\u1EC3 l\u01B0u h\xE0nh \u0111\u1ED9ng.",indicator:"red"})}})},__("Th\xEAm H\xE0nh \u0110\u1ED9ng Ti\u1EBFp Theo"),__("L\u01B0u \u0111\u1EA7u vi\u1EC7c"))})}attempt_close_case(){let e=this,t=this.currentData&&this.currentData.quick_actions?this.currentData.quick_actions:{};if(t.can_close)frappe.confirm(`B\u1EA1n c\xF3 ch\u1EAFc ch\u1EAFn mu\u1ED1n \u0111\xF3ng ho\xE0n t\u1EA5t h\u1ED3 s\u01A1 Trade Case <strong>${e.currentData.case_id}</strong>?`,function(){frappe.call({method:"logistics_wizard.api.close_trade_case",args:{case_id:e.currentData.case_id},callback:function(i){i&&i.message&&i.message.success?(frappe.show_alert({message:i.message.message,indicator:"green"}),e.load_case(e.currentData.case_id)):frappe.msgprint(i.message.message||"L\u1ED7i khi \u0111\xF3ng case.")}})});else{let i=(t.close_reasons||[]).map(n=>`<li style="margin-bottom: 4px; color: #b91c1c;">${n}</li>`).join("");frappe.msgprint({title:__("\u26D4 KH\xD4NG TH\u1EC2 \u0110\xD3NG H\u1ED2 S\u01A0 (STAGE GATE CH\u1EB6N)"),message:`
                    <div style="font-size: 13px;">
                        <p>H\u1ED3 s\u01A1 <strong>${e.currentData.case_id}</strong> ch\u01B0a th\u1ECFa m\xE3n c\xE1c ti\xEAu ch\xED ch\u1ED1t ch\u1EB7n \u0111\u1EC3 \u0111\xF3ng case:</p>
                        <ul style="padding-left: 18px; margin: 10px 0;">
                            ${i}
                        </ul>
                        <p style="color: #64748b; font-style: italic;">Vui l\xF2ng ho\xE0n t\u1EA5t b\xE0n giao h\xE0ng, th\xF4ng quan, ch\u1ED1t chi ph\xED v\xE0 gi\u1EA3i quy\u1EBFt tri\u1EC7t \u0111\u1EC3 c\xE1c s\u1EF1 c\u1ED1 tr\u01B0\u1EDBc khi \u0111\xF3ng h\u1ED3 s\u01A1!</p>
                    </div>
                `,indicator:"red"})}}load_case(e){let t=this;this.currentCaseId=e||this.currentCaseId||"",$("#tc-current-case-badge").text(this.currentCaseId||"--"),this.currentCaseId&&$("#tc-case-selector").val()!==this.currentCaseId&&$("#tc-case-selector").val(this.currentCaseId),frappe.call({method:"logistics_wizard.api.get_trade_case_overview_data",args:{case_id:this.currentCaseId||void 0},callback:function(i){if(i&&i.message){let n=i.message.header&&i.message.header.case_id||i.message.case_id||t.currentCaseId;n&&(t.currentCaseId=n,$("#tc-current-case-badge").text(n),$("#tc-case-selector").val(n)),t.currentData=i.message,t.render(i.message)}}})}render(e){if(!e)return;this.currentData=e;let t=e.header||{};$("#tc-id-text, #tc-header-id").text(t.case_id||"--"),$("#tc-status-badge, #tc-header-status").text(t.status?t.status.toUpperCase():"ACTIVE");let i=(t.health||"Attention").toLowerCase(),n=i==="healthy"?"badge-success":i==="critical"?"badge-danger":"badge-warning";if($("#tc-health-badge, #tc-header-health").attr("class",`tc-badge-health ${i} ${n}`).text(`Health: ${(t.health||"Attention").toUpperCase()}`),$("#tc-priority-badge, #tc-header-priority").text(`${t.priority||"Normal"} Priority`),$("#tc-party-text, #tc-meta-party").text(`${t.trade_type||"Import"} Case \u2014 ${t.supplier||t.customer||"N/A"}`),$("#tc-docref-text, #tc-meta-po").html(`<a href="${t.purchase_order?"/app/purchase-order/"+t.purchase_order:"#"}" class="tc-link">${t.purchase_order||t.sales_order||"N/A"}</a>`),$("#tc-mode-incoterm, #tc-meta-mode-incoterm").text(`${t.mode||"Ocean"} \u2022 ${t.incoterm||"FOB"}`),$("#tc-route-text, #tc-meta-route").text(`${t.origin||"N/A"} \u2794 ${t.destination||"N/A"}`),$("#tc-owner-text, #tc-meta-owner").text(`${t.owner||"Nguyen Van A"} (${t.department||"Logistics"})`),$("#tc-expected-close, #tc-meta-expected-close").text(t.expected_close||"N/A"),e.lifecycle){let s=e.lifecycle;$("#tc-current-stage-callout, #tc-lifecycle-current-label").html(`Giai \u0111o\u1EA1n hi\u1EC7n t\u1EA1i: <strong>${s.current_stage||"IN TRANSIT"}</strong>`);let a=$("#tc-lifecycle-stepper");a.empty(),(s.stages||[]).forEach((c,o)=>{let r=c.status,h=`
                    <div class="tc-step-item ${r}">
                        <div class="tc-step-circle">${r==="completed"?"\u2713":r==="current"?"\u25CF":"\u25CB"}</div>
                        <div class="tc-step-label">${c.label}</div>
                    </div>
                `;a.append(h)}),s.previous_milestone&&($("#tc-prev-ms-title, #tc-ms-prev-title").text(s.previous_milestone.title),$("#tc-prev-ms-date, #tc-ms-prev-date").text(s.previous_milestone.date)),s.next_milestone&&($("#tc-next-ms-title, #tc-ms-next-title").text(s.next_milestone.title),$("#tc-next-ms-date, #tc-ms-next-date").text(s.next_milestone.eta))}if(e.overall_health&&e.overall_health.cards){let s=$("#tc-health-grid");s.empty(),e.overall_health.cards.forEach(a=>{let l=`
                    <div class="tc-health-card ${a.class||"neutral"}">
                        <div class="tc-hc-label">${a.label}</div>
                        <div class="tc-hc-val">${a.value}</div>
                        <div class="tc-hc-sub">${a.sub}</div>
                    </div>
                `;s.append(l)})}if(e.shipment_summary){let s=e.shipment_summary,a=s.total_shipments>1?`<div style="margin-top: 8px; font-size: 11px; color: #64748b; font-weight: 600;">T\u1ED5ng s\u1ED1: <strong>${s.total_shipments} Shipments</strong> (${s.shipment_counts.in_transit} \u0110ang \u0111i, ${s.shipment_counts.delivered} \u0110\xE3 \u0111\u1EBFn)</div>`:"",l=`
                <table class="tc-kv-table">
                    <tr><td class="tc-kv-key">M\xE3 v\u1EADn \u0111\u01A1n (Shipment ID):</td><td class="tc-kv-val font-weight-bold text-primary">${s.shipment_id||"N/A"}</td></tr>
                    <tr><td class="tc-kv-key">H\xE3ng v\u1EADn t\u1EA3i (Carrier):</td><td class="tc-kv-val">${s.carrier||"N/A"}</td></tr>
                    <tr><td class="tc-kv-key">T\xEAn ph\u01B0\u01A1ng ti\u1EC7n (Vessel/Flight):</td><td class="tc-kv-val">${s.vessel||"N/A"}</td></tr>
                    <tr><td class="tc-kv-key">S\u1ED1 l\u01B0\u1EE3ng Container:</td><td class="tc-kv-val">${s.container_count||1} Containers</td></tr>
                    <tr><td class="tc-kv-key">C\u1EA3ng xu\u1EA5t (POL):</td><td class="tc-kv-val">${s.pol||"N/A"}</td></tr>
                    <tr><td class="tc-kv-key">C\u1EA3ng nh\u1EADp (POD):</td><td class="tc-kv-val">${s.pod||"N/A"}</td></tr>
                    <tr><td class="tc-kv-key">Ng\xE0y kh\u1EDFi h\xE0nh (ATD):</td><td class="tc-kv-val">${s.atd||"N/A"}</td></tr>
                    <tr><td class="tc-kv-key">L\u1ECBch d\u1EF1 ki\u1EBFn ban \u0111\u1EA7u (Original ETA):</td><td class="tc-kv-val">${s.original_eta||"N/A"}</td></tr>
                    <tr><td class="tc-kv-key">ETA hi\u1EC7n t\u1EA1i:</td><td class="tc-kv-val text-primary font-weight-bold">${s.current_eta||"N/A"}</td></tr>
                    <tr><td class="tc-kv-key">\u0110\u1ED9 tr\u1EC5 h\xE0nh tr\xECnh (Delay):</td><td class="tc-kv-val ${s.delay_days>0?"text-danger":"text-success"} font-weight-bold">${s.delay_days>0?"+"+s.delay_days+" ng\xE0y (Delay)":"\u0110\xFAng h\u1EA1n (On-time)"}</td></tr>
                </table>
                ${a}
            `;$("#tc-shipment-summary-body, #tc-shipment-body").html(l)}if(e.document_readiness){let s=e.document_readiness;$("#tc-doc-readiness-badge, #tc-docs-pct-badge").text(`${s.ready_count} / ${s.total_count} S\u1EB5n s\xE0ng (${s.percentage}%)`);let a="";s.missing_urgent&&s.missing_urgent.length>0&&(a=s.missing_urgent.map(c=>`
                    <div class="tc-urgent-doc-alert">
                        <strong>\u26A0 Thi\u1EBFu kh\u1EA9n c\u1EA5p: ${c.name}</strong><br>
                        <span style="font-size: 11px;">H\u1EA1n ch\xF3t: ${c.deadline} \u2022 ${c.note}</span>
                    </div>
                `).join(""));let l=(s.categories||[]).map(c=>`
                <div class="tc-doc-cat-box">
                    <span>${c.name}</span>
                    <span class="${c.status==="completed"?"text-success":"text-warning"} font-weight-bold">
                        ${c.ready}/${c.total} ${c.status==="completed"?"\u2713":"\u26A0"}
                    </span>
                </div>
            `).join("");$("#tc-doc-readiness-body, #tc-docs-body").html(`
                ${a}
                <div class="progress" style="height: 10px; margin-bottom: 12px; border-radius: 5px;">
                    <div class="progress-bar ${s.percentage===100?"bg-success":"bg-warning"}" style="width: ${s.percentage}%;"></div>
                </div>
                <div class="tc-doc-cat-grid">
                    ${l}
                </div>
                <div style="margin-top: 14px; text-align: right;">
                    <button class="btn btn-xs btn-default" id="tc-btn-view-docs"><i class="fa fa-folder-open-o"></i> Qu\u1EA3n l\xFD H\u1ED3 s\u01A1 Chi ti\u1EBFt</button>
                </div>
            `)}if(e.customs_readiness){let s=e.customs_readiness;$("#tc-customs-badge, #tc-customs-status-badge").text(`${s.status} (${s.readiness_pct}%)`),$("#tc-customs-body").html(`
                <table class="tc-kv-table">
                    <tr><td class="tc-kv-key">M\xE3 ph\xE2n lo\u1EA1i HS:</td><td class="tc-kv-val font-weight-bold">${s.hs_classification}</td></tr>
                    <tr><td class="tc-kv-key">Tr\u1EA1ng th\xE1i ph\xEA duy\u1EC7t HS:</td><td class="tc-kv-val text-success">\u2713 ${s.hs_approval_status}</td></tr>
                    <tr><td class="tc-kv-key">X\xE1c th\u1EF1c Xu\u1EA5t x\u1EE9 (Origin):</td><td class="tc-kv-val text-success">${s.origin_verified?"\u2713 \u0110\xE3 x\xE1c th\u1EF1c":"Ch\u01B0a x\xE1c th\u1EF1c"}</td></tr>
                    <tr><td class="tc-kv-key">Tr\u1ECB gi\xE1 H\u1EA3i quan (Value):</td><td class="tc-kv-val text-success">${s.customs_value_verified?"\u2713 \u0110\xE3 x\xE1c th\u1EF1c":"Ch\u01B0a x\xE1c th\u1EF1c"}</td></tr>
                    <tr><td class="tc-kv-key">T\u1EDD khai H\u1EA3i quan (Declaration):</td><td class="tc-kv-val text-warning font-weight-bold">${s.declaration_status}</td></tr>
                    <tr><td class="tc-kv-key">Gi\u1EA5y ph\xE9p chuy\xEAn ng\xE0nh:</td><td class="tc-kv-val">${s.license}</td></tr>
                    <tr><td class="tc-kv-key">Ki\u1EC3m tra chuy\xEAn ng\xE0nh:</td><td class="tc-kv-val">${s.inspection}</td></tr>
                    <tr><td class="tc-kv-key">T\xECnh tr\u1EA1ng Th\xF4ng quan:</td><td class="tc-kv-val ${s.clearance_status==="CLEARED"?"text-success font-weight-bold":"text-danger font-weight-bold"}">${s.clearance_status}</td></tr>
                </table>
            `)}if(e.cost_summary){let s=e.cost_summary,a=e.header&&String(e.header.trade_type||"").toLowerCase()==="export",l=a?"Tr\u1ECB gi\xE1 L\xF4 xu\u1EA5t (SO/SI)":"Tr\u1ECB gi\xE1 H\xE0ng mua (PO)",c=a?"Chi ph\xED Xu\u1EA5t kh\u1EA9u Th\u1EF1c t\u1EBF":"T\u1ED5ng Chi ph\xED Logistics Th\u1EF1c t\u1EBF",o=s.variance_amount>=0?"+":"",r=s.variance_amount>0?"text-danger":"text-success";$("#tc-cost-status-badge").text(`${s.cost_finalization_status} (${o}${s.variance_pct}%)`);let u=(s.breakdown||[]).map(h=>`
                <tr>
                    <td style="padding: 4px 0; color: #64748b;">${h.label}</td>
                    <td style="padding: 4px 0; text-align: right; font-weight: 600;">$${Number(h.amount||0).toLocaleString()}</td>
                </tr>
            `).join("");$("#tc-cost-body").html(`
                <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8px; margin-bottom: 12px; background: #f8fafc; padding: 10px; border-radius: 6px; border: 1px solid #e2e8f0;">
                    <div>
                        <div style="font-size: 11px; color: #64748b;">${l}</div>
                        <div style="font-size: 14px; font-weight: 800; color: #0f172a;">$${Number(s.purchase_value||0).toLocaleString()}</div>
                    </div>
                    <div>
                        <div style="font-size: 11px; color: #64748b;">D\u1EF1 to\xE1n: $${Number(s.estimated_cost||0).toLocaleString()}</div>
                        <div style="font-size: 14px; font-weight: 800;" class="${r}">
                            $${Number(s.actual_cost||0).toLocaleString()} <span style="font-size: 11px;">(${o}${s.variance_pct}%)</span>
                        </div>
                    </div>
                    <div>
                        <div style="font-size: 11px; color: #64748b;">${a?"Ch\xEAnh l\u1EC7ch D\u1EF1 to\xE1n":"T\u1ED5ng Landed Cost"}</div>
                        <div style="font-size: 14px; font-weight: 800; color: #0f766e;">
                            ${a?o+"$"+Number(s.variance_amount||0).toLocaleString():"$"+Number(s.actual_landed_cost||0).toLocaleString()}
                        </div>
                    </div>
                </div>
                <div style="font-size: 12px; font-weight: 700; color: #0f172a; margin-bottom: 6px;">${c} Theo Nh\xF3m:</div>
                <table style="width: 100%; font-size: 12px; margin-bottom: 12px;">
                    ${u}
                </table>
                <div style="display: flex; justify-content: space-between; font-size: 11px; color: #64748b; border-top: 1px dashed #e2e8f0; padding-top: 8px;">
                    <span>H\xF3a \u0111\u01A1n nh\u1EADn: <strong>${s.invoices_received}/${s.invoices_total}</strong></span>
                    <span>\u0110\xE3 th\u1EA9m \u0111\u1ECBnh: <strong>${s.costs_verified}/${s.invoices_total}</strong></span>
                    <span>\u0110\xE3 ph\xE2n b\u1ED5 LCV: <strong>${s.costs_allocated}/${s.invoices_total}</strong></span>
                </div>
            `)}if(e.warehouse_readiness){let s=e.warehouse_readiness;$("#tc-wh-badge, #tc-warehouse-status-badge").text(s.receiving_status);let a=s.discrepancy_alert?'<div class="tc-urgent-doc-alert">\u26A0 PH\xC1T HI\u1EC6N L\u1EC6CH S\u1ED0 L\u01AF\u1EE2NG / H\u01AF H\u1ECENG H\xC0NG H\xD3A!</div>':"";$("#tc-wh-body, #tc-warehouse-body").html(`
                ${a}
                <table class="tc-kv-table">
                    <tr><td class="tc-kv-key">L\u1ECBch d\u1EF1 ki\u1EBFn nh\u1EADp kho:</td><td class="tc-kv-val font-weight-bold">${s.expected_arrival}</td></tr>
                    <tr><td class="tc-kv-key">\u0110\u1ECBa \u0111i\u1EC3m Kho nh\u1EADn:</td><td class="tc-kv-val">${s.warehouse}</td></tr>
                    <tr><td class="tc-kv-key">Tr\u1EA1ng th\xE1i Ti\u1EBFp nh\u1EADn:</td><td class="tc-kv-val text-warning font-weight-bold">${s.receiving_status}</td></tr>
                    <tr><td class="tc-kv-key">S\u1ED1 l\u01B0\u1EE3ng d\u1EF1 ki\u1EBFn (Expected):</td><td class="tc-kv-val">${s.expected_qty?s.expected_qty.toLocaleString():"N/A"} ki\u1EC7n</td></tr>
                    <tr><td class="tc-kv-key">M\u1EB7t b\u1EB1ng kho d\u1EF1 tr\u1EEF:</td><td class="tc-kv-val text-success">${s.space_reserved?"\u2713 \u0110\xE3 gi\u1EEF ch\u1ED7 s\u1EB5n s\xE0ng":"Ch\u01B0a b\u1ED1 tr\xED"}</td></tr>
                    <tr><td class="tc-kv-key">\u0110\u1ED9i ng\u0169 ti\u1EBFp nh\u1EADn:</td><td class="tc-kv-val">${s.receiving_team}</td></tr>
                </table>
            `)}if(e.open_exceptions){let s=e.open_exceptions;$("#tc-exceptions-badge, #tc-open-exceptions-badge").text(`${s.total_open} Open (${s.overdue} Qu\xE1 h\u1EA1n)`);let a=(s.items||[]).map(l=>{let c=(l.severity||"medium").toLowerCase();return`
                    <div class="tc-exception-item ${c}">
                        <div class="tc-exc-header">
                            <span class="badge ${c==="high"||c==="critical"?"badge-danger":"badge-warning"}">${l.severity}</span>
                            <span style="color: #64748b;">${l.id}</span>
                        </div>
                        <div class="tc-exc-title">${l.title}</div>
                        <div class="tc-exc-meta">
                            <span><i class="fa fa-user"></i> ${l.owner} (${l.department})</span>
                            <span><i class="fa fa-clock-o"></i> H\u1EA1n: ${l.due_date}</span>
                            <span class="font-weight-bold text-primary">${l.status}</span>
                        </div>
                    </div>
                `}).join("");a||(a='<div class="text-center text-success" style="padding: 20px;"><i class="fa fa-check-circle" style="font-size: 24px;"></i><p style="margin-top: 6px; font-weight: 600;">Kh\xF4ng c\xF3 s\u1EF1 c\u1ED1 n\xE0o \u0111ang m\u1EDF.</p></div>'),$("#tc-exceptions-body").html(a)}if(e.upcoming_actions){let s=e.upcoming_actions.map(a=>`
                <div class="tc-action-item">
                    <div class="tc-action-date">${a.date}</div>
                    <div class="tc-action-desc">${a.action}</div>
                    <div class="tc-action-dept"><span class="badge badge-default">${a.department}</span> (${a.owner})</div>
                </div>
            `).join("");$("#tc-actions-body").html(s||'<div class="text-muted">Kh\xF4ng c\xF3 l\u1ECBch h\xE0nh \u0111\u1ED9ng ti\u1EBFp theo.</div>')}if(e.related_erp_documents){let s=e.related_erp_documents.map(a=>`
                <tr>
                    <td style="padding: 6px 0; font-weight: 600; color: #64748b;">${a.doctype}</td>
                    <td style="padding: 6px 0;"><a href="${a.link}" class="tc-link font-weight-bold">${a.name}</a></td>
                    <td style="padding: 6px 0; text-align: right;">
                        <span class="tc-badge-erp ${a.status==="Submitted"||a.status==="Completed"?"submitted":"pending"}">${a.status}</span>
                    </td>
                </tr>
            `).join("");$("#tc-related-erp-body").html(`<table style="width: 100%; font-size: 12px;">${s}</table>`)}if(e.responsibility_matrix){let s=e.responsibility_matrix.map(a=>`
                <tr>
                    <td style="padding: 6px 0; font-weight: 700; color: #0284c7;">${a.role}</td>
                    <td style="padding: 6px 0; font-weight: 600; color: #0f172a;">${a.name}</td>
                    <td style="padding: 6px 0; color: #64748b; font-size: 11px;">${a.department}</td>
                </tr>
            `).join("");$("#tc-responsibility-body").html(`<table style="width: 100%; font-size: 12px;">${s}</table>`)}if(e.activity_timeline){let s=e.activity_timeline.map(a=>`
                <div class="tc-timeline-event">
                    <div class="tc-event-time">${a.time}</div>
                    <div class="tc-event-desc">
                        <strong style="color: #0284c7;">${a.actor}:</strong> ${a.event}
                    </div>
                </div>
            `).join("");$("#tc-activity-body").html(s||'<div class="text-muted">Ch\u01B0a c\xF3 nh\u1EADt k\xFD ho\u1EA1t \u0111\u1ED9ng.</div>')}if(e.quick_actions){let a=(e.quick_actions.close_reasons||[]).map(l=>`<div class="tc-sg-rule">${l}</div>`).join("");$("#tc-stage-gate-body").html(`
                <div class="tc-action-btn-group">
                    <button class="btn btn-default" id="btn-upload-doc"><i class="fa fa-upload"></i> Upload Document</button>
                    <button class="btn btn-default" id="btn-update-customs"><i class="fa fa-check-circle"></i> Update Customs</button>
                    <button class="btn btn-default" id="btn-add-cost"><i class="fa fa-dollar-sign"></i> Add Cost</button>
                    <button class="btn btn-default" id="btn-create-exception"><i class="fa fa-exclamation-triangle"></i> Create Exception</button>
                    <button class="btn btn-default" id="btn-add-action"><i class="fa fa-plus"></i> Add Action</button>
                </div>
                <div class="tc-stage-gate-box">
                    <div class="tc-sg-title">
                        <i class="fa fa-lock"></i> \u0110I\u1EC0U KI\u1EC6N CH\u1ED0T CH\u1EB6N \u0110\xD3NG CASE (STAGE GATE)
                    </div>
                    ${a}
                    <div style="margin-top: 10px; display: flex; justify-content: flex-end;">
                        <button class="btn btn-sm btn-danger font-weight-bold" id="tc-btn-close-case">
                            <i class="fa fa-check-square-o"></i> \u0110\xF3ng Trade Case (Close Case)
                        </button>
                    </div>
                </div>
            `)}}},q=class{constructor(e,t){this.wrapper=e,this.pageName=t||"trade-case-overview",e&&typeof frappe!="undefined"&&frappe.ui&&frappe.ui.make_app_page&&(this.page=frappe.ui.make_app_page({parent:e,title:__("Trade Case Dossier"),single_column:!0}),this.page&&this.page.container&&(this.page.container.removeClass("container").addClass("container-fluid"),this.page.container.css({"max-width":"100%",padding:"0",margin:"0"})),z(e)),this.data=null,this.selectedShipment=null,this.pendingFocusShipment=null,this.currentFilter="all",this.searchTerm="",this.map=null,this.mapLayers={baseLand:null,seaOverlay:null,routePolylines:[],markers:[],vehicleMarker:null,fleetVehicleMarkers:[]},this.debounceTimer=null,e&&this.init()}init(){this.render_skeleton(this.pageName),this.bind_events(),this.init_map(),this.refresh()}render_skeleton(e){let t=window.UNIFIED_LOGISTICS_HUB_HTML||"";if(!t&&frappe.templates){let i=[e,e?e.replace(/-/g,"_"):null,"trade_case_overview","managementlogistic","managementLogistic","shipment_tracking_hub"];for(let n of i)if(n&&frappe.templates[n]){t=frappe.render_template(n,{});break}}this.page&&this.page.body?$(this.page.body).html(t):this.wrapper&&$(this.wrapper).html(t)}bind_events(){let e=this;$("#hub-btn-refresh").on("click",function(){$(this).find("i").addClass("fa-spin"),e.refresh(e.selectedShipment?e.selectedShipment.name:null,()=>{$("#hub-btn-refresh").find("i").removeClass("fa-spin")})}),$("#hub-btn-sync-now").on("click",function(){let t=e.selectedShipment?e.selectedShipment.name:null;e.sync_now(t)}),$(".hub-kpi-card").on("click",function(){let t=$(this).data("filter");$(".hub-kpi-card").removeClass("active"),$(this).addClass("active"),$(".hub-tab-btn").removeClass("active"),$(`.hub-tab-btn[data-tab="${t}"]`).addClass("active"),e.currentFilter=t,e.filter_and_render_table()}),$(".hub-tab-btn").on("click",function(){let t=$(this).data("tab");$(".hub-tab-btn").removeClass("active"),$(this).addClass("active"),$(".hub-kpi-card").removeClass("active"),$(`.hub-kpi-card[data-filter="${t}"]`).addClass("active"),e.currentFilter=t,e.filter_and_render_table()}),$("#hub-search-input").on("input",function(){clearTimeout(e.debounceTimer),e.debounceTimer=setTimeout(()=>{e.searchTerm=($(this).val()||"").trim().toLowerCase(),e.filter_and_render_table()},250)}),$("#hub-map-reset-btn").on("click",function(){e.reset_map_view()})}init_map(){let e=this,t=window.L||window.leaflet;if(!t){console.warn("[TrackingHub] Leaflet is not loaded yet");return}let i=this.wrapper?$(this.wrapper).find("#lw-hub-map"):$("#lw-hub-map");if(!i.length)return;let n=i[0];if(n._leaflet_id){try{if(this.map){this.map.invalidateSize();return}}catch(s){}try{n._leaflet_id=null}catch(s){}}try{this.map=t.map(n,{center:[22,150],zoom:3,minZoom:2,maxZoom:18,zoomControl:!0,attributionControl:!0}),t.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",{attribution:"&copy; OpenStreetMap contributors",maxZoom:18,subdomains:["a","b","c"]}).addTo(this.map),setTimeout(()=>{e.map&&e.map.invalidateSize()},300)}catch(s){console.error("[TrackingHub] Error initializing map:",s)}}refresh(e=null,t=null){let i=this,n=e||this.pendingFocusShipment;frappe.call({method:"logistics_wizard.api.get_shipment_tracking_hub_data",args:n?{shipment:n}:{},callback:s=>{if(s&&s.message){this.data=s.message,this.render_all(n);let a=this.pendingFocusShipment||n;this.pendingFocusShipment=null,a&&this.select_shipment(a)}t&&t()},error:function(){t&&t()}})}render_all(e=null){if(!this.data)return;this.render_kpis(this.data.kpis||{});let t=this.data.shipments||[];e?this.selectedShipment=t.find(i=>i.name===e||i.purchase_order===e||i.tracking_number===e||i.container_id===e)||this.data.selected_shipment||null:this.selectedShipment=null,this.filter_and_render_table(),this.render_stepper(this.selectedShipment),this.render_exceptions(this.data.active_exceptions||[]),this.update_map_view(this.selectedShipment)}render_kpis(e){$("#kpi-val-total").text(e.total_shipments||0),$("#kpi-val-transit").text(e.in_transit||0),$("#kpi-val-delayed").text(e.delayed_exceptions||0),$("#kpi-val-stale").text(e.stale_tracking||0),$("#tab-cnt-all").text(e.total_shipments||0),$("#tab-cnt-transit").text(e.in_transit||0),$("#tab-cnt-delayed").text(e.delayed_exceptions||0),$("#tab-cnt-stale").text(e.stale_tracking||0);let t=(this.data.shipments||[]).filter(i=>i.status==="Delivered"||i.status==="Completed").length;$("#tab-cnt-delivered").text(t)}filter_and_render_table(){let e=this,t=this.data?this.data.shipments||[]:[];if(this.currentFilter==="In Transit"?t=t.filter(n=>n.status==="In Transit"):this.currentFilter==="Delayed"?t=t.filter(n=>n.is_delayed==1||n.status==="Delayed"):this.currentFilter==="Stale"?t=t.filter(n=>n.is_stale==1):this.currentFilter==="Delivered"&&(t=t.filter(n=>n.status==="Delivered"||n.status==="Completed")),this.searchTerm){let n=this.searchTerm;t=t.filter(s=>s.name&&s.name.toLowerCase().includes(n)||s.tracking_number&&s.tracking_number.toLowerCase().includes(n)||s.container_id&&s.container_id.toLowerCase().includes(n)||s.carrier&&s.carrier.toLowerCase().includes(n)||s.purchase_order&&s.purchase_order.toLowerCase().includes(n)||s.origin_port&&s.origin_port.toLowerCase().includes(n)||s.destination_port&&s.destination_port.toLowerCase().includes(n))}let i=$("#hub-shipments-tbody");if(i.empty(),t.length===0){i.html(`
                <tr>
                    <td colspan="6" class="text-center text-muted" style="padding: 30px;">
                        Kh\xF4ng t\xECm th\u1EA5y l\xF4 h\xE0ng n\xE0o ph\xF9 h\u1EE3p v\u1EDBi b\u1ED9 l\u1ECDc.
                    </td>
                </tr>
            `);return}t.forEach(n=>{let s=e.selectedShipment&&e.selectedShipment.name===n.name,a=n.current_vehicle||e.get_active_vehicle_mode(n,n.progress),l=a==="Air"||a==="Plane"?"\u2708\uFE0F":a==="Ocean"||a==="Ship"?"\u{1F6A2}":"\u{1F69A}",c="badge-in-transit";n.status==="Delayed"||n.is_delayed==1?c="badge-delayed":n.status==="Delivered"||n.status==="Completed"?c="badge-delivered":n.is_stale==1?c="badge-stale":n.status==="Draft"&&(c="badge-draft");let o='<span class="delay-tag-ontime">\u0110\xFAng h\u1EA1n</span>';n.delay_days&&n.delay_days>0&&(o=`<span class="delay-tag-positive">+${n.delay_days} ng\xE0y</span>`);let r=$(`
                <tr class="hub-row-clickable ${s?"selected":""}" data-name="${n.name}">
                    <td>
                        <div style="font-weight: 700; color: #0284c7;">
                            ${l} ${n.name}
                        </div>
                        <div style="font-size: 11px; color: #64748b; font-family: monospace;">
                            ${n.container_id?"Cont: "+n.container_id:n.tracking_number?"Track: "+n.tracking_number:""}
                        </div>
                    </td>
                    <td>
                        <div style="font-weight: 600;">${n.carrier||"Ch\u01B0a ch\u1EC9 \u0111\u1ECBnh"}</div>
                        <div style="font-size: 11px; color: #64748b;">${n.vessel_name||n.flight_number||""}</div>
                    </td>
                    <td>
                        <div style="font-weight: 500;">${n.origin_port||"N/A"} \u2794 ${n.destination_port||"N/A"}</div>
                        <div style="margin-top: 2px;"><span class="badge-status ${c}">${n.status}</span></div>
                    </td>
                    <td>
                        <div style="font-size: 11px;">ETD: ${n.atd||n.etd||"\u2014"}</div>
                        <div style="font-size: 11px; font-weight: 600; color: ${n.is_delayed?"#dc2626":"#1e293b"};">
                            ETA: ${n.eta||"\u2014"}
                        </div>
                    </td>
                    <td>${o}</td>
                    <td style="text-align: center;">
                        <button class="btn btn-xs btn-default hub-btn-select-shipment" data-name="${n.name}" title="Xem l\u1ED9 tr\xECnh tr\xEAn b\u1EA3n \u0111\u1ED3">
                            <i class="fa fa-crosshairs"></i>
                        </button>
                        ${n.purchase_order?`
                            <a href="/app/purchase-order/${n.purchase_order}" class="btn btn-xs btn-default" title="Xem PO ${n.purchase_order}">
                                <i class="fa fa-file-text-o"></i>
                            </a>
                        `:""}
                    </td>
                </tr>
            `);r.on("click",function(u){if($(u.target).closest("a").length)return;e.selectedShipment&&e.selectedShipment.name===n.name?e.reset_map_view():e.select_shipment(n.name)}),r.find(".hub-btn-select-shipment").on("click",function(u){u.stopPropagation(),e.selectedShipment&&e.selectedShipment.name===n.name?e.reset_map_view():e.select_shipment(n.name)}),i.append(r)})}select_shipment(e){let t=this,i=(this.data&&this.data.shipments?this.data.shipments:[]).find(n=>n.name===e);i?this.selectedShipment=i:this.pendingFocusShipment=e,frappe.call({method:"logistics_wizard.api.get_shipment_tracking_hub_data",args:{shipment:e},callback:function(n){n&&n.message&&n.message.selected_shipment&&(t.selectedShipment=n.message.selected_shipment),$("#hub-shipments-tbody tr").removeClass("selected"),$(`#hub-shipments-tbody tr[data-name="${e}"]`).addClass("selected"),t.render_stepper(t.selectedShipment),t.update_map_view(t.selectedShipment)}})}render_stepper(e){let t=$("#hub-stepper-track");if(t.empty(),!e){$("#stepper-shipment-name").text("Ch\u01B0a ch\u1ECDn l\xF4 h\xE0ng"),t.html(`
                <div class="hub-stepper-empty-hint">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0071E3" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                        <circle cx="12" cy="12" r="10"/>
                        <line x1="12" y1="16" x2="12" y2="12"/>
                        <line x1="12" y1="8" x2="12.01" y2="8"/>
                    </svg>
                    \u0110ang \u1EDF ch\u1EBF \u0111\u1ED9 <b>To\xE0n c\u1EA3nh</b>. Ch\u1ECDn m\u1ED9t l\xF4 h\xE0ng t\u1EEB danh s\xE1ch b\xEAn d\u01B0\u1EDBi ho\u1EB7c nh\u1EA5p v\xE0o ph\u01B0\u01A1ng ti\u1EC7n tr\xEAn b\u1EA3n \u0111\u1ED3 \u0111\u1EC3 theo d\xF5i chi ti\u1EBFt 9 m\u1ED1c DCSA.
                </div>
            `);return}$("#stepper-shipment-name").text(`${e.name} (${e.carrier||""})`);let i=[{key:"BOOKED",label:"1. \u0110\u1EB7t ch\u1ED7"},{key:"GATE_IN",label:"2. V\xE0o b\xE3i"},{key:"LOADED",label:"3. X\u1EBFp h\xE0ng"},{key:"DEPARTED",label:"4. Kh\u1EDFi h\xE0nh"},{key:"TRANSSHIPMENT",label:"5. Trung chuy\u1EC3n"},{key:"ARRIVED",label:"6. C\u1EADp c\u1EA3ng"},{key:"DISCHARGED",label:"7. D\u1EE1 h\xE0ng"},{key:"GATE_OUT",label:"8. Ra c\u1ED5ng"},{key:"DELIVERED",label:"9. Giao kho"}],n=e.transit_route||[],s=new Set,a={};n.forEach(c=>{c.milestone&&(s.add(c.milestone.toUpperCase()),a[c.milestone.toUpperCase()]=c.date||c.timestamp||"")});let l=-1;for(let c=i.length-1;c>=0;c--)if(s.has(i[c].key)){l=c;break}l===-1&&(l=0),i.forEach((c,o)=>{let r=s.has(c.key),u=o===l,h=e.is_delayed==1,d="";r&&(d+=" completed"),u&&(d+=" current"),h&&(d+=" delayed");let v=a[c.key]?a[c.key].split("T")[0]:"";t.append(`
                <div class="hub-step-item ${d}">
                    <div class="hub-step-badge">
                        ${r?"\u2714":o+1}
                    </div>
                    <div class="hub-step-title">${c.label}</div>
                    <div class="hub-step-date">${v||(u?"\u0110ang th\u1EF1c hi\u1EC7n":"\u2014")}</div>
                </div>
            `)})}render_exceptions(e){let t=$("#hub-exceptions-list");t.empty();let i=e?e.length:0;if($("#hub-exception-count-badge").text(`${i} s\u1EF1 c\u1ED1`),!e||e.length===0){t.html(`
                <div class="text-center text-muted" style="padding: 35px 15px;">
                    <i class="fa fa-check-circle text-success" style="font-size: 28px; margin-bottom: 8px;"></i>
                    <p style="margin: 0; font-size: 13px;">Kh\xF4ng c\xF3 s\u1EF1 c\u1ED1 ho\u1EB7c c\u1EA3nh b\xE1o ngo\u1EA1i l\u1EC7 \u0111ang m\u1EDF.</p>
                </div>
            `);return}e.forEach(n=>{let s=n.severity==="Critical",a=s?"badge-danger":"badge-warning",l=s?"\u{1F534}":"\u{1F7E1}";t.append(`
                <div class="hub-exception-card ${s?"critical":"warning"}">
                    <div class="exception-card-header">
                        <span class="exception-title">${l} ${n.exception_type||"Ngo\u1EA1i l\u1EC7 V\u1EADn chuy\u1EC3n"}</span>
                        <span class="badge ${a}">${n.severity}</span>
                    </div>
                    <div class="exception-card-body">
                        <div><strong>L\xF4 h\xE0ng:</strong> ${n.shipment_tracking}</div>
                        ${n.purchase_order?`<div><strong>\u0110\u01A1n h\xE0ng:</strong> ${n.purchase_order}</div>`:""}
                        ${n.old_eta&&n.new_eta?`
                            <div class="exception-timeline-shift">
                                <span>ETA: ${n.old_eta} \u2794 <strong>${n.new_eta}</strong></span>
                                <span class="badge-status badge-delayed">+${n.delay_days||0} ng\xE0y</span>
                            </div>
                        `:""}
                        <div style="margin-top: 6px; color: #475569;">${n.description||""}</div>
                    </div>
                    <div class="exception-card-footer">
                        ${n.purchase_order?`
                            <a href="/app/purchase-order/${n.purchase_order}" class="btn btn-xs btn-default">
                                <i class="fa fa-external-link"></i> M\u1EDF PO
                            </a>
                        `:""}
                        <button class="btn btn-xs btn-primary hub-btn-resolve-exc" data-name="${n.name}">
                            \u0110\xE1nh d\u1EA5u \u0111\xE3 x\u1EED l\xFD
                        </button>
                    </div>
                </div>
            `)}),$(".hub-btn-resolve-exc").on("click",function(){let n=$(this).data("name");frappe.db.set_value("Shipment Exception",n,"status","Resolved").then(()=>{frappe.show_alert({message:__("\u0110\xE3 gi\u1EA3i quy\u1EBFt ngo\u1EA1i l\u1EC7!"),indicator:"green"}),$(this).closest(".hub-exception-card").fadeOut(300,function(){$(this).remove()})})})}update_marine_overlay(e){if(!this.map)return;let t=window.L||window.leaflet;!t||(e==="Ocean"?(this.mapLayers.seaOverlay||(this.mapLayers.seaOverlay=t.tileLayer("https://tiles.openseamap.org/seamark/{z}/{x}/{y}.png",{attribution:'H\u1EA3i \u0111\u1ED3 &copy; <a href="http://www.openseamap.org">OpenSeaMap</a>',maxZoom:18,opacity:.95})),this.map.hasLayer(this.mapLayers.seaOverlay)||this.mapLayers.seaOverlay.addTo(this.map)):this.mapLayers.seaOverlay&&this.map.hasLayer(this.mapLayers.seaOverlay)&&this.map.removeLayer(this.mapLayers.seaOverlay))}get_vehicle_svg(e){return e==="Air"?`
                <svg width="24" height="24" viewBox="0 0 24 24" fill="#007AFF" xmlns="http://www.w3.org/2000/svg">
                    <path d="M12 1.5C11.2 1.5 10.6 2.3 10.6 3.2V8.8L2.4 13.5C1.8 13.8 1.5 14.5 1.5 15.1C1.5 15.9 2.2 16.5 3 16.5H10.6V20.2L8.2 21.8C7.9 22 7.7 22.3 7.7 22.7C7.7 23.4 8.3 24 9 24H15C15.7 24 16.3 23.4 16.3 22.7C16.3 22.3 16.1 22 15.8 21.8L13.4 20.2V16.5H21C21.8 16.5 22.5 15.9 22.5 15.1C22.5 14.5 22.2 13.8 21.6 13.5L13.4 8.8V3.2C13.4 2.3 12.8 1.5 12 1.5Z" stroke="#0047AB" stroke-width="0.5"/>
                </svg>
            `:e==="Ocean"?`
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M12 1 C14.8 3.5 18 8 18 14 V20 C18 21.7 16.7 23 15 23 H9 C7.3 23 6 21.7 6 20 V14 C6 8 9.2 3.5 12 1 Z" fill="#0055B3" stroke="#003380" stroke-width="0.8"/>
                    <rect x="8" y="6.5" width="8" height="2.2" rx="0.4" fill="#38BDF8"/>
                    <rect x="8" y="9.7" width="8" height="2.2" rx="0.4" fill="#BAE6FD"/>
                    <rect x="8" y="12.9" width="8" height="2.2" rx="0.4" fill="#38BDF8"/>
                    <rect x="8" y="16.1" width="8" height="2.2" rx="0.4" fill="#BAE6FD"/>
                    <rect x="8.5" y="19.2" width="7" height="2.6" rx="0.5" fill="#FFFFFF"/>
                    <rect x="10.5" y="20" width="3" height="1" fill="#0055B3"/>
                </svg>
            `:`
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <rect x="6" y="8.5" width="12" height="14" rx="1.2" fill="#EA580C" stroke="#C2410C" stroke-width="0.6"/>
                    <line x1="7.5" y1="11.5" x2="16.5" y2="11.5" stroke="#FFEDD5" stroke-width="0.8"/>
                    <line x1="7.5" y1="14.5" x2="16.5" y2="14.5" stroke="#FFEDD5" stroke-width="0.8"/>
                    <line x1="7.5" y1="17.5" x2="16.5" y2="17.5" stroke="#FFEDD5" stroke-width="0.8"/>
                    <line x1="7.5" y1="20.5" x2="16.5" y2="20.5" stroke="#FFEDD5" stroke-width="0.8"/>
                    <rect x="7" y="1.5" width="10" height="5.8" rx="1.5" fill="#C2410C"/>
                    <rect x="8.5" y="2.5" width="7" height="2" rx="0.5" fill="#FEF08A"/>
                    <rect x="5.2" y="3" width="1.5" height="1" rx="0.3" fill="#C2410C"/>
                    <rect x="17.3" y="3" width="1.5" height="1" rx="0.3" fill="#C2410C"/>
                </svg>
            `}get_hub_icon_svg(e){return e==="Ocean"||e==="seaport"||e==="port"?`
                <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#0055B3" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
                    <circle cx="12" cy="5" r="3"/>
                    <line x1="12" y1="22" x2="12" y2="8"/>
                    <path d="M5 12H2a10 10 0 0 0 20 0h-3"/>
                </svg>
            `:`
                <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#007AFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.2-1.1.6L2.5 8l6.4 3.3L7 15l-3.3-1.1-1.2 1.3 4.2 3.8 3.8 4.2 1.3-1.2L10.7 18.7l3.7-1.9 3.3 6.4 1.2-1.2-.4-2.6Z"/>
                </svg>
            `}get_active_vehicle_mode(e,t){if(!e)return"Ocean";let i=e.shipping_method||"Ocean",n=(e.status||"").toLowerCase();if(["delivered","completed","received","closed","giao h\xE0ng th\xE0nh c\xF4ng","giao h\xE0ng","nh\u1EADp kho","chu\u1EA9n b\u1ECB nh\u1EADp kho"].some(o=>n.includes(o))||["customs clearance","customs","th\xF4ng quan","h\u1EA3i quan","ch\u1EDD nh\u1EADp kho"].some(o=>n.includes(o)))return"Road";if(e.transit_route&&Array.isArray(e.transit_route)){let o=e.transit_route.find(r=>r.is_current==1||r.activity&&r.activity.includes("(Current Position)"));if(o){let r=(o.milestone||"").toUpperCase();if(["ARRIVED","DISCHARGED","GATE_OUT","DELIVERED"].includes(r)||["BOOKED","GATE_IN"].includes(r))return"Road"}}let s=typeof t=="number"?t:typeof e.progress=="number"?e.progress:.55,a=e.progress_thresholds||[0,.05,.95,1],l=a[1]!==void 0?a[1]:.05,c=a[2]!==void 0?a[2]:.95;return s<=l||s>=c?"Road":i==="Air"?"Air":"Ocean"}calculateBearing(e,t,i,n){let s=Math.PI/180,a=180/Math.PI,l=e*s,c=i*s,o=(n-t)*s;for(;o>Math.PI;)o-=2*Math.PI;for(;o<-Math.PI;)o+=2*Math.PI;let r=Math.sin(o)*Math.cos(c),u=Math.cos(l)*Math.sin(c)-Math.sin(l)*Math.cos(c)*Math.cos(o);return(Math.atan2(r,u)*a+360)%360}computePolylineMetrics(e){let t=[0],i=0;if(!e||e.length<=1)return{cumulative:[0],total:0};for(let n=0;n<e.length-1;n++){let[s,a]=e[n],[l,c]=e[n+1],o=c-a;o>180&&(o-=360),o<-180&&(o+=360);let r=l-s,u=Math.cos((s+l)/2*Math.PI/180);i+=Math.hypot(r,o*u),t.push(i)}return{cumulative:t,total:i}}interpolateAtProgress(e,t,i){if(!e||e.length===0)return{point:[0,0],bearing:0};if(e.length===1)return{point:e[0],bearing:0};let n=Math.max(0,Math.min(1,i));if(t.total===0)return{point:e[0],bearing:0};let s=n*t.total,a=0;for(let m=0;m<t.cumulative.length-1;m++)if(s>=t.cumulative[m]&&s<=t.cumulative[m+1]){a=m;break}a>=e.length-1&&(a=e.length-2);let l=t.cumulative[a],c=t.cumulative[a+1]-l,o=c===0?0:Math.max(0,Math.min(1,(s-l)/c)),r=e[a],u=e[a+1]||r,h=r[0]+o*(u[0]-r[0]),d=r[1],_=u[1]-d;_>180&&(_-=360),_<-180&&(_+=360);let k=d+o*_,x=this.calculateBearing(r[0],r[1],u[0],u[1]);return{point:[h,k],bearing:x}}perpendicularDistance(e,t,i){let[n,s]=e,[a,l]=t,[c,o]=i,r=o-l,u=c-a;r>180&&(r-=360),r<-180&&(r+=360);let h=s-l,d=n-a;h>180&&(h-=360),h<-180&&(h+=360);let v=r*r+u*u;if(v===0)return Math.hypot(h,d);let _=Math.max(0,Math.min(1,(h*r+d*u)/v)),k=_*r,x=_*u;return Math.hypot(h-k,d-x)}douglasPeucker(e,t=.002){if(!e||!Array.isArray(e)||e.length<=2)return e||[];let i=0,n=0,s=e.length-1;for(let a=1;a<s;a++){let l=this.perpendicularDistance(e[a],e[0],e[s]);l>i&&(i=l,n=a)}if(i>t){let a=this.douglasPeucker(e.slice(0,n+1),t),l=this.douglasPeucker(e.slice(n),t);return a.slice(0,a.length-1).concat(l)}else return[e[0],e[s]]}animateVehicle(e,t,i,n=1500,s="Ocean"){let a=this;if(this.currentAnimationId&&(cancelAnimationFrame(this.currentAnimationId),this.currentAnimationId=null),!e||!t||t.length===0)return;let l=this.computePolylineMetrics(t),c=typeof e._currentProgress=="number"?e._currentProgress:0,o=Math.max(0,Math.min(1,i)),r=performance.now();function u(h){let d=h-r,v=n<=0?1:Math.min(1,d/n),_=1-Math.pow(1-v,3),k=c+(o-c)*_,{point:x,bearing:m}=a.interpolateAtProgress(t,l,k);e.setLatLng(x);let g=e.getElement?e.getElement():null;if(g){if(e._shipment){let f=a.get_active_vehicle_mode(e._shipment,k);if(e._lastActiveMode!==f){e._lastActiveMode=f;let y=g.querySelector(".lw-vehicle-icon-svg");y&&(y.innerHTML=a.get_vehicle_svg(f));let C=g.querySelector(".lw-vehicle-box");C&&(C.style.borderColor=f==="Air"?"#007AFF":f==="Ocean"?"#0055B3":"#EA580C")}}let p=g.querySelector(".lw-vehicle-icon-svg")||g.querySelector("svg");p&&(p.style.transform=`rotate(${m}deg)`,p.style.transformOrigin="center center")}e._currentProgress=k,v<1?a.currentAnimationId=requestAnimationFrame(u):a.currentAnimationId=null}this.currentAnimationId=requestAnimationFrame(u)}update_map_view(e){!this.map||(e?this.render_single_shipment_map(e):this.render_fleet_overview_map(this.data?this.data.shipments||[]:[]))}align_route_coords(e,t=150){if(!e||!Array.isArray(e)||e.length===0)return e;let i=[],n=null,s=0;for(let r of e){if(!Array.isArray(r)||r.length<2||typeof r[1]!="number")continue;let u=r[0],h=r[1]+s;if(n!==null){let d=h-n;d>180?(s-=360,h-=360):d<-180&&(s+=360,h+=360)}n=h,i.push([u,h])}if(i.length===0)return e;let a=i.map(r=>r[1]),l=a.reduce((r,u)=>r+u,0)/a.length,c=0,o=Math.abs(l-t);for(let r of[-2,-1,1,2]){let u=Math.abs(l+r*360-t);u<o&&(o=u,c=r*360)}return c!==0?i.map(r=>[r[0],r[1]+c]):i}render_fleet_overview_map(e){if(!this.map)return;let t=window.L||window.leaflet;if(!t)return;let i=this;this.clear_map_layers(),$("#hub-map-title").text("B\u1EA3n \u0111\u1ED3 Gi\xE1m s\xE1t To\xE0n c\u1EA7u (Fleet Overview)"),$("#hub-map-reset-btn").addClass("active");let n=(e||[]).filter(c=>c.status==="In Transit"||c.status==="Customs Clearance");n.length===0&&(n=(e||[]).filter(c=>c.status!=="Draft")),n.length===0&&(n=e||[]),$("#hub-selected-shipment-badge").text(`To\xE0n c\u1EA3nh: ${n.length} l\xF4 h\xE0ng \u0111ang h\xE0nh tr\xECnh`).show(),this.update_marine_overlay("Ocean");let s=[],a={"san francisco":[37.619,-122.375],"tan son nhat":[10.8188,106.652],oakland:[37.804,-122.271],"hai phong":[20.865,106.683],"cat lai":[10.762,106.792],"long beach":[33.754,-118.216],"los angeles":[33.743,-118.267],shanghai:[31.23,121.473],singapore:[1.29,103.851],rotterdam:[51.924,4.477],busan:[35.179,129.075],tokyo:[35.676,139.65]};function l(c){if(!c)return null;let o=c.toLowerCase();for(let r in a)if(o.includes(r))return a[r];return null}if(n.forEach((c,o)=>{let r=c.shipping_method||"Ocean",u=r==="Air",h=r==="Road",d=[];if(c.full_route&&Array.isArray(c.full_route)&&c.full_route.length>=2?d=c.full_route:c.route&&Array.isArray(c.route)&&c.route.length>=2?d=c.route:c.legs&&Array.isArray(c.legs)&&c.legs.length>0&&c.legs.forEach(S=>{let A=S.coordinates_latlon||S.coordinates||[];A.length>0&&(d=d.concat(A))}),d.length<2){let S=l(c.origin_port)||[31.23,121.47],A=l(c.destination_port)||[10.76,106.79],H=S[1],E=A[1];H<0&&E>0&&Math.abs(H-E)>180?H+=360:E<0&&H>0&&Math.abs(E-H)>180&&(E+=360);let R=(S[0]+A[0])/2+(u?6:-3),O=(H+E)/2;d=[[S[0],H],[R,O],[A[0],E]]}d=i.align_route_coords(d,150);let v=i.douglasPeucker(d,.003);if((!v||v.length<2)&&(v=d),c.legs&&Array.isArray(c.legs)&&c.legs.length>0)c.legs.forEach(S=>{let A=S.coordinates_latlon||S.coordinates||[];if(A.length>=2){A=i.align_route_coords(A,150);let H=i.douglasPeucker(A,.003);(!H||H.length<2)&&(H=A);let E=S.mode||(S.vehicle_type==="Truck"?"Road":r),R=E==="Road",O=E==="Air",P=R?"#FF9500":O?"#0284c7":"#0055B3";c.is_delayed==1&&!R&&(P="#DC2626");let N=t.polyline(H,{color:P,weight:R?3:3.8,opacity:.85,dashArray:O||R?"6, 8":""}).addTo(i.map);N.bindTooltip(`<b>${c.name}</b> (${c.carrier||""})<br>${S.name||"H\xE0nh tr\xECnh"}<br><span style="color:#0071E3; font-weight:600;">\u{1F449} Nh\u1EA5p \u0111\u1EC3 xem \u0111\u01A1n n\xE0y</span>`,{sticky:!0}),N.on("click",()=>{i.select_shipment(c.name)}),i.mapLayers.routePolylines.push(N),s.push(N)}});else{let S=h?"#FF9500":u?"#0284c7":"#0055B3";c.is_delayed==1&&(S="#DC2626");let A=t.polyline(v,{color:S,weight:3.5,opacity:.82,dashArray:u||h?"6, 8":""}).addTo(i.map);A.bindTooltip(`<b>${c.name}</b> (${c.carrier||""})<br>${c.origin_port||"Origin"} \u2794 ${c.destination_port||"Dest"}<br><span style="color:#0071E3; font-weight:600;">\u{1F449} Nh\u1EA5p \u0111\u1EC3 xem \u0111\u01A1n n\xE0y</span>`,{sticky:!0}),A.on("click",()=>{i.select_shipment(c.name)}),i.mapLayers.routePolylines.push(A),s.push(A)}let k=v[0],x=v[v.length-1],m=c.origin&&c.origin.name||c.origin_port||c.name,g=t.circleMarker(k,{radius:5,color:"#16A34A",fillColor:"#FFFFFF",fillOpacity:1,weight:2}).addTo(i.map);g.bindTooltip(`Xu\u1EA5t ph\xE1t (Kho ngu\u1ED3n): ${m}`),g.on("click",()=>{i.select_shipment(c.name)}),i.mapLayers.markers.push(g);let p=c.destination&&c.destination.name||"Kho b\xE3i Logistics C\xE1p Kim Kh\xE1nh \u0110\xE0 N\u1EB5ng",f=t.circleMarker(x,{radius:5,color:"#DC2626",fillColor:"#FFFFFF",fillOpacity:1,weight:2}).addTo(i.map);f.bindTooltip(`\u0110\xEDch \u0111\u1EBFn: ${p}`),f.on("click",()=>{i.select_shipment(c.name)}),i.mapLayers.markers.push(f);let y=typeof c.progress=="number"?c.progress:.55,C=i.get_active_vehicle_mode(c,y),I=i.computePolylineMetrics(v),w=i.interpolateAtProgress(v,I,y),T=c.is_delayed==1?"#DC2626":C==="Air"?"#007AFF":C==="Ocean"?"#0055B3":"#EA580C",L=t.divIcon({className:"custom-fleet-vehicle-icon",html:`
                    <div style="background: white; border-radius: 50%; width: 36px; height: 36px; display: flex; align-items: center; justify-content: center; box-shadow: 0 3px 8px rgba(0,0,0,0.3); border: 2.5px solid ${T}; cursor: pointer; transition: transform 0.2s;" title="${c.name} - ${c.carrier||""}">
                        <div style="display: flex; align-items: center; justify-content: center; transform: rotate(${w.bearing}deg); transform-origin: center center;">
                            ${i.get_vehicle_svg(C)}
                        </div>
                    </div>
                `,iconSize:[36,36],iconAnchor:[18,18]}),D=t.marker(w.point,{icon:L,zIndexOffset:500+o*10}).addTo(i.map),M=C==="Air"?"H\xE0ng kh\xF4ng (M\xE1y bay \u2708\uFE0F)":C==="Ocean"?"\u0110\u01B0\u1EDDng bi\u1EC3n (T\xE0u h\xE0ng \u{1F6A2})":"\u0110\u01B0\u1EDDng b\u1ED9 (Xe t\u1EA3i \u{1F69A})";D.bindTooltip(`
                <div style="font-size: 11.5px; line-height: 1.4;">
                    <strong style="color: #0071E3;">${c.name}</strong> (${c.carrier||""})<br>
                    ${c.origin?c.origin.name:c.origin_port||"Origin"} \u2794 ${c.destination?c.destination.name:"Kho b\xE3i Logistics C\xE1p Kim Kh\xE1nh \u0110\xE0 N\u1EB5ng"}<br>
                    Ph\u01B0\u01A1ng ti\u1EC7n hi\u1EC7n t\u1EA1i: <b>${M}</b><br>
                    Tr\u1EA1ng th\xE1i: <b>${c.status}</b><br>
                    <span style="color: #0071E3; font-weight: 600;">\u{1F449} Nh\u1EA5p \u0111\u1EC3 xem h\xE0nh tr\xECnh chi ti\u1EBFt</span>
                </div>
            `,{direction:"top",offset:[0,-12]}),D.on("click",()=>{i.select_shipment(c.name)}),i.mapLayers.fleetVehicleMarkers.push(D),s.push(D)}),s.length>0)try{let o=t.featureGroup(s).getBounds(),r=i.map.getBoundsZoom(o,!1,[50,50]);i.map.setView(o.getCenter(),Math.min(Math.max(r,2),3))}catch(c){i.map.setView([22,150],3)}else i.map.setView([22,150],3)}render_single_shipment_map(e){if(!this.map||!e)return;let t=window.L||window.leaflet;if(!t)return;this.clear_map_layers(),$("#hub-map-title").text(`H\xE0nh tr\xECnh Chi ti\u1EBFt: ${e.name}`),$("#hub-map-reset-btn").removeClass("active"),$("#hub-selected-shipment-badge").text(`L\xF4 h\xE0ng: ${e.name} (${e.carrier||""})`).show();let i=e.shipping_method||"Ocean";this.update_marine_overlay(i);let n=[];if(e.full_route&&Array.isArray(e.full_route)&&e.full_route.length>0?n=e.full_route:e.route&&Array.isArray(e.route)&&e.route.length>0?n=e.route:e.legs&&Array.isArray(e.legs)&&e.legs.length>0&&e.legs.forEach(w=>{let T=w.coordinates_latlon||w.coordinates||[];T.length>0&&(n=n.concat(T))}),n.length===0){let w=parseFloat(e.current_lat)||20,T=parseFloat(e.current_lon)||120;n=[[31.23,121.47],[w,T],[10.77,106.7]]}n=this.align_route_coords(n,150);let s=this.douglasPeucker(n,.002);(!s||s.length<2)&&(s=n);let a=[];if(e.legs&&Array.isArray(e.legs)&&e.legs.length>0&&e.legs.forEach(w=>{let T=w.coordinates_latlon||w.coordinates||[];if(T.length>=2){T=this.align_route_coords(T,150);let L=this.douglasPeucker(T,.002);(!L||L.length<2)&&(L=T);let D=w.mode==="Road",M=w.mode==="Air",S=D?"#FF9500":M?"#0284c7":"#0055B3",A=D||M?"6, 8":"",H=D?3.5:4,E=t.polyline(L,{color:S,weight:H,opacity:.9,dashArray:A}).addTo(this.map);a.push(E),this.mapLayers.routePolylines.push(E)}}),a.length===0){let w=i==="Air",T=i==="Road",L=t.polyline(s,{color:T?"#FF9500":w?"#0284c7":"#0055B3",weight:4,opacity:.9,dashArray:w||T?"6, 8":""}).addTo(this.map);a.push(L),this.mapLayers.routePolylines.push(L)}let l=s[0],c=e.origin&&e.origin.name||e.origin_port||"Kho/Nh\xE0 m\xE1y xu\u1EA5t ph\xE1t",o=t.divIcon({className:"hub-origin-marker-icon",html:'<div style="background: #16a34a; color: white; border-radius: 50%; width: 26px; height: 26px; display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 800; border: 2.5px solid white; box-shadow: 0 2px 6px rgba(0,0,0,0.3); cursor: pointer;" title="\u0110i\u1EC3m xu\u1EA5t ph\xE1t (Kho ngu\u1ED3n - \u0110i\u1EC3m O)">O</div>',iconSize:[26,26],iconAnchor:[13,13]}),r=t.marker(l,{icon:o}).addTo(this.map),u=((l[1]+180)%360+360)%360-180;r.bindPopup(`<b>\u0110i\u1EC3m xu\u1EA5t ph\xE1t (Kho ngu\u1ED3n):</b><br>${c}<br><small>To\u1EA1 \u0111\u1ED9: ${l[0].toFixed(4)}, ${u.toFixed(4)}</small>`),this.mapLayers.markers.push(r);let h=s[s.length-1],d=e.destination&&e.destination.name||"Kho b\xE3i Logistics C\xE1p Kim Kh\xE1nh \u0110\xE0 N\u1EB5ng (G\u1EA7n \u0110H B\xE1ch Khoa)",v=t.divIcon({className:"hub-dest-marker-icon",html:'<div style="background: #dc2626; color: white; border-radius: 50%; width: 26px; height: 26px; display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 800; border: 2.5px solid white; box-shadow: 0 2px 6px rgba(0,0,0,0.3); cursor: pointer;" title="\u0110i\u1EC3m \u0111\xEDch \u0111\u1EBFn (Kho C\xE1p Kim Kh\xE1nh \u0110\xE0 N\u1EB5ng - \u0110i\u1EC3m D)">D</div>',iconSize:[26,26],iconAnchor:[13,13]}),_=t.marker(h,{icon:v}).addTo(this.map),k=((h[1]+180)%360+360)%360-180;if(_.bindPopup(`<b>\u0110i\u1EC3m \u0111\xEDch \u0111\u1EBFn (Kho nh\u1EADn h\xE0ng):</b><br>${d}<br><small>To\u1EA1 \u0111\u1ED9: ${h[0].toFixed(4)}, ${k.toFixed(4)}</small>`),this.mapLayers.markers.push(_),e.legs&&e.legs.length>=2){let w=e.legs[0],T=e.legs[1],L=w.coordinates_latlon&&w.coordinates_latlon.length>0?w.coordinates_latlon[w.coordinates_latlon.length-1]:null,D=T.coordinates_latlon&&T.coordinates_latlon.length>0?T.coordinates_latlon[T.coordinates_latlon.length-1]:null;if(L){let M=t.divIcon({className:"hub-dep-port-icon",html:`<div style="background: white; border-radius: 50%; width: 28px; height: 28px; display: flex; align-items: center; justify-content: center; border: 2.5px solid #0055B3; box-shadow: 0 2px 5px rgba(0,0,0,0.25); cursor: pointer;" title="C\u1EA3ng/S\xE2n bay xu\u1EA5t ph\xE1t">
                        ${this.get_hub_icon_svg(i)}
                    </div>`,iconSize:[28,28],iconAnchor:[14,14]}),S=t.marker(L,{icon:M}).addTo(this.map);S.bindPopup(`<b>Tr\u1EA1m trung chuy\u1EC3n xu\u1EA5t:</b><br>${e.origin_port||"C\u1EA3ng/S\xE2n bay xu\u1EA5t"}`),this.mapLayers.markers.push(S)}if(D){let M=t.divIcon({className:"hub-arr-port-icon",html:`<div style="background: white; border-radius: 50%; width: 28px; height: 28px; display: flex; align-items: center; justify-content: center; border: 2.5px solid #0055B3; box-shadow: 0 2px 5px rgba(0,0,0,0.25); cursor: pointer;" title="C\u1EA3ng/S\xE2n bay \u0111\u1EBFn">
                        ${this.get_hub_icon_svg(i)}
                    </div>`,iconSize:[28,28],iconAnchor:[14,14]}),S=t.marker(D,{icon:M}).addTo(this.map);S.bindPopup(`<b>Tr\u1EA1m trung chuy\u1EC3n \u0111\u1EBFn:</b><br>${e.destination_port||"C\u1EA3ng/S\xE2n bay \u0111\u1EBFn"}`),this.mapLayers.markers.push(S)}}let x=typeof e.progress=="number"?e.progress:.55,m=this.get_active_vehicle_mode(e,x),g=this.computePolylineMetrics(s),p=this.interpolateAtProgress(s,g,0),f=m==="Air"?"#007AFF":m==="Ocean"?"#0055B3":"#EA580C",y=t.divIcon({className:"custom-vehicle-icon-hub",html:`
                <div class="lw-vehicle-box" style="background: white; border-radius: 50%; width: 40px; height: 40px; display: flex; align-items: center; justify-content: center; box-shadow: 0 3px 10px rgba(0,0,0,0.3); border: 2.8px solid ${f};">
                    <div class="lw-vehicle-icon-svg" style="display: flex; align-items: center; justify-content: center; transform: rotate(${p.bearing}deg); transform-origin: center center;">
                        ${this.get_vehicle_svg(m)}
                    </div>
                </div>
            `,iconSize:[40,40],iconAnchor:[20,20]});this.mapLayers.vehicleMarker=t.marker(p.point,{icon:y,zIndexOffset:1e3}).addTo(this.map),this.mapLayers.vehicleMarker._currentProgress=0,this.mapLayers.vehicleMarker._shipment=e,this.mapLayers.vehicleMarker._lastActiveMode=m;let C=e.delay_days>0?`<div style="color: #dc2626; font-weight: 700; margin-top: 4px;">\u26A0\uFE0F L\u1EC7ch ETA: +${e.delay_days} ng\xE0y</div>`:'<div style="color: #16a34a; font-weight: 600; margin-top: 4px;">\u2705 H\xE0nh tr\xECnh \u0111\xFAng ti\u1EBFn \u0111\u1ED9</div>',I=m==="Air"?"H\xE0ng kh\xF4ng (M\xE1y bay \u2708\uFE0F)":m==="Ocean"?"\u0110\u01B0\u1EDDng bi\u1EC3n (T\xE0u h\xE0ng \u{1F6A2})":"\u0110\u01B0\u1EDDng b\u1ED9 (Xe t\u1EA3i \u{1F69A})";this.mapLayers.vehicleMarker.bindPopup(`
            <div style="font-size: 12px; min-width: 190px; line-height: 1.5;">
                <div style="font-weight: 700; color: #0284c7; font-size: 13px; border-bottom: 1px solid #e2e8f0; padding-bottom: 3px; margin-bottom: 4px;">
                    ${e.name}
                </div>
                <div><b>Ph\u01B0\u01A1ng ti\u1EC7n hi\u1EC7n t\u1EA1i:</b> ${I}</div>
                <div><b>\u0110\u01A1n v\u1ECB v\u1EADn chuy\u1EC3n:</b> ${e.carrier||""} (${e.vessel_name||e.flight_number||"V\u1EADn t\u1EA3i \u0111a ph\u01B0\u01A1ng th\u1EE9c"})</div>
                <div><b>M\xE3 Container:</b> ${e.container_id||"N/A"}</div>
                <div><b>Tr\u1EA1ng th\xE1i:</b> ${e.status}</div>
                <div><b>L\u1ED9 tr\xECnh:</b> ${e.origin?e.origin.name:e.origin_port||"Origin"} \u2794 ${e.destination?e.destination.name:"Kho b\xE3i Logistics C\xE1p Kim Kh\xE1nh \u0110\xE0 N\u1EB5ng"}</div>
                ${C}
            </div>
        `),this.animateVehicle(this.mapLayers.vehicleMarker,s,x,1600);try{let T=t.featureGroup(a).getBounds(),L=this.map.getBoundsZoom(T,!1,[45,45]);this.map.setView(T.getCenter(),Math.min(Math.max(L,2),7))}catch(w){this.map.setView(p.point,4)}}clear_map_layers(){if(!!this.map){if(this.currentAnimationId&&(cancelAnimationFrame(this.currentAnimationId),this.currentAnimationId=null),this.mapLayers.routePolylines.forEach(e=>{try{this.map.removeLayer(e)}catch(t){}}),this.mapLayers.routePolylines=[],this.mapLayers.markers.forEach(e=>{try{this.map.removeLayer(e)}catch(t){}}),this.mapLayers.markers=[],this.mapLayers.vehicleMarker){try{this.map.removeLayer(this.mapLayers.vehicleMarker)}catch(e){}this.mapLayers.vehicleMarker=null}this.mapLayers.fleetVehicleMarkers&&(this.mapLayers.fleetVehicleMarkers.forEach(e=>{try{this.map.removeLayer(e)}catch(t){}}),this.mapLayers.fleetVehicleMarkers=[])}}reset_map_view(){this.selectedShipment=null,$("#hub-shipments-tbody tr").removeClass("selected"),this.render_stepper(null),this.render_fleet_overview_map(this.data?this.data.shipments||[]:[])}sync_now(e){let t=this,i=$("#hub-btn-sync-now");i.prop("disabled",!0).html('<i class="fa fa-spinner fa-spin"></i> \u0110ang \u0111\u1ED3ng b\u1ED9...'),frappe.call({method:"logistics_wizard.api.sync_shipment_now",args:{shipment:e},callback:function(n){i.prop("disabled",!1).html('<i class="fa fa-cloud-download"></i> \u0110\u1ED3ng b\u1ED9 t\u1EE9c th\xEC (Sync Now)'),n&&n.message&&n.message.success!==!1?(frappe.show_alert({message:__("\u0110\u1ED3ng b\u1ED9 h\xE0nh tr\xECnh th\xE0nh c\xF4ng!"),indicator:"green"}),t.refresh(e)):(frappe.msgprint({title:__("\u0110\u1ED3ng b\u1ED9 ho\xE0n t\u1EA5t"),message:n.message?n.message.message:__("\u0110\xE3 ki\u1EC3m tra d\u1EEF li\u1EC7u h\xE0nh tr\xECnh m\u1EDBi nh\u1EA5t."),indicator:"blue"}),t.refresh(e))},error:function(){i.prop("disabled",!1).html('<i class="fa fa-cloud-download"></i> \u0110\u1ED3ng b\u1ED9 t\u1EE9c th\xEC (Sync Now)'),frappe.show_alert({message:__("L\u1ED7i k\u1EBFt n\u1ED1i khi \u0111\u1ED3ng b\u1ED9!"),indicator:"red"})}})}},F=class{constructor(e){this.wrapper=e,this.currentCaseId="",this.currentRule="weight",this.currentCaseType="all",this.caseData=this.get_mock_cases_data()}init(){this.bind_events(),this.load_data("")}get_mock_cases_data(){return{"IMP-2026-001":{case_id:"IMP-2026-001",party:"ABC Electronics Co., Ltd",case_type:"import",po_value:125e3,estimated_cost:16800,actual_cost:18350,variance_amount:1550,variance_pct:9.2,status:"\u0110ang \u0110\u1ED1i So\xE1t",status_class:"badge-in-transit",lcv_id:"LCV-2026-0004",cost_items:[{type:"C\u01B0\u1EDBc v\u1EADn chuy\u1EC3n bi\u1EC3n (Ocean Freight)",supplier:"Maersk Line Vietnam",inv_no:"INV-MAE-8821",est:8500,act:9200,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"B\u1EA3o hi\u1EC3m h\xE0ng h\xF3a (Cargo Insurance)",supplier:"Bao Viet Insurance",inv_no:"BV-2026-091",est:600,act:650,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"Thu\u1EBF nh\u1EADp kh\u1EA9u (Customs Import Duty)",supplier:"Chi c\u1EE5c H\u1EA3i Quan C\u1EA3ng SG KV4",inv_no:"HQ-77218-TK",est:3200,act:3200,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"Thu\u1EBF GTGT h\xE0ng nh\u1EADp kh\u1EA9u (Import VAT)",supplier:"Chi c\u1EE5c H\u1EA3i Quan C\u1EA3ng SG KV4",inv_no:"HQ-77218-VAT",est:1500,act:1500,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"Ph\xED THC & ph\u1EE5 ph\xED c\u1EA3ng (Port Surcharges)",supplier:"T\xE2n C\u1EA3ng S\xE0i G\xF2n (SNP)",inv_no:"SNP-2026-112",est:850,act:950,status:"\u0110ang \u0110\u1ED1i So\xE1t"},{type:"N\xE2ng h\u1EA1 & l\u01B0u kho (Handling & Storage)",supplier:"C\u1EA3ng C\xE1t L\xE1i ICD",inv_no:"ICD-44120",est:400,act:580,status:"\u0110ang \u0110\u1ED1i So\xE1t"},{type:"L\u01B0u b\xE3i container (Demurrage/Detention)",supplier:"Maersk Line Vietnam",inv_no:"DEM-8821-02",est:0,act:320,status:"C\u1EA7n R\xE0 So\xE1t"},{type:"V\u1EADn chuy\u1EC3n n\u1ED9i \u0111\u1ECBa (Trucking)",supplier:"Huu Toan Logistics",inv_no:"HT-9901-TRK",est:950,act:1100,status:"\u0110ang \u0110\u1ED1i So\xE1t"},{type:"Ph\xED d\u1ECBch v\u1EE5 h\u1EA3i quan (Customs Brokerage)",supplier:"Schenker Vietnam",inv_no:"DB-8812-FEE",est:500,act:500,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"Ki\u1EC3m tra ch\u1EA5t l\u01B0\u1EE3ng (Inspection)",supplier:"Quatest 3",inv_no:"QT3-11029",est:300,act:350,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"Chi ph\xED ph\u1EE5 kh\xE1c (Other Contingency)",supplier:"N\u1ED9i b\u1ED9 c\xF4ng ty",inv_no:"INT-EXP-01",est:0,act:0,status:"Ch\u1EDD H\xF3a \u0110\u01A1n"}],items_to_allocate:[{item_code:"CPU-INTEL-I9",name:"Intel Core i9-14900K Processor",qty:200,unit_price:350,weight:.15,volume:4e-4},{item_code:"RAM-DDR5-32G",name:"Corsair Vengeance 32GB DDR5 RAM",qty:500,unit_price:70,weight:.08,volume:2e-4},{item_code:"SSD-NVME-2TB",name:"Samsung 990 Pro 2TB NVMe SSD",qty:200,unit_price:100,weight:.06,volume:15e-5}],audit_checks:[{title:"Tr\xF9ng L\u1EB7p H\xF3a \u0110\u01A1n (Duplicate Check)",status:"H\u1EE3p l\u1EC7",status_class:"delay-tag-ontime",border:"#10b981",desc:"Kh\xF4ng ph\xE1t hi\u1EC7n h\xF3a \u0111\u01A1n tr\xF9ng l\u1EB7p s\u1ED1 ch\u1EE9ng t\u1EEB ho\u1EB7c nh\xE0 cung c\u1EA5p."},{title:"Chi Ph\xED Tr\u1ECDng Y\u1EBFu (Missing Cost Check)",status:"C\u1EA7n r\xE0 so\xE1t",status_class:"delay-tag-positive",border:"#d97706",desc:"Ch\u01B0a nh\u1EADn h\xF3a \u0111\u01A1n n\xE2ng h\u1EA1 c\u1EA3ng \u0111\xEDch (Port Handling D/O). C\u1EA7n li\xEAn h\u1EC7 \u0111\u1EA1i l\xFD h\xE3ng t\xE0u tr\u01B0\u1EDBc ng\xE0y 14/10."},{title:"G\xE1n \u0110\xFAng V\u1EE5 Vi\u1EC7c (Association Check)",status:"Kh\u1EDBp 100%",status_class:"delay-tag-ontime",border:"#10b981",desc:"T\u1EA5t c\u1EA3 6 h\xF3a \u0111\u01A1n d\u1ECBch v\u1EE5 \u0111\u1EC1u tham chi\u1EBFu ch\xEDnh x\xE1c s\u1ED1 PO-2026-0042 v\xE0 Trade Case IMP-2026-001."}]},"EXP-2026-002":{case_id:"EXP-2026-002",party:"Global Coffee Exporter JSC",case_type:"export",po_value:65e3,estimated_cost:3800,actual_cost:4200,variance_amount:400,variance_pct:10.5,status:"S\u1EB5n S\xE0ng Xu\u1EA5t Kh\u1EA9u",status_class:"badge-delivered",lcv_id:"LCV-2026-EXP-01",export_revenue:65e3,export_cogs:45e3,export_logistics:4200,cost_items:[{type:"C\u01B0\u1EDBc v\u1EADn chuy\u1EC3n bi\u1EC3n xu\u1EA5t (Ocean Freight Export)",supplier:"ONE Ocean Network Express",inv_no:"ONE-EX-3312",est:2200,act:2450,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"B\u1EA3o hi\u1EC3m h\xE0ng h\xF3a (Marine Cargo Insurance)",supplier:"Bao Minh Insurance",inv_no:"BM-2026-339",est:250,act:270,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"Thu\u1EBF xu\u1EA5t kh\u1EA9u (Export Duty)",supplier:"H\u1EA3i Quan C\u1EA3ng Quy Nh\u01A1n",inv_no:"HQ-EXP-0081",est:0,act:0,status:"Mi\u1EC5n Thu\u1EBF"},{type:"Ph\xED THC c\u1EA3ng b\u1ED1c (Port Handling Surcharge)",supplier:"C\u1EA3ng Qu\u1ED1c T\u1EBF Quy Nh\u01A1n",inv_no:"QN-THC-881",est:350,act:380,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"Hun tr\xF9ng & Ki\u1EC3m d\u1ECBch (Fumigation & Phytosanitary)",supplier:"VFC Fumigation Co.",inv_no:"VFC-2026-77",est:180,act:180,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"L\xE0m th\u1EE7 t\u1EE5c C/O Form ICO (Certificate of Origin)",supplier:"VCCI Chi nh\xE1nh \u0110\xE0 N\u1EB5ng",inv_no:"VCCI-CO-102",est:70,act:70,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"K\xE9o v\u1ECF & v\u1EADn chuy\u1EC3n n\u1ED9i \u0111\u1ECBa (Trucking)",supplier:"Binh Dinh Express Logistics",inv_no:"BD-TRK-551",est:500,act:580,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"Ph\xED m\xF4i gi\u1EDBi h\u1EA3i quan (Brokerage Fee)",supplier:"Transimex Logistics",inv_no:"TMX-2026-44",est:150,act:170,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"Chi ph\xED ph\u1EE5 kh\xE1c (Contingency)",supplier:"N\u1ED9i b\u1ED9",inv_no:"INT-EXP-02",est:100,act:100,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"}],items_to_allocate:[{item_code:"COFFEE-ROBUSTA-G1",name:"Robusta Green Coffee Beans Grade 1",qty:2e4,unit_price:2.25,weight:1,volume:.0015},{item_code:"COFFEE-ARABICA-S18",name:"Arabica Roasted Coffee Screen 18",qty:5e3,unit_price:4,weight:1,volume:.0018}],audit_checks:[{title:"Tr\xF9ng L\u1EB7p H\xF3a \u0110\u01A1n (Duplicate Check)",status:"H\u1EE3p l\u1EC7",status_class:"delay-tag-ontime",border:"#10b981",desc:"Kh\xF4ng c\xF3 ch\u1EE9ng t\u1EEB tr\xF9ng l\u1EB7p \u0111\u1ED1i t\xE1c xu\u1EA5t kh\u1EA9u."},{title:"Chi Ph\xED Tr\u1ECDng Y\u1EBFu (Missing Cost Check)",status:"\u0110\u1EA7y \u0111\u1EE7",status_class:"delay-tag-ontime",border:"#10b981",desc:"\u0110\xE3 nh\u1EADn \u0111\u1EE7 ch\u1EE9ng t\u1EEB hun tr\xF9ng, C/O v\xE0 bill of lading."},{title:"G\xE1n \u0110\xFAng V\u1EE5 Vi\u1EC7c (Association Check)",status:"Kh\u1EDBp 100%",status_class:"delay-tag-ontime",border:"#10b981",desc:"H\xF3a \u0111\u01A1n ONE v\xE0 VFC tham chi\u1EBFu ch\xEDnh x\xE1c Sales Order SO-2026-009."}]},"IMP-2026-003":{case_id:"IMP-2026-003",party:"Pacific Seafood Import Co.",case_type:"import",po_value:84e3,estimated_cost:11200,actual_cost:11050,variance_amount:-150,variance_pct:-1.3,status:"\u0110\xE3 Ho\xE0n T\u1EA5t",status_class:"badge-delivered",lcv_id:"LCV-2026-0002",cost_items:[{type:"C\u01B0\u1EDBc v\u1EADn chuy\u1EC3n h\xE0ng \u0111\xF4ng l\u1EA1nh (Reefer Freight)",supplier:"Hapag-Lloyd Vietnam",inv_no:"HL-RF-9021",est:6800,act:6700,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"B\u1EA3o hi\u1EC3m h\xE0ng h\xF3a (Reefer Cargo Insurance)",supplier:"PVI Insurance",inv_no:"PVI-RF-122",est:450,act:450,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"Thu\u1EBF nh\u1EADp kh\u1EA9u (Customs Import Duty)",supplier:"Chi c\u1EE5c H\u1EA3i Quan C\u1EA3ng H\u1EA3i Ph\xF2ng",inv_no:"HQ-HP-3312",est:1800,act:1800,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"Ki\u1EC3m d\u1ECBch th\u1EE7y s\u1EA3n (Fisheries Quarantine)",supplier:"Chi c\u1EE5c Th\xFA Y V\xF9ng 2",inv_no:"KD-HP-0091",est:350,act:350,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"C\u1EAFm \u0111i\u1EC7n container l\u1EA1nh (Reefer Monitoring)",supplier:"C\u1EA3ng Qu\u1ED1c T\u1EBF L\u1EA1ch Huy\u1EC7n",inv_no:"LH-REEFER-11",est:500,act:450,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"},{type:"V\u1EADn chuy\u1EC3n xe l\u1EA1nh n\u1ED9i \u0111\u1ECBa (Reefer Trucking)",supplier:"Vinalines Cold Chain",inv_no:"VNL-COLD-88",est:1300,act:1300,status:"\u0110\xE3 \u0110\u1ED1i So\xE1t"}],items_to_allocate:[{item_code:"SEAFOOD-SALMON-NOR",name:"Fresh Norwegian Salmon Fillet",qty:4e3,unit_price:15,weight:1,volume:.0016},{item_code:"SEAFOOD-COD-ATL",name:"Atlantic Cod Fillet Frozen",qty:2e3,unit_price:12,weight:1,volume:.0015}],audit_checks:[{title:"Tr\xF9ng L\u1EB7p H\xF3a \u0110\u01A1n (Duplicate Check)",status:"H\u1EE3p l\u1EC7",status_class:"delay-tag-ontime",border:"#10b981",desc:"Kh\xF4ng ph\xE1t hi\u1EC7n tr\xF9ng s\u1ED1 h\xF3a \u0111\u01A1n."},{title:"Chi Ph\xED Tr\u1ECDng Y\u1EBFu (Missing Cost Check)",status:"\u0110\u1EA7y \u0111\u1EE7",status_class:"delay-tag-ontime",border:"#10b981",desc:"\u0110\u1EA7y \u0111\u1EE7 ph\xED c\u1EAFm \u0111i\u1EC7n kho l\u1EA1nh v\xE0 ki\u1EC3m d\u1ECBch th\xFA y."},{title:"G\xE1n \u0110\xFAng V\u1EE5 Vi\u1EC7c (Association Check)",status:"Kh\u1EDBp 100%",status_class:"delay-tag-ontime",border:"#10b981",desc:"Ch\u1EE9ng t\u1EEB L\u1EA1ch Huy\u1EC7n kh\u1EDBp 100% h\u1ED3 s\u01A1 h\u1EA3i quan."}]}}}$root(){return this.wrapper?$(this.wrapper):$(document)}$el(e){return this.wrapper?$(this.wrapper).find(e):$(e)}load_data(e,t){let i=this,n=e!==void 0?e:this.currentCaseId||"",s=t!==void 0?t:this.currentCaseType==="all"?"":this.currentCaseType;typeof frappe!="undefined"&&frappe.call?frappe.call({method:"logistics_wizard.costing_engine.api.get_cost_dashboard_data",args:{case_id:n||void 0,trade_type_filter:s||void 0},callback:function(a){let l=a&&a.message;l&&l.success?(i.liveData=l,i.currentCaseId=l.case_id||n,i.populate_case_selector(l.available_cases||[],i.currentCaseId),i.render_dashboard()):(i.liveData=null,i.currentCaseId=n||"",i.$el("#tcd-case-selector").val(i.currentCaseId),i.render_dashboard())},error:function(){i.liveData=null,i.currentCaseId=n||"",i.$el("#tcd-case-selector").val(i.currentCaseId),i.render_dashboard()}}):(this.currentCaseId=n||Object.keys(this.caseData)[0]||"",this.$el("#tcd-case-selector").val(this.currentCaseId),this.render_dashboard())}populate_case_selector(e,t){if(!e||!e.length)return;let i=this.$el("#tcd-case-selector");if(!i.length)return;let n="";e.forEach(s=>{let a=s.case_id===t?" selected":"";n+=`<option value="${s.case_id}"${a}>${s.label||s.case_id}</option>`}),i.html(n),t&&i.val(t)}bind_events(){let e=this,t=this.$root(),i=".lwCost";t.off("change"+i,"#tcd-case-selector").on("change"+i,"#tcd-case-selector",function(){e.load_data($(this).val())}),t.off("click"+i,".tcd-type-btn").on("click"+i,".tcd-type-btn",function(){e.$el(".tcd-type-btn").removeClass("active"),$(this).addClass("active"),e.currentCaseType=$(this).data("type"),e.apply_type_filter()}),t.off("click"+i,".tcd-alloc-btn").on("click"+i,".tcd-alloc-btn",function(){e.$el(".tcd-alloc-btn").removeClass("active"),$(this).addClass("active"),e.currentRule=$(this).data("rule"),e.render_allocation_table()}),t.off("click"+i,"#tcd-btn-refresh").on("click"+i,"#tcd-btn-refresh",function(){let n=$(this).find("i");n.addClass("fa-spin"),e.load_data(e.currentCaseId),setTimeout(()=>{n.removeClass("fa-spin"),frappe.show_alert({message:__("\u0110\xE3 l\xE0m m\u1EDBi d\u1EEF li\u1EC7u Trade Cost t\u1EEB h\u1EC7 th\u1ED1ng!"),indicator:"green"})},400)}),t.off("click"+i,"#tcd-btn-new-sheet").on("click"+i,"#tcd-btn-new-sheet",function(){typeof frappe!="undefined"&&frappe.new_doc&&frappe.new_doc("Trade Cost Sheet",{trade_case:e.currentCaseId})}),t.off("click"+i,"#tcd-btn-sync-lcv, #tcd-btn-apply-lcv").on("click"+i,"#tcd-btn-sync-lcv, #tcd-btn-apply-lcv",function(){let n=e.get_active_case_data(),s=n&&n.cost_sheet_name;if(!s){frappe.msgprint({title:__("Ch\u01B0a c\xF3 Trade Cost Sheet"),message:__(`H\u1ED3 s\u01A1 <strong>${e.currentCaseId}</strong> ch\u01B0a c\xF3 b\u1EA3ng chi ph\xED (Trade Cost Sheet) \u0111\u1EC3 \u0111\u1ED3ng b\u1ED9 Landed Cost Voucher.`),indicator:"orange"});return}frappe.call({method:"logistics_wizard.costing_engine.api.allocate_and_sync_lcv",args:{cost_sheet_name:s,auto_submit:!1},callback:function(a){let l=a&&a.message?a.message:{};l.success?(frappe.show_alert({message:__(`\u0110\u1ED3ng b\u1ED9 Landed Cost Voucher th\xE0nh c\xF4ng: ${l.lcv_name||s}`),indicator:"green"}),e.load_data(e.currentCaseId)):frappe.msgprint({title:__("Kh\xF4ng th\u1EC3 \u0111\u1ED3ng b\u1ED9 LCV"),message:l.error||__("Vui l\xF2ng ki\u1EC3m tra Purchase Receipt v\xE0 c\xE1c d\xF2ng chi ph\xED tr\u01B0\u1EDBc khi \u0111\u1ED3ng b\u1ED9."),indicator:"red"})}})})}get_active_case_data(){return this.liveData&&this.liveData.success?this.liveData:this.caseData[this.currentCaseId]||this.caseData["IMP-2026-001"]}apply_type_filter(){let e=this.currentCaseType==="all"?"":this.currentCaseType;this.load_data("",e)}render_dashboard(){let e=this.get_active_case_data();if(!e)return;let t=Number(e.po_value||0),i=Number(e.estimated_cost||0),n=Number(e.actual_cost||0),s=Number(e.variance_amount||0),a=Number(e.variance_pct||0);this.$el("#tcd-kpi-po-val").text("$"+t.toLocaleString("en-US",{minimumFractionDigits:2})),this.$el("#tcd-kpi-est-val").text("$"+i.toLocaleString("en-US",{minimumFractionDigits:2})),this.$el("#tcd-kpi-act-val").text("$"+n.toLocaleString("en-US",{minimumFractionDigits:2}));let l=s>0?"+":"",c=a>0?"+":"",o=`${l}$${s.toLocaleString("en-US",{minimumFractionDigits:2})} (${c}${a}%)`;this.$el("#tcd-kpi-var-val").text(o),s>0?this.$el("#tcd-kpi-var-val").css("color","#dc2626"):s<0?this.$el("#tcd-kpi-var-val").css("color","#059669"):this.$el("#tcd-kpi-var-val").css("color","#64748b"),this.$el("#tcd-status-badge").attr("class","badge-status "+(e.status_class||"badge-in-transit")).text(e.status||"DRAFT"),this.$el("#tcd-lcv-badge").text(e.lcv_id||"Ch\u01B0a li\xEAn k\u1EBFt"),this.render_cost_items(e.cost_items||[]),this.render_allocation_table(),this.render_audit_checks(e.audit_checks||[]),this.render_export_profitability(e)}render_export_profitability(e){var c,o,r,u,h,d,v,_,k,x;if((e.case_type||"").toLowerCase()!=="export"){this.$el("#tcd-export-profitability-box").hide();return}let t=e.export_profitability||{},i=Number((r=(o=(c=t.export_revenue)!=null?c:e.export_revenue)!=null?o:e.po_value)!=null?r:0),n=Number((h=(u=t.export_cogs)!=null?u:e.export_cogs)!=null?h:0),s=Number((_=(v=(d=t.export_logistics_cost)!=null?d:e.export_logistics)!=null?v:e.actual_cost)!=null?_:0),a=Number((k=t.export_net_profit)!=null?k:i-n-s),l=Number((x=t.export_net_margin_pct)!=null?x:i>0?(a/i*100).toFixed(1):0);this.$el("#tcd-export-profitability-box").html(`
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                <span style="font-size: 12.5px; font-weight: 700; color: #0f172a;"><i class="fa fa-bar-chart" style="color: #059669;"></i> Hi\u1EC7u Qu\u1EA3 L\xF4 Xu\u1EA5t Kh\u1EA9u (Export Margin)</span>
                <span class="delay-tag-ontime">${l>=0?"+":""}${l}% Bi\xEAn L\u1EE3i Nhu\u1EADn</span>
            </div>
            <table class="table tc-table" style="margin-bottom: 0;">
                <tr><td class="label-col">Doanh thu xu\u1EA5t kh\u1EA9u:</td><td class="val-col text-right">$${i.toLocaleString("en-US",{minimumFractionDigits:2})}</td></tr>
                <tr><td class="label-col">Gi\xE1 v\u1ED1n h\xE0ng b\xE1n (COGS):</td><td class="val-col text-right">$${n.toLocaleString("en-US",{minimumFractionDigits:2})}</td></tr>
                <tr><td class="label-col">Chi ph\xED logistics xu\u1EA5t kh\u1EA9u:</td><td class="val-col text-right">$${s.toLocaleString("en-US",{minimumFractionDigits:2})}</td></tr>
                <tr style="border-top: 1px solid #e2e8f0; font-weight: 700;">
                    <td class="label-col" style="color: #059669;">L\u1EE3i nhu\u1EADn thu\u1EA7n th\u1EF1c t\u1EBF:</td>
                    <td class="val-col text-right" style="color: #059669; font-size: 13.5px;">$${a.toLocaleString("en-US",{minimumFractionDigits:2})}</td>
                </tr>
            </table>
        `).show()}render_cost_items(e){if(!e||!e.length){this.$el("#tcd-cost-items-tbody").html('<tr><td colspan="7" class="text-center" style="color:#64748b; padding:16px;">Ch\u01B0a c\xF3 d\xF2ng chi ph\xED n\xE0o \u0111\u01B0\u1EE3c ghi nh\u1EADn cho h\u1ED3 s\u01A1 n\xE0y.</td></tr>');return}let t="";e.forEach(i=>{let n=Number(i.est||0),s=Number(i.act||0),a=s-n,l=a>0?"+":"",c=a>0?"tcd-var-positive":a<0?"tcd-var-negative":"tcd-var-zero";t+=`
                <tr>
                    <td style="font-weight: 600; color: #0f172a;">${i.type}</td>
                    <td style="color: #475569;">${i.supplier}</td>
                    <td><span style="font-family: monospace; font-size: 12px; color: #0369a1; background: #f0f9ff; padding: 2px 6px; border-radius: 4px; display: inline-block;">${i.inv_no}</span></td>
                    <td class="text-right" style="color: #64748b;">$${n.toLocaleString("en-US",{minimumFractionDigits:2})}</td>
                    <td class="text-right" style="font-weight: 600; color: #0f172a;">$${s.toLocaleString("en-US",{minimumFractionDigits:2})}</td>
                    <td class="text-right ${c}">${l}$${a.toLocaleString("en-US",{minimumFractionDigits:2})}</td>
                    <td class="text-center">
                        <span class="delay-tag-ontime" style="font-size: 11px;">${i.status}</span>
                    </td>
                </tr>
            `}),this.$el("#tcd-cost-items-tbody").html(t)}render_allocation_table(){let e=this.get_active_case_data();if(!e||!e.items_to_allocate||!e.items_to_allocate.length){this.$el("#tcd-allocation-tbody").html('<tr><td colspan="7" class="text-center" style="color:#64748b; padding:16px;">Ch\u01B0a c\xF3 danh m\u1EE5c h\xE0ng h\xF3a (PO/PR/SO) \u0111\u1EC3 m\xF4 ph\u1ECFng ph\xE2n b\u1ED5 Landed Cost.</td></tr>');return}let t=Number(e.actual_cost||0),i=this.calculate_allocation(e.items_to_allocate,t,this.currentRule),n="";i.forEach(s=>{n+=`
                <tr>
                    <td style="font-weight: 700; color: #0284c7;">${s.item_code}</td>
                    <td style="color: #334155;">${s.name}</td>
                    <td class="text-center" style="font-weight: 600;">${Number(s.qty||0).toLocaleString()}</td>
                    <td class="text-right">$${Number(s.unit_price||0).toFixed(2)}</td>
                    <td class="text-right" style="color: #0284c7; font-weight: 600;">+$${Number(s.allocated_cost||0).toFixed(2)}</td>
                    <td class="text-right" style="font-weight: 700; color: #059669;">$${Number(s.landed_unit_cost||0).toFixed(2)}</td>
                    <td class="text-center" style="color: #d97706; font-weight: 600;">+${s.pct_increase}%</td>
                </tr>
            `}),this.$el("#tcd-allocation-tbody").html(n)}calculate_allocation(e,t,i){let n=[];i==="weight"?n=e.map(o=>o.weight*o.qty):i==="value"?n=e.map(o=>o.unit_price*o.qty):i==="qty"?n=e.map(o=>o.qty):i==="volume"&&(n=e.map(o=>o.volume*o.qty));let s=n.reduce((o,r)=>o+r,0)||1,a=[],l=0;for(let o=0;o<e.length;o++){let r=n[o]/s*t,u=Math.round(r*100)/100;a.push(u),l+=u}let c=Math.round((t-l)*100)/100;if(Math.abs(c)>1e-4&&a.length>0){let o=0;for(let r=1;r<a.length;r++)a[r]>a[o]&&(o=r);a[o]=Math.round((a[o]+c)*100)/100}return e.map((o,r)=>{let u=a[r],h=Math.round((o.unit_price+u/o.qty)*100)/100,d=o.unit_price*o.qty,v=d>0?(u/d*100).toFixed(1):0;return ee(Z({},o),{allocated_cost:u,landed_unit_cost:h,pct_increase:v})})}render_audit_checks(e){let t="";e.forEach(i=>{t+=`
                <div class="hub-exception-card" style="border-left: 4px solid ${i.border||"#10b981"};">
                    <div class="exception-card-header">
                        <span class="exception-title" style="color: #0f172a; font-weight: 600;">${i.title}</span>
                        <span class="${i.status_class||"delay-tag-ontime"}">${i.status}</span>
                    </div>
                    <div class="exception-card-body">${i.desc}</div>
                </div>
            `}),this.$el("#tcd-audit-list").html(t)}},G=class{constructor(e){this.wrapper=e,this.currentCaseId="",this.sessionId=null,this.activeRequestId=null,this.activeMsgId=null,this.activePollTimer=null,this.activeElapsedTimer=null,this.forceNextNewQuestion=!1,this.realtimeBound=!1,this.sessionsCache=[],this.attachments=[],this.attachmentOptions={cases:[],shipments:[],scopes:[]},this.attachTab="cases",this.attachSearch="",this.pendingQuestions=[],this.activeQuestion=""}$root(){return this.wrapper?$(this.wrapper):$(document)}$el(e){return this.wrapper?$(this.wrapper).find(e):$(e)}get_user_initial(){try{let e=typeof frappe!="undefined"&&frappe.session&&(frappe.session.user_fullname||frappe.session.user)||"U";return String(e).trim().charAt(0).toUpperCase()||"U"}catch(e){return"U"}}init(){this.enhance_layout_dom(),this.bind_events(),this.bind_realtime_progress(),this.load_copilot_context()}enhance_layout_dom(){let e=this.$el(".lw-copilot-title-group");e.length&&!this.$el("#copilot-btn-toggle-sidebar").length&&e.prepend(`
                <button type="button" id="copilot-btn-toggle-sidebar" class="lw-btn-sidebar-toggle" title="\u1EA8n / Hi\u1EC7n danh s\xE1ch h\u1ED9i tho\u1EA1i">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
                        <line x1="9" y1="3" x2="9" y2="21"></line>
                    </svg>
                </button>
            `),this.$el(".lw-model-tag").remove();let t=this.$el(".lw-copilot-actions");t.length&&t.empty().hide(),this.$el(".lw-copilot-disclaimer").text("Logistics AI Copilot \xB7 Tra c\u1EE9u Bi\u1EC3u thu\u1EBF HS & D\u1EEF li\u1EC7u ERPNext"),this.$el(".lw-kb-status-link").attr("href","/desk/logistics-wizard/rag-knowledge-base#knowledge");let i=this.$el(".lw-copilot-input-area");i.length&&(i.find("#copilot-followup-banner").remove(),this.$el("#copilot-clarify-dock").length||i.prepend(`
                    <div id="copilot-clarify-dock" class="lw-clarify-dock" style="display:none;">
                        <button type="button" id="copilot-btn-force-new-q" class="lw-clarify-close-x" title="\u0110\xF3ng c\xE2u h\u1ECFi b\u1ED5 sung">&times;</button>
                        <div id="copilot-clarify-questions" class="lw-clarify-dock-body"></div>
                    </div>
                    <div id="copilot-attachments-bar" class="lw-attachments-bar" style="display:none;"></div>
                `));let n=this.$el(".lw-copilot-input-box");n.length&&!this.$el("#copilot-btn-attach").length&&n.prepend(`
                <div class="lw-attach-wrap">
                    <button type="button" id="copilot-btn-attach" class="lw-btn-attach" title="\u0110\xEDnh k\xE8m H\u1ED3 s\u01A1, V\u1EADn \u0111\u01A1n (Shipment), Chi ph\xED cho AI Agent">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
                            <line x1="12" y1="5" x2="12" y2="19"></line>
                            <line x1="5" y1="12" x2="19" y2="12"></line>
                        </svg>
                    </button>
                    <div id="copilot-attach-popover" class="lw-attach-popover" style="display:none;">
                        <div class="lw-attach-pop-head">
                            <div class="lw-attach-pop-title">\u0110\xEDnh k\xE8m d\u1EEF li\u1EC7u cho AI Agent</div>
                            <input type="text" id="copilot-attach-search" class="lw-attach-search" placeholder="T\xECm m\xE3 h\u1ED3 s\u01A1, s\u1ED1 v\u1EADn \u0111\u01A1n, h\xE3ng t\xE0u...">
                        </div>
                        <div class="lw-attach-tabs">
                            <button type="button" class="lw-attach-tab active" data-tab="cases">H\u1ED3 s\u01A1</button>
                            <button type="button" class="lw-attach-tab" data-tab="shipments">V\u1EADn \u0111\u01A1n</button>
                            <button type="button" class="lw-attach-tab" data-tab="scopes">Ph\u1EA1m vi</button>
                        </div>
                        <div id="copilot-attach-list" class="lw-attach-list">
                            <div class="lw-attach-empty">\u0110ang t\u1EA3i d\u1EEF li\u1EC7u...</div>
                        </div>
                    </div>
                </div>
            `);let s=this.$el(".lw-starter-cards-grid");s.length&&s.html(`
                <div class="lw-starter-card" data-prompt="\xF4 t\xF4 Vinfast VF9 c\xF3 m\xE3 HS bao nhi\xEAu?">
                    <div class="lw-card-icon icon-blue">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>
                    </div>
                    <div class="lw-card-title">Tra c\u1EE9u M\xE3 HS & \u0110\u1ED1i chi\u1EBFu Top 3</div>
                    <div class="lw-card-desc">Ph\xE2n lo\u1EA1i \xF4 t\xF4 \u0111i\u1EC7n VinFast VF9 theo Th\xF4ng t\u01B0 31/2022/TT-BTC, b\u1ED5 sung th\xF4ng s\u1ED1 v\xE0 so s\xE1nh Kh\u1EDBp / Ch\u01B0a kh\u1EDBp.</div>
                </div>
                <div class="lw-starter-card" data-prompt="Ph\xE2n t\xEDch sai l\u1EC7ch chi ph\xED th\u1EF1c t\u1EBF c\u1EE7a h\u1ED3 s\u01A1 hi\u1EC7n t\u1EA1i">
                    <div class="lw-card-icon icon-emerald">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="1" x2="12" y2="23"></line><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path></svg>
                    </div>
                    <div class="lw-card-title">Ph\xE2n t\xEDch sai l\u1EC7ch Landed Cost</div>
                    <div class="lw-card-desc">B\u1EA5m n\xFAt + \u0111\u1EC3 \u0111\xEDnh k\xE8m H\u1ED3 s\u01A1 ho\u1EB7c V\u1EADn \u0111\u01A1n, \u0111\u1ED1i chi\u1EBFu chi ph\xED d\u1EF1 to\xE1n v\xE0 th\u1EF1c t\u1EBF tr\u1EF1c ti\u1EBFp t\u1EEB MariaDB.</div>
                </div>
                <div class="lw-starter-card" data-prompt="Theo Th\xF4ng t\u01B0 85/2026/TT-BTC, m\xE1y m\xF3c thi\u1EBFt b\u1ECB th\xE1o r\u1EDDi ho\u1EB7c ch\u01B0a l\u1EAFp r\xE1p \u0111\u01B0\u1EE3c ph\xE2n lo\u1EA1i theo quy t\u1EAFc n\xE0o?">
                    <div class="lw-card-icon icon-cyan">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"></polygon></svg>
                    </div>
                    <div class="lw-card-title">Th\xF4ng t\u01B0 85/2026/TT-BTC & GIR 2(a)</div>
                    <div class="lw-card-desc">Quy t\u1EAFc ph\xE2n lo\u1EA1i m\xE1y m\xF3c th\xE1o r\u1EDDi (CKD/SKD) v\xE0 quy tr\xECnh tr\u1EEB l\xF9i h\u1EA3i quan.</div>
                </div>
                <div class="lw-starter-card" data-prompt="Gi\u1EA3i th\xEDch Ch\xFA gi\u1EA3i 4 v\xE0 5 Ph\u1EA7n XVI v\u1EC1 ph\xE2n lo\u1EA1i t\u1ED5 h\u1EE3p thi\u1EBFt b\u1ECB m\xE1y m\xF3c li\xEAn k\u1EBFt ch\u1EE9c n\u0103ng">
                    <div class="lw-card-icon icon-amber">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"></path><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"></path></svg>
                    </div>
                    <div class="lw-card-title">Ch\xFA gi\u1EA3i Ph\u1EA7n XVI & Bi\u1EC3u thu\u1EBF</div>
                    <div class="lw-card-desc">Ch\xFA gi\u1EA3i 4 & 5 Ph\u1EA7n XVI v\u1EC1 t\u1ED5 h\u1EE3p thi\u1EBFt b\u1ECB li\xEAn k\u1EBFt ch\u1EE9c n\u0103ng v\xE0 c\u0103n c\u1EE9 ph\xE1p l\xFD.</div>
                </div>
            `)}update_session_badge(){let e=this.$el("#copilot-session-mem-badge .lw-mem-text");if(!e.length)return;let t=this.sessionId?String(this.sessionId).slice(-5):"M\u1EDBi",i=this.attachments.length;e.text(i>0?`Phi\xEAn #${t} \xB7 ${i} ng\u1EEF c\u1EA3nh`:`B\u1ED9 nh\u1EDB ri\xEAng \xB7 #${t}`)}load_attachment_options(e){let t=this;typeof frappe=="undefined"||!frappe.call||frappe.call({method:"logistics_wizard.api.get_copilot_attachment_options",silent:!0,callback:function(i){i&&i.message&&i.message.success&&(t.attachmentOptions={cases:Array.isArray(i.message.cases)?i.message.cases:[],shipments:Array.isArray(i.message.shipments)?i.message.shipments:[],scopes:Array.isArray(i.message.scopes)?i.message.scopes:[]},t.render_attach_popover(),typeof e=="function"&&e(t.attachmentOptions))}})}is_attached(e,t){return this.attachments.some(i=>i.type===e&&i.id===t)}toggle_attachment(e){if(!e||!e.type||!e.id)return;let t=this.attachments.findIndex(n=>n.type===e.type&&n.id===e.id);t>=0?this.attachments.splice(t,1):(e.type==="case"&&(this.attachments=this.attachments.filter(n=>n.type!=="case")),this.attachments.push({type:e.type,id:e.id,label:e.label||e.id,case_id:e.case_id||(e.type==="case"?e.id:"")}));let i=this.attachments.find(n=>n.type==="case")||this.attachments.find(n=>n.case_id);this.currentCaseId=i?i.case_id||i.id:"",this.render_attachments_bar(),this.render_attach_popover(),this.update_session_badge()}render_attachments_bar(){let e=this.$el("#copilot-attachments-bar");if(!e.length)return;if(!this.attachments.length){e.hide().empty();return}let t={case:{tag:"H\u1ED3 s\u01A1",cls:"chip-case"},shipment:{tag:"V\u1EADn \u0111\u01A1n",cls:"chip-shipment"},scope:{tag:"Ph\u1EA1m vi",cls:"chip-scope"}},i=this.attachments.map(s=>{let a=t[s.type]||{tag:"Ng\u1EEF c\u1EA3nh",cls:"chip-scope"};return`
                <span class="lw-attach-chip ${a.cls}">
                    <span class="lw-attach-chip-tag">${a.tag}</span>
                    <span class="lw-attach-chip-lbl" title="${frappe.utils.escape_html(s.label)}">${frappe.utils.escape_html(s.label)}</span>
                    <button type="button" class="lw-attach-chip-rm" data-type="${frappe.utils.escape_html(s.type)}" data-id="${frappe.utils.escape_html(s.id)}" title="G\u1EE1 \u0111\xEDnh k\xE8m">&times;</button>
                </span>
            `}).join(""),n=this.attachments.length>1?'<button type="button" id="copilot-btn-clear-attachments" class="lw-attach-clear-all">G\u1EE1 t\u1EA5t c\u1EA3</button>':"";e.html(`<span class="lw-attach-bar-prefix">\u0110\xEDnh k\xE8m g\u1EEDi Agent:</span>${i}${n}`).show()}render_attach_popover(){let e=this.$el("#copilot-attach-list");if(!e.length)return;let t=this.attachTab||"cases",i=(this.attachSearch||"").toLowerCase().trim(),n=this.attachmentOptions&&this.attachmentOptions[t]||[],s=i?n.filter(l=>`${l.id||""} ${l.label||""} ${l.sublabel||l.meta||""}`.toLowerCase().includes(i)):n;if(!s.length){e.html('<div class="lw-attach-empty">Kh\xF4ng t\xECm th\u1EA5y m\u1EE5c ph\xF9 h\u1EE3p.</div>');return}let a=s.map(l=>{let c=this.is_attached(l.type,l.id),o=l.sublabel||l.meta||"",r=frappe.utils.escape_html(JSON.stringify({type:l.type,id:l.id,label:l.label||l.id,case_id:l.case_id||(l.type==="case"?l.id:"")}));return`
                <button type="button" class="lw-attach-option${c?" is-selected":""}" data-item="${r}">
                    <div class="lw-attach-opt-main">
                        <span class="lw-attach-opt-title">${frappe.utils.escape_html(l.label||l.id)}</span>
                        ${o?`<span class="lw-attach-opt-sub">${frappe.utils.escape_html(o)}</span>`:""}
                    </div>
                    <span class="lw-attach-opt-check">${c?"\u2713":"+"}</span>
                </button>
            `}).join("");e.html(a)}suggest_chips_for_question(e){let t=String(e||"").toLowerCase(),i=[];return(t.includes("nguy\xEAn chi\u1EBFc")||t.includes("khung g\u1EA7m")||t.includes("r\u1EDDi")||t.includes("l\u1EAFp r\xE1p")||t.includes("tr\u1EA1ng th\xE1i")||t.includes("ckd"))&&i.push("Xe nguy\xEAn chi\u1EBFc ho\xE0n ch\u1EC9nh (CBU)","B\u1ED9 linh ki\u1EC7n th\xE1o r\u1EDDi (CKD)","Khung g\u1EA7m l\u1EAFp \u0111\u1ED9ng c\u01A1"),(t.includes("ch\u1ED7")||t.includes("ng\u01B0\u1EDDi")||t.includes("h\xE0nh kh\xE1ch"))&&i.push("7 ch\u1ED7 ng\u1ED3i (k\u1EC3 c\u1EA3 l\xE1i xe)","5 ch\u1ED7 ng\u1ED3i (k\u1EC3 c\u1EA3 l\xE1i xe)","T\u1EEB 10 ch\u1ED7 ng\u1ED3i tr\u1EDF l\xEAn"),(t.includes("khoang ch\u1EDF h\xE0nh l\xFD")||t.includes("sedan")||t.includes("van")||t.includes("ki\u1EC3u d\xE1ng")||t.includes("th\u1EC3 thao"))&&i.push("SUV / Station wagon (c\xF3 khoang ch\u1EDF h\xE0nh l\xFD chung, kh\xF4ng ph\u1EA3i Sedan/Van)","\xD4 t\xF4 ki\u1EC3u Sedan","\xD4 t\xF4 van / ch\u1EDF h\xE0ng"),(t.includes("\u0111\u1ED9ng c\u01A1")||t.includes("\u0111i\u1EC7n")||t.includes("nhi\xEAn li\u1EC7u")||t.includes("hybrid")||t.includes("x\u0103ng"))&&i.push("Ch\u1EA1y thu\u1EA7n \u0111i\u1EC7n (BEV)","Hybrid x\u0103ng-\u0111i\u1EC7n (PHEV/HEV)","\u0110\u1ED9ng c\u01A1 \u0111\u1ED1t trong (x\u0103ng/diesel)"),(t.includes("m\u1EDBi")||t.includes("qua s\u1EED d\u1EE5ng")||t.includes("t\xECnh tr\u1EA1ng"))&&i.push("M\u1EDBi 100%","\u0110\xE3 qua s\u1EED d\u1EE5ng"),(t.includes("c\xF4ng su\u1EA5t")||t.includes("dung t\xEDch")||t.includes("xi lanh"))&&i.push("\u0110\u1ED9ng c\u01A1 \u0111i\u1EC7n thu\u1EA7n (kh\xF4ng c\xF3 dung t\xEDch xi-lanh)","Dung t\xEDch d\u01B0\u1EDBi 1.500 cc","Dung t\xEDch tr\xEAn 2.000 cc"),Array.from(new Set(i)).slice(0,3)}render_user_message_html(e){let t=String(e||"").trim();if(t.startsWith("[B\u1ED5 sung th\xF4ng tin]")){let i=t.split(`
`).slice(1),n=[],s="",a=[];if(i.forEach(l=>{let c=l.trim();if(!!c)if(c.startsWith("\u2022 C\xE2u h\u1ECFi:"))s=c.replace(/^•\s*Câu hỏi:\s*/,"").trim();else if(c.startsWith("\u21B3 Tr\u1EA3 l\u1EDDi:")){let o=c.replace(/^↳\s*Trả lời:\s*/,"").trim();n.push({q:s,ans:o}),s=""}else a.push(c)}),n.length>0){let l=n.map((o,r)=>`
                    <div class="lw-qa-row">
                        ${o.q?`<div class="lw-qa-q">${n.length>1?`<span class="lw-qa-idx">${r+1}</span>`:""}${frappe.utils.escape_html(o.q)}</div>`:""}
                        <div class="lw-qa-a"><span class="lw-qa-arrow">\u21B3</span><span>${frappe.utils.escape_html(o.ans)}</span></div>
                    </div>
                `).join(""),c=a.length?`<div class="lw-qa-extra">${frappe.utils.escape_html(a.join(`
`)).replace(/\n/g,"<br>")}</div>`:"";return`
                    <div class="lw-qa-summary-card">
                        <div class="lw-qa-head">
                            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#0284c7" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>
                            <span>Th\xF4ng tin \u0111\xE3 b\u1ED5 sung</span>
                        </div>
                        <div class="lw-qa-list">${l}</div>
                        ${c}
                    </div>
                `}}return`<div class="lw-chat-text">${frappe.utils.escape_html(t).replace(/\n/g,"<br>")}</div>`}update_followup_banner(e){this.update_clarification_dock(e)}sync_send_button_state(){let e=(this.$el("#copilot-input-textarea").val()||"").trim(),t=Array.isArray(this.clarifyState)&&this.clarifyState.some(i=>String(i.value||"").trim().length>0);this.$el("#copilot-btn-send").prop("disabled",!(e.length>0||t))}render_clarification_dock(){let e=this.$el("#copilot-clarify-questions");if(!e.length||!Array.isArray(this.clarifyState)||!this.clarifyState.length)return;let t=this.clarifyState.length,i=Math.max(0,Math.min(this.clarifyStep||0,t-1));this.clarifyStep=i;let n=this.clarifyState[i],s="";t>1&&(s=`
                <div class="lw-ag-stepper-bar">
                    <div class="lw-ag-step-pills">${this.clarifyState.map((h,d)=>{let v=String(h.value||"").trim().length>0;return`<button type="button" class="lw-ag-step-pill${d===i?" is-active":""}${v?" is-done":""}" data-step="${d}">${d+1}${v?" \u2713":""}</button>`}).join("")}</div>
                    <div class="lw-ag-step-nav">
                        <span class="lw-ag-step-counter">C\xE2u ${i+1} / ${t}</span>
                        <button type="button" class="lw-ag-nav-btn" data-dir="-1" ${i===0?"disabled":""} title="C\xE2u tr\u01B0\u1EDBc">\u2039</button>
                        <button type="button" class="lw-ag-nav-btn" data-dir="1" ${i===t-1?"disabled":""} title="C\xE2u sau">\u203A</button>
                    </div>
                </div>
            `);let a=n.options.map((u,h)=>`
                <button type="button" class="lw-ag-opt-row${n.mode==="preset"&&n.value===u?" is-selected":""}" data-step="${i}" data-val="${frappe.utils.escape_html(u)}">
                    <span class="lw-ag-opt-num">${h+1}</span>
                    <span class="lw-ag-radio" aria-hidden="true"></span>
                    <span class="lw-ag-opt-text">${frappe.utils.escape_html(u)}</span>
                </button>
            `).join(""),l=n.options.length+1,c=n.mode==="other"&&String(n.value||"").trim().length>0,o=n.mode==="other"?n.value:"",r=n.options.length>0?"Kh\xE1c \u2014 nh\u1EADp c\xE2u tr\u1EA3 l\u1EDDi c\u1EE7a b\u1EA1n...":"Nh\u1EADp c\xE2u tr\u1EA3 l\u1EDDi c\u1EE7a b\u1EA1n...";e.html(`
            ${s}
            <div class="lw-ag-question-text">${frappe.utils.escape_html(n.question)}</div>
            <div class="lw-ag-options">
                ${a}
                <div class="lw-ag-opt-row lw-ag-opt-other${c?" is-selected":""}" data-step="${i}">
                    <span class="lw-ag-opt-num">${l}</span>
                    <span class="lw-ag-radio" aria-hidden="true"></span>
                    <input
                        type="text"
                        id="copilot-clarify-ans-${i}"
                        class="lw-ag-other-input"
                        data-step="${i}"
                        value="${frappe.utils.escape_html(o)}"
                        placeholder="${r}"
                        autocomplete="off"
                    />
                </div>
            </div>
        `),this.sync_send_button_state()}update_clarification_dock(e){let t=this.$el("#copilot-clarify-dock");if(!t.length)return;let i=e&&e.active_question||"",n=e&&Array.isArray(e.pending_questions)?e.pending_questions.filter(Boolean):[];this.activeQuestion=i,this.pendingQuestions=n,n.length>0&&!this.forceNextNewQuestion?(this.clarifyState=n.map(s=>({question:String(s).trim(),options:this.suggest_chips_for_question(s),mode:"",value:""})),this.clarifyStep=0,this.render_clarification_dock(),t.slideDown(150,()=>{this.clarifyState[0].options.length||this.$el("#copilot-clarify-ans-0").focus(),this.scroll_to_bottom()}),this.$el("#copilot-input-textarea").attr("placeholder","Nh\u1EADp th\xEAm ghi ch\xFA (tu\u1EF3 ch\u1ECDn) ho\u1EB7c b\u1EA5m n\xFAt g\u1EEDi b\xEAn ph\u1EA3i...")):(this.clarifyState=[],this.clarifyStep=0,t.slideUp(120),this.$el("#copilot-clarify-questions").empty(),this.$el("#copilot-input-textarea").attr("placeholder","H\u1ECFi AI Copilot v\u1EC1 m\xE3 HS, Th\xF4ng t\u01B0 85, Landed Cost... B\u1EA5m + \u0111\u1EC3 \u0111\xEDnh k\xE8m H\u1ED3 s\u01A1 / V\u1EADn \u0111\u01A1n")),this.sync_send_button_state()}submit_active_input(){let e=(Array.isArray(this.clarifyState)?this.clarifyState:[]).filter(n=>String(n.value||"").trim().length>0).map(n=>({q:n.question,ans:String(n.value).trim()})),t=(this.$el("#copilot-input-textarea").val()||"").trim(),i="";if(e.length>0){let n=["[B\u1ED5 sung th\xF4ng tin]"];e.forEach(s=>{n.push(`\u2022 C\xE2u h\u1ECFi: ${s.q}`),n.push(`\u21B3 Tr\u1EA3 l\u1EDDi: ${s.ans}`)}),t&&n.push(t),i=n.join(`
`),this.clarifyState=[],this.clarifyStep=0,this.$el("#copilot-clarify-dock").slideUp(120),this.$el("#copilot-clarify-questions").empty()}else i=t;i&&this.send_message(i)}update_live_stepper(e,t){if(!e||!e.length||!t)return;let i=t.toLowerCase(),n=0;i.includes("proof contract")||i.includes("t\u1ED5ng h\u1EE3p")||i.includes("ho\xE0n t\u1EA5t")?n=3:i.includes("cascade")||i.includes("\u0111\xF3ng g\xF3i")||i.includes("\u0111\u1ED3 th\u1ECB")?n=2:(i.includes("truy xu\u1EA5t")||i.includes("l\u1EADp k\u1EBF ho\u1EA1ch")||i.includes("mariadb")||i.includes("cache"))&&(n=1),e.find(".lw-step-node").each(function(s){$(this).toggleClass("done",s<n).toggleClass("active",s===n)})}bind_realtime_progress(){if(this.realtimeBound||typeof frappe=="undefined"||!frappe.realtime||!frappe.realtime.on)return;let e=this;frappe.realtime.on("copilot_progress",function(t){if(!t||!e.activeRequestId||t.request_id!==e.activeRequestId||!e.activeMsgId)return;let i=e.$el(`#${e.activeMsgId}`);if(!i.length)return;let n=t.step||"",s=frappe.utils.escape_html(n);if(s){i.find(".lw-thinking-header span.lw-thinking-title-txt").text(n),e.update_live_stepper(i,n);let a=i.find(".lw-live-progress-log");a.length&&!a.text().includes(n)&&(a.append(`<div>\u2022 ${s}</div>`),e.scroll_to_bottom())}}),this.realtimeBound=!0}format_relative_time(e){if(!e)return"";try{let t=new Date(String(e).replace(" ","T"));if(isNaN(t.getTime()))return"";let i=Math.floor((Date.now()-t.getTime())/6e4);if(i<1)return"V\u1EEBa xong";if(i<60)return`${i}p tr\u01B0\u1EDBc`;let n=Math.floor(i/60);return n<24?`${n}g tr\u01B0\u1EDBc`:t.toLocaleDateString("vi-VN",{day:"2-digit",month:"2-digit"})}catch(t){return""}}load_sessions_list(e,t){let i=this;typeof frappe=="undefined"||!frappe.call||frappe.call({method:"logistics_wizard.api.list_copilot_sessions",args:{limit:25,search:e||void 0},silent:!0,callback:function(n){let s=i.$el("#copilot-sessions-list"),a=n&&n.message&&Array.isArray(n.message.sessions)?n.message.sessions:[];if(i.sessionsCache=a,s.length)if(!a.length)s.html(`
                            <div class="lw-session-group-title">L\u1ECBch s\u1EED h\u1ED9i tho\u1EA1i</div>
                            <div class="lw-session-empty">Ch\u01B0a c\xF3 phi\xEAn h\u1ED9i tho\u1EA1i n\xE0o.<br/>B\u1EAFt \u0111\u1EA7u c\xE2u h\u1ECFi \u0111\u1EA7u ti\xEAn \u1EDF khung b\xEAn ph\u1EA3i.</div>
                        `);else{let l={DEEP_RAG:'<span class="lw-sess-tag tag-rag">RAG</span>',ERP_DATA:'<span class="lw-sess-tag tag-erp">ERP</span>',HYBRID_ERP_RAG:'<span class="lw-sess-tag tag-hybrid">Hybrid</span>',DIRECT_CHAT:'<span class="lw-sess-tag tag-chat">Chat</span>'},c=a.map(o=>{let r=i.sessionId&&o.session_id===i.sessionId,u=frappe.utils.escape_html(o.session_title||o.session_id),h=frappe.utils.escape_html(i.format_relative_time(o.last_active_at)),d=l[o.last_route]||"",v=Number(o.message_count||0);return`
                                <div class="lw-session-item${r?" active":""}" data-session-id="${frappe.utils.escape_html(o.session_id)}" data-case-id="${frappe.utils.escape_html(o.case_id||"")}">
                                    <div class="lw-session-info">
                                        <span class="lw-session-title" title="${u}">${u}</span>
                                        <div class="lw-session-meta">
                                            ${d}
                                            <span class="lw-session-time">${h}${v?" \xB7 "+v+" tin":""}</span>
                                        </div>
                                    </div>
                                    <button type="button" class="lw-session-del-btn" data-session-id="${frappe.utils.escape_html(o.session_id)}" title="X\xF3a phi\xEAn n\xE0y">&times;</button>
                                </div>
                            `}).join("");s.html(`<div class="lw-session-group-title">H\u1ED9i tho\u1EA1i g\u1EA7n \u0111\xE2y (${a.length})</div>${c}`)}typeof t=="function"&&t(a)}})}load_session_history(e,t){let i=this;typeof frappe=="undefined"||!frappe.call||frappe.call({method:"logistics_wizard.api.get_copilot_session",args:{case_id:t?void 0:e||void 0,session_id:t||void 0},callback:function(n){if(n&&n.message&&n.message.success){i.sessionId=n.message.session_id||null,i.forceNextNewQuestion=!1;let s=n.message.working_state||{},a=s&&s.last_facts||{};Array.isArray(a.attachments)?i.attachments=a.attachments.map(u=>({type:u.type,id:u.id,label:u.label||u.id,case_id:u.case_id||""})):n.message.case_id?i.attachments=[{type:"case",id:n.message.case_id,label:n.message.case_id,case_id:n.message.case_id}]:i.attachments=[];let l=i.attachments.find(u=>u.type==="case")||i.attachments.find(u=>u.case_id);i.currentCaseId=l?l.case_id||l.id:n.message.case_id||"",i.render_attachments_bar(),i.render_attach_popover(),i.update_session_badge(),i.update_clarification_dock(s);let c=Array.isArray(n.message.messages)?n.message.messages:[],o=i.$el("#copilot-chat-history");o.empty();let r=frappe.utils.escape_html(i.get_user_initial());c.length>0?(i.$el(".lw-copilot-welcome-box").hide(),c.forEach((u,h)=>{if(u.role==="user")o.append(`
                                    <div class="lw-chat-message lw-chat-user">
                                        <div class="lw-chat-avatar" title="Ng\u01B0\u1EDDi d\xF9ng">${r}</div>
                                        <div class="lw-chat-bubble">
                                            ${i.render_user_message_html(u.content||"")}
                                        </div>
                                    </div>
                                `);else{let d="ai-hist-"+h+"-"+Date.now()+"-"+Math.random().toString(36).slice(2,5);o.append(`
                                    <div class="lw-chat-message lw-chat-assistant" id="${d}">
                                        <div class="lw-chat-avatar">
                                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                                                <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
                                            </svg>
                                        </div>
                                        <div class="lw-chat-bubble"></div>
                                    </div>
                                `),i.render_assistant_response(d,{answer:u.content,thinking:u.thinking,sources:u.sources,route:u.route,route_confidence:u.confidence,turn_action:u.turn_action,cache_hit:u.cache_hit,elapsed_ms:u.elapsed_ms})}}),i.scroll_to_bottom()):i.$el(".lw-copilot-welcome-box").show(),i.$el(".lw-session-item").removeClass("active"),i.sessionId&&i.$el(`.lw-session-item[data-session-id="${i.sessionId}"]`).addClass("active")}}})}load_copilot_context(){let e=this;typeof frappe=="undefined"||!frappe.call||(e.load_attachment_options(),e.update_session_badge(),e.load_sessions_list(null,function(t){e.sessionId?e.load_session_history(null,e.sessionId):Array.isArray(t)&&t.length>0&&Number(t[0].message_count||0)>0?(e.sessionId=t[0].session_id,e.load_session_history(null,e.sessionId)):(e.sessionId=null,e.currentCaseId="",e.attachments=[],e.render_attachments_bar(),e.update_session_badge(),e.update_clarification_dock(null))}),frappe.call({method:"logistics_wizard.api.get_rag_dashboard_metrics",args:{time_range:"7d",domain:"all"},callback:function(t){if(t&&t.message&&t.message.success&&t.message.data){let i=t.message.data,n=Number(i.active_chunks_count||i.live_chunks_count||0).toLocaleString("vi-VN"),s=Number(i.corpus_docs_count||i.committed_docs_count||0).toLocaleString("vi-VN");e.$el("#copilot-rag-status-text, .lw-kb-status-link .lw-status-text").html(`<strong>RAG Corpus:</strong> ${n} Chunks (${s} v\u0103n b\u1EA3n)`)}}}))}on_tab_shown(e){e&&e.case_id&&this.toggle_attachment({type:"case",id:e.case_id,label:e.case_id,case_id:e.case_id}),this.load_sessions_list(),this.$el("#copilot-input-textarea").focus()}clear_active_timers(){this.activePollTimer&&(clearInterval(this.activePollTimer),this.activePollTimer=null),this.activeElapsedTimer&&(clearInterval(this.activeElapsedTimer),this.activeElapsedTimer=null)}bind_events(){let e=this,t=this.$root(),i=".lwCopilot";t.off("click"+i,"#copilot-btn-toggle-sidebar").on("click"+i,"#copilot-btn-toggle-sidebar",function(){e.$el(".lw-copilot-container").toggleClass("sidebar-collapsed")}),t.off("click"+i,"#copilot-btn-attach").on("click"+i,"#copilot-btn-attach",function(s){s.stopPropagation();let a=e.$el("#copilot-attach-popover");!a.is(":visible")?(!e.attachmentOptions||!e.attachmentOptions.cases.length&&!e.attachmentOptions.shipments.length?e.load_attachment_options():e.render_attach_popover(),a.fadeIn(120,()=>e.$el("#copilot-attach-search").focus()),$(this).addClass("active")):(a.fadeOut(100),$(this).removeClass("active"))}),t.off("click"+i,"#copilot-attach-popover").on("click"+i,"#copilot-attach-popover",function(s){s.stopPropagation()}),$(document).off("click"+i).on("click"+i,function(){e.$el("#copilot-attach-popover").fadeOut(100),e.$el("#copilot-btn-attach").removeClass("active")}),t.off("click"+i,".lw-attach-tab").on("click"+i,".lw-attach-tab",function(){e.attachTab=$(this).data("tab")||"cases",e.$el(".lw-attach-tab").removeClass("active"),$(this).addClass("active"),e.render_attach_popover()}),t.off("input"+i,"#copilot-attach-search").on("input"+i,"#copilot-attach-search",function(){e.attachSearch=$(this).val()||"",e.render_attach_popover()}),t.off("click"+i,".lw-attach-option").on("click"+i,".lw-attach-option",function(){try{let s=$(this).attr("data-item"),a=JSON.parse(s);e.toggle_attachment(a)}catch(s){}}),t.off("click"+i,".lw-attach-chip-rm").on("click"+i,".lw-attach-chip-rm",function(){let s=String($(this).data("type")||""),a=String($(this).data("id")||"");e.toggle_attachment({type:s,id:a})}),t.off("click"+i,"#copilot-btn-clear-attachments").on("click"+i,"#copilot-btn-clear-attachments",function(){e.attachments=[],e.currentCaseId="",e.render_attachments_bar(),e.render_attach_popover(),e.update_session_badge()}),t.off("click"+i,".lw-ag-step-pill").on("click"+i,".lw-ag-step-pill",function(){e.clarifyStep=Number($(this).data("step")||0),e.render_clarification_dock()}),t.off("click"+i,".lw-ag-nav-btn").on("click"+i,".lw-ag-nav-btn",function(){let s=Number($(this).data("dir")||0);!s||!Array.isArray(e.clarifyState)||(e.clarifyStep=Math.max(0,Math.min(e.clarifyStep+s,e.clarifyState.length-1)),e.render_clarification_dock())}),t.off("click"+i,".lw-ag-opt-row:not(.lw-ag-opt-other)").on("click"+i,".lw-ag-opt-row:not(.lw-ag-opt-other)",function(){let s=Number($(this).data("step")||0),a=String($(this).data("val")||"").trim();if(!(!Array.isArray(e.clarifyState)||!e.clarifyState[s]||!a)&&(e.clarifyState[s].mode="preset",e.clarifyState[s].value=a,e.render_clarification_dock(),e.clarifyState.length>1)){let l=e.clarifyState.findIndex((c,o)=>o>s&&!String(c.value||"").trim());l>=0&&setTimeout(()=>{e.clarifyStep=l,e.render_clarification_dock()},180)}}),t.off("click"+i,".lw-ag-opt-other").on("click"+i,".lw-ag-opt-other",function(){$(this).find(".lw-ag-other-input").focus()}),t.off("input"+i,".lw-ag-other-input").on("input"+i,".lw-ag-other-input",function(){let s=Number($(this).data("step")||0),a=String($(this).val()||"");!Array.isArray(e.clarifyState)||!e.clarifyState[s]||(e.clarifyState[s].mode="other",e.clarifyState[s].value=a,e.$el(".lw-ag-opt-row").removeClass("is-selected"),a.trim()&&$(this).closest(".lw-ag-opt-other").addClass("is-selected"),e.sync_send_button_state())}),t.off("keydown"+i,".lw-ag-other-input").on("keydown"+i,".lw-ag-other-input",function(s){if(s.key==="Enter"){s.preventDefault();let a=Number($(this).data("step")||0);if(Array.isArray(e.clarifyState)&&e.clarifyState.length>1){let l=e.clarifyState.findIndex((c,o)=>o!==a&&!String(c.value||"").trim());if(l>=0){e.clarifyStep=l,e.render_clarification_dock();return}}e.submit_active_input()}}),t.off("click"+i,"#copilot-btn-force-new-q").on("click"+i,"#copilot-btn-force-new-q",function(){e.forceNextNewQuestion=!0,e.update_clarification_dock(null),e.$el("#copilot-input-textarea").focus()}),t.off("click"+i,".lw-btn-cancel-req").on("click"+i,".lw-btn-cancel-req",function(){let s=$(this).closest(".lw-chat-message");e.clear_active_timers(),e.activeRequestId=null,e.activeMsgId=null,s.find(".lw-chat-bubble").html('<div class="lw-cancelled-note">\u0110\xE3 h\u1EE7y ch\u1EDD ph\u1EA3n h\u1ED3i tr\xEAn giao di\u1EC7n. B\u1EA1n c\xF3 th\u1EC3 g\u1EEDi c\xE2u h\u1ECFi kh\xE1c ngay b\xE2y gi\u1EDD.</div>'),e.$el("#copilot-input-textarea").focus()}),t.off("click"+i,".lw-btn-toggle-excerpts, .lw-inline-cite-more").on("click"+i,".lw-btn-toggle-excerpts, .lw-inline-cite-more",function(){let s=$(this).closest(".lw-chat-bubble"),a=s.find(".lw-sources-excerpts-panel");if(a.length){a.slideToggle(180);let l=s.find(".lw-btn-toggle-excerpts"),c=l.attr("data-expanded")==="1";l.attr("data-expanded",c?"0":"1"),l.toggleClass("is-open",!c)}}),t.off("click"+i,".lw-btn-open-graph, .btn-copilot-view-graph").on("click"+i,".lw-btn-open-graph, .btn-copilot-view-graph",function(){window.location.href="/desk/logistics-wizard/rag-knowledge-base#graph"}),t.off("click"+i,".btn-copilot-view-kb").on("click"+i,".btn-copilot-view-kb",function(){window.location.href="/desk/logistics-wizard/rag-knowledge-base#knowledge"}),t.off("click"+i,".lw-starter-card").on("click"+i,".lw-starter-card",function(){let s=String($(this).data("prompt")||$(this).find(".lw-card-title").text().trim()),a=e.currentCaseId;a&&s.includes("h\u1ED3 s\u01A1 hi\u1EC7n t\u1EA1i")&&(s=`Ph\xE2n t\xEDch sai l\u1EC7ch chi ph\xED th\u1EF1c t\u1EBF c\u1EE7a ${a}`),e.$el("#copilot-input-textarea").val(s),e.send_message(s)}),t.off("click"+i,"#copilot-btn-send").on("click"+i,"#copilot-btn-send",function(){e.submit_active_input()}),t.off("input"+i,"#copilot-input-textarea").on("input"+i,"#copilot-input-textarea",function(){this.style.height="auto",this.style.height=Math.min(this.scrollHeight,160)+"px",e.sync_send_button_state()}),t.off("keydown"+i,"#copilot-input-textarea").on("keydown"+i,"#copilot-input-textarea",function(s){s.key==="Enter"&&!s.shiftKey&&(s.preventDefault(),e.submit_active_input())}),t.off("click"+i,"#copilot-btn-new-chat, #copilot-btn-clear").on("click"+i,"#copilot-btn-new-chat, #copilot-btn-clear",function(){e.clear_active_timers(),e.activeRequestId=null,e.activeMsgId=null,e.forceNextNewQuestion=!1,e.currentCaseId="",e.attachments=[],e.render_attachments_bar(),e.render_attach_popover(),e.update_clarification_dock(null),e.$el("#copilot-chat-history").empty(),e.$el(".lw-copilot-welcome-box").show(),e.$el("#copilot-input-textarea").val("").css("height","auto").focus(),e.$el("#copilot-btn-send").prop("disabled",!0),e.$el(".lw-session-item").removeClass("active"),typeof frappe!="undefined"&&frappe.call&&frappe.call({method:"logistics_wizard.api.reset_copilot_session",args:{session_id:e.sessionId||void 0},callback:function(s){s&&s.message&&s.message.success&&(e.sessionId=s.message.session_id||null,e.update_session_badge(),e.load_sessions_list())}})}),t.off("click"+i,".lw-session-item").on("click"+i,".lw-session-item",function(s){if($(s.target).closest(".lw-session-del-btn").length)return;let a=$(this).data("session-id");if(e.$el(".lw-session-item").removeClass("active"),$(this).addClass("active"),a)e.sessionId=a,e.load_session_history(null,a);else{let l=$(this).data("prompt")||$(this).find(".lw-session-title").text().trim();e.load_session_sample(l)}}),t.off("click"+i,".lw-session-del-btn").on("click"+i,".lw-session-del-btn",function(s){s.stopPropagation();let a=$(this).data("session-id");!a||frappe.call({method:"logistics_wizard.api.delete_copilot_session",args:{session_id:a},callback:function(l){l&&l.message&&l.message.success&&(e.sessionId===a&&(e.sessionId=null,e.currentCaseId="",e.attachments=[],e.render_attachments_bar(),e.update_clarification_dock(null),e.update_session_badge(),e.$el("#copilot-chat-history").empty(),e.$el(".lw-copilot-welcome-box").show()),e.load_sessions_list())}})});let n=null;t.off("input"+i,"#copilot-session-search").on("input"+i,"#copilot-session-search",function(){let s=$(this).val().trim();clearTimeout(n),n=setTimeout(()=>e.load_sessions_list(s),240)}),t.off("click"+i,".lw-thinking-header").on("click"+i,".lw-thinking-header",function(){$(this).next(".lw-thinking-content").slideToggle(180),$(this).toggleClass("is-open")}),t.off("click"+i,".btn-copilot-copy").on("click"+i,".btn-copilot-copy",function(){let s=$(this).closest(".lw-chat-bubble").find(".lw-chat-text").text();navigator.clipboard&&(navigator.clipboard.writeText(s),frappe.show_alert({message:__("\u0110\xE3 sao ch\xE9p c\xE2u tr\u1EA3 l\u1EDDi v\xE0o clipboard!"),indicator:"green"}))}),t.off("click"+i,".btn-copilot-view-cost").on("click"+i,".btn-copilot-view-cost",function(){typeof frappe!="undefined"&&frappe.set_route?frappe.set_route("trade-cost-dashboard"):e.wrapper&&e.wrapper.unifiedHub&&e.wrapper.unifiedHub.switch_tab("cost",{case_id:e.currentCaseId})}),t.off("click"+i,".btn-copilot-view-tracking").on("click"+i,".btn-copilot-view-tracking",function(){typeof frappe!="undefined"&&frappe.set_route?frappe.set_route("shipment-tracking-hub"):e.wrapper&&e.wrapper.unifiedHub&&e.wrapper.unifiedHub.switch_tab("tracking")})}send_message(e){if(!e||this.activeRequestId)return;this.$el(".lw-copilot-welcome-box").hide(),this.$el("#copilot-attach-popover").hide(),this.$el("#copilot-btn-attach").removeClass("active"),this.$el("#copilot-input-textarea").val("").css("height","auto"),this.$el("#copilot-btn-send").prop("disabled",!0);let t=this.forceNextNewQuestion?"NEW_QUESTION":void 0;this.forceNextNewQuestion=!1;let i=frappe.utils.escape_html(this.get_user_initial()),n=this.attachments.length?`<div class="lw-user-attach-row">${this.attachments.map(d=>`<span class="lw-user-attach-pill">${frappe.utils.escape_html(d.label)}</span>`).join("")}</div>`:"",s=`
            <div class="lw-chat-message lw-chat-user">
                <div class="lw-chat-avatar" title="Ng\u01B0\u1EDDi d\xF9ng">${i}</div>
                <div class="lw-chat-bubble">
                    ${n}
                    ${this.render_user_message_html(e)}
                </div>
            </div>
        `,a=this.$el("#copilot-chat-history");a.append(s),this.scroll_to_bottom();let l=this,c="ai-msg-"+Date.now()+"-"+Math.random().toString(36).slice(2,5),o="req-"+Date.now()+"-"+Math.random().toString(36).slice(2,7);l.activeRequestId=o,l.activeMsgId=c;let r=Date.now(),u=`
            <div class="lw-chat-message lw-chat-assistant" id="${c}">
                <div class="lw-chat-avatar">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                        <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
                    </svg>
                </div>
                <div class="lw-chat-bubble">
                    <div class="lw-live-stepper">
                        <div class="lw-step-node active"><span class="lw-step-dot">1</span><span>\u0110\u1ECBnh tuy\u1EBFn</span></div>
                        <div class="lw-step-line"></div>
                        <div class="lw-step-node"><span class="lw-step-dot">2</span><span>Truy xu\u1EA5t</span></div>
                        <div class="lw-step-line"></div>
                        <div class="lw-step-node"><span class="lw-step-dot">3</span><span>Rerank 2 t\u1EA7ng</span></div>
                        <div class="lw-step-line"></div>
                        <div class="lw-step-node"><span class="lw-step-dot">4</span><span>T\u1ED5ng h\u1EE3p</span></div>
                    </div>
                    <div class="lw-thinking-block">
                        <div class="lw-thinking-header">
                            <span class="lw-spin-dot"></span>
                            <span class="lw-thinking-title-txt">\u0110ang ph\xE2n t\xEDch \xFD \u0111\u1ECBnh & \u0111\u1ECBnh tuy\u1EBFn...</span>
                            <span class="lw-elapsed-badge" style="margin-left:auto;">00:00</span>
                            <button type="button" class="lw-btn-cancel-req" title="H\u1EE7y ch\u1EDD">H\u1EE7y</button>
                        </div>
                        <div class="lw-live-progress-log" style="font-size: 11.5px; color: #475569; padding: 6px 12px 8px; line-height: 1.55;"></div>
                    </div>
                </div>
            </div>
        `;a.append(u),l.scroll_to_bottom(),l.clear_active_timers(),l.activeElapsedTimer=setInterval(function(){if(l.activeRequestId!==o)return;let d=Math.floor((Date.now()-r)/1e3),v=String(Math.floor(d/60)).padStart(2,"0"),_=String(d%60).padStart(2,"0");l.$el(`#${c} .lw-elapsed-badge`).text(`${v}:${_}`)},1e3);let h=0;typeof frappe!="undefined"&&frappe.call?(l.activePollTimer=setInterval(function(){if(l.activeRequestId!==o){l.clear_active_timers();return}frappe.call({method:"logistics_wizard.api.get_copilot_progress",args:{request_id:o},silent:!0,callback:function(d){if(l.activeRequestId!==o)return;let v=d&&d.message&&Array.isArray(d.message.steps)?d.message.steps:[];if(v.length>h){let _=l.$el(`#${c}`),k=_.find(".lw-live-progress-log");for(let x=h;x<v.length;x++){let m=v[x].step||"";m&&(_.find(".lw-thinking-header span.lw-thinking-title-txt").text(m),l.update_live_stepper(_,m),k.length&&!k.text().includes(m)&&k.append(`<div>\u2022 ${frappe.utils.escape_html(m)}</div>`))}h=v.length,l.scroll_to_bottom()}}})},1200),frappe.call({method:"logistics_wizard.api.ask_ai_copilot",args:{query:e,case_id:l.currentCaseId||void 0,session_id:l.sessionId||void 0,request_id:o,forced_action:t,attachments:l.attachments.length?JSON.stringify(l.attachments):void 0},callback:function(d){if(l.activeRequestId===o){if(l.clear_active_timers(),l.activeRequestId=null,l.activeMsgId=null,d&&d.message&&d.message.success)d.message.session_id&&(l.sessionId=d.message.session_id),d.message.case_id&&(l.currentCaseId=d.message.case_id),l.update_session_badge(),l.render_assistant_response(c,d.message),l.update_clarification_dock({active_question:d.message.active_question||e,pending_questions:d.message.pending_questions||[]}),l.load_sessions_list();else{let v=d&&d.message&&d.message.error||"L\u1ED7i x\u1EED l\xFD c\xE2u h\u1ECFi t\u1EEB h\u1EC7 th\u1ED1ng";l.$el(`#${c} .lw-chat-bubble`).html(`<span style="color:#ef4444;">L\u1ED7i: ${frappe.utils.escape_html(v)}</span>`)}l.scroll_to_bottom()}},error:function(){l.activeRequestId===o&&(l.clear_active_timers(),l.activeRequestId=null,l.activeMsgId=null,l.$el(`#${c} .lw-chat-bubble`).html('<span style="color:#ef4444;">L\u1ED7i k\u1EBFt n\u1ED1i API</span>'),l.scroll_to_bottom())}})):(l.clear_active_timers(),l.activeRequestId=null,l.activeMsgId=null,setTimeout(()=>{l.generate_fallback_response(c,e)},500))}normalize_sources_for_ui(e){if(!Array.isArray(e)||!e.length)return[];let t={},i=[];return e.forEach((n,s)=>{if(!n||typeof n!="object")return;let a=String(n.title||"").trim(),l=String(n.document||"").trim();if(!l&&a){let d=a.match(/([A-Za-z0-9._\-\s]+\.pdf)/i);d&&(l=d[1].trim())}let c=n.page!==void 0&&n.page!==null?Number(n.page):null;if(!c&&a){let d=a.match(/trang\s*(?:PDF)?\s*(\d+)/i);d&&(c=Number(d[1]))}let o=n.pdf_url||(l&&l.toLowerCase().endsWith(".pdf")?`/api/method/logistics_wizard.api.get_rag_source_pdf?doc=${encodeURIComponent(l)}${c?"#page="+c:""}`:""),r=l?`${l}::p${c||0}`:a||`src-${s}`,u=Array.isArray(n.labels)?[...n.labels]:n.label?[String(n.label)]:[],h=Array.isArray(n.excerpts)&&n.excerpts.length?n.excerpts:n.snippet?[{label:n.label||"",code:n.code||"",snippet:n.snippet}]:[];if(!t[r])i.push(r),t[r]={title:l&&c?`${l} \xB7 Tr. ${c}`:l||a||"Ngu\u1ED3n tham chi\u1EBFu",document:l,page:c,pdf_url:o,labels:u,excerpts:[...h],snippet:n.snippet||h[0]&&h[0].snippet||""};else{let d=t[r];u.forEach(v=>{v&&!d.labels.includes(v)&&d.labels.push(v)}),h.forEach(v=>{d.excerpts.some(_=>_.label===v.label&&_.snippet===v.snippet)||d.excerpts.push(v)}),!d.pdf_url&&o&&(d.pdf_url=o)}}),i.map(n=>t[n])}format_model_label(e){if(!e||!e.model)return"";let t=String(e.model);return t.includes("gemini-4-hydrogen")?"Gemini 4 Hydrogen":t.includes("gemini-4-neon")?"Gemini 4 Neon":t.includes("gemini-3.5-flash-lite")?"Gemini 3.5 Flash Lite":t.includes("gemini-3.8")?"Gemini 3.8 Flash":t}render_assistant_response(e,t){let i={DIRECT_CHAT:{bg:"#e0f2fe",color:"#0369a1",label:"Direct Chat"},ERP_DATA:{bg:"#d1fae5",color:"#047857",label:"ERPNext MariaDB"},DEEP_RAG:{bg:"#fef3c7",color:"#b45309",label:"DeepRAG + Apache AGE"},HYBRID_ERP_RAG:{bg:"#dbeafe",color:"#1d4ed8",label:"Hybrid ERP + DeepRAG"}},n=this.normalize_sources_for_ui(t.sources||[]),s=n.reduce((x,m)=>x+Math.max(1,(m.excerpts||[]).length),0),a='<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>',l='<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"></ellipse><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"></path><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"></path></svg>',c='<svg class="lw-chev-svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 12 15 18 9"></polyline></svg>',o="";if(t.route){let x=i[t.route]||{bg:"#f1f5f9",color:"#334155",label:t.route},m=t.route_confidence?` \u2022 ${Math.round(Number(t.route_confidence)*100)}%`:"",g=[];t.turn_action==="FOLLOW_UP"&&g.push("N\u1ED1i ti\u1EBFp ng\u1EEF c\u1EA3nh"),t.route==="DEEP_RAG"||t.route==="HYBRID_ERP_RAG"?t.cache_hit?g.push(`\u0110\xE3 truy xu\u1EA5t RAG (${n.length} trang PDF \xB7 Cache)`):n.length>0&&g.push(`\u0110\xE3 truy xu\u1EA5t RAG (${n.length} trang PDF)`):t.cache_hit&&g.push("Redis Cache");let p=this.format_model_label(t.llm);p&&g.push(p),t.elapsed_ms&&g.push(t.elapsed_ms<1e3?`${Math.round(t.elapsed_ms)}ms`:`${(t.elapsed_ms/1e3).toFixed(1)}s`),o=`
                <div class="lw-meta-bar">
                    <span class="lw-route-pill" style="background:${x.bg};color:${x.color};">
                        ${frappe.utils.escape_html(x.label)}${frappe.utils.escape_html(m)}
                    </span>
                    <span class="lw-meta-details">${frappe.utils.escape_html(g.join(" \xB7 "))}</span>
                </div>
            `}let r="";t.thinking&&(r=`
                <div class="lw-thinking-block">
                    <div class="lw-thinking-header">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#0284c7" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline></svg>
                        <span>Qu\xE1 tr\xECnh suy lu\u1EADn & \u0111\u1ECBnh tuy\u1EBFn (Ho\xE0n t\u1EA5t)</span>
                        <span style="margin-left:auto;display:inline-flex;">${c}</span>
                    </div>
                    <div class="lw-thinking-content" style="display: none;">
                        <pre style="margin: 0; background: transparent; border: none; font-size: 11.5px; color: #475569; padding: 0; white-space: pre-wrap; font-family: monospace;">${frappe.utils.escape_html(t.thinking)}</pre>
                    </div>
                </div>
            `);let u="";if(n.length){let x=n.slice(0,4).map(f=>{let y=f.excerpts.length>1?` <span class="lw-src-cnt">${f.excerpts.length}</span>`:"",C=frappe.utils.escape_html(f.snippet||f.title);return f.pdf_url?`<a class="lw-source-pill lw-source-pill-pdf" href="${frappe.utils.escape_html(f.pdf_url)}" target="_blank" rel="noopener" title="M\u1EDF PDF g\u1ED1c \u0111\xFAng trang \xB7 ${C}">${a} ${frappe.utils.escape_html(f.title)}${y} <span class="lw-src-ext">\u2197</span></a>`:`<span class="lw-source-pill" title="${C}">${l} ${frappe.utils.escape_html(f.title)}${y}</span>`}).join(""),m=n.length-4,g=m>0?`+${m} trang kh\xE1c & tr\xEDch \u0111o\u1EA1n`:`Xem tr\xEDch \u0111o\u1EA1n (${s})`,p=n.map(f=>{let y=f.pdf_url?`<a class="lw-excerpt-pdf-btn" href="${frappe.utils.escape_html(f.pdf_url)}" target="_blank" rel="noopener">${a} M\u1EDF PDF${f.page?" trang "+f.page:""} \u2197</a>`:"",C=(f.excerpts&&f.excerpts.length?f.excerpts:[{label:"",snippet:f.snippet}]).map(I=>`
                    <div class="lw-excerpt-quote">
                        ${I.label?`<span class="lw-excerpt-lbl">[${frappe.utils.escape_html(I.label)}]</span>`:""}
                        ${I.code?`<code class="lw-excerpt-code">${frappe.utils.escape_html(I.code)}</code>`:""}
                        <span>${frappe.utils.escape_html(I.snippet||"Tr\xEDch d\u1EABn t\u1EEB t\xE0i li\u1EC7u ph\xE1p l\xFD g\u1ED1c.")}</span>
                    </div>
                `).join("");return`
                    <div class="lw-excerpt-item">
                        <div class="lw-excerpt-head">
                            <span class="lw-excerpt-title">${frappe.utils.escape_html(f.title)}</span>
                            ${y}
                        </div>
                        ${C}
                    </div>
                `}).join("");u=`
                <div class="lw-chat-sources-wrap">
                    <div class="lw-chat-sources">
                        <span class="lw-sources-label">C\u0103n c\u1EE9 (${n.length} trang):</span>
                        ${x}
                        <button type="button" class="lw-btn-toggle-excerpts" data-expanded="0">
                            <span>${frappe.utils.escape_html(g)}</span> ${c}
                        </button>
                    </div>
                    <div class="lw-sources-excerpts-panel" style="display:none;">
                        ${p}
                    </div>
                </div>
            `}let h='<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="1" x2="12" y2="23"></line><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path></svg>',d='<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 21c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1 .6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1"></path><path d="M19.38 20A11.6 11.6 0 0 0 21 14l-9-4-9 4c0 2.9.94 5.34 2.81 7.76"></path></svg>',v=[];(t.route==="ERP_DATA"||t.route==="HYBRID_ERP_RAG")&&(v.push(`<button type="button" class="lw-chat-action-btn btn-copilot-view-cost">${h} B\u1EA3ng chi ph\xED</button>`),v.push(`<button type="button" class="lw-chat-action-btn btn-copilot-view-tracking">${d} Tra c\u1EE9u h\xE0nh tr\xECnh</button>`));let _=v.length?`<div class="lw-chat-actions">${v.join("")}</div>`:"",k=`
            ${o}
            ${r}
            <div class="lw-chat-text">${t.answer||""}</div>
            ${u}
            ${_}
        `;this.$el(`#${e} .lw-chat-bubble`).html(k),this.scroll_to_bottom()}generate_fallback_response(e,t){let i=this.currentCaseId||"TC-2026-00010",n=`
            <div class="lw-chat-text">
                <p>H\u1EC7 th\u1ED1ng Logistics Wizard \u0111\xE3 k\u1EBFt n\u1ED1i v\u1EDBi h\u1ED3 s\u01A1 <strong>${frappe.utils.escape_html(i)}</strong> v\xE0 c\u01A1 s\u1EDF tri th\u1EE9c RAG.</p>
            </div>
        `;this.$el(`#${e} .lw-chat-bubble`).html(n),this.scroll_to_bottom()}scroll_to_bottom(){let e=this.$el("#copilot-messages-thread");e.length&&e.stop().animate({scrollTop:e[0].scrollHeight},150)}load_session_sample(e){this.$el("#copilot-chat-history").empty(),this.$el(".lw-copilot-welcome-box").hide(),this.send_message(e)}};typeof window!="undefined"&&(window.ShipmentTrackingHub=q,window.TradeCaseOverviewController=V,window.UnifiedLogisticsHub=B,window.EmbeddedTradeCostDashboardController=F,window.EmbeddedLogisticsAICopilot=G,window.init_logistics_hub_page=X,window.show_logistics_hub_page=U,window.register_logistics_hub_page=te);typeof global!="undefined"&&(global.ShipmentTrackingHub=q,global.TradeCaseOverviewController=V,global.UnifiedLogisticsHub=B,global.EmbeddedTradeCostDashboardController=F,global.EmbeddedLogisticsAICopilot=G,global.init_logistics_hub_page=X,global.show_logistics_hub_page=U,global.register_logistics_hub_page=te);(function(){"use strict";if(typeof window=="undefined")return;function b(){if($("#logistics-ai-fab-container").length||typeof frappe!="undefined"&&frappe.session&&frappe.session.user==="Guest")return;let t=`
            <!-- FLOATING ACTION BUTTON (FAB) -->
            <div id="logistics-ai-fab-container">
                <span class="fab-tooltip-pill">Tr\u1EE3 l\xFD Logistics AI</span>
                <button id="btn-logistics-fab" class="logistics-fab-btn" title="M\u1EDF Tr\u1EE3 l\xFD AI Logistics">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                    </svg>
                    <span class="fab-badge-dot"></span>
                </button>
            </div>

            <!-- POPUP CHAT DRAWER -->
            <div id="logistics-ai-drawer" style="display: none;">
                <div class="drawer-header">
                    <div class="drawer-header-brand">
                        <div class="drawer-avatar">
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                                <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
                            </svg>
                        </div>
                        <div class="drawer-header-info">
                            <span class="drawer-title">Logistics Copilot</span>
                            <span class="drawer-sub">\u25CF Tr\u1EF1c tuy\u1EBFn & S\u1EB5n s\xE0ng</span>
                        </div>
                    </div>
                    <div class="drawer-header-actions">
                        <button id="btn-drawer-rag-admin" class="drawer-action-btn" title="Kho tri th\u1EE9c RAG">
                            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <ellipse cx="12" cy="5" rx="9" ry="3"></ellipse>
                                <path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"></path>
                                <path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"></path>
                            </svg>
                        </button>
                        <button id="btn-drawer-fullscreen" class="drawer-action-btn" title="M\u1EDF trang \u0111\u1EA7y \u0111\u1EE7">
                            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <polyline points="15 3 21 3 21 9"></polyline>
                                <polyline points="9 21 3 21 3 15"></polyline>
                                <line x1="21" y1="3" x2="14" y2="10"></line>
                                <line x1="3" y1="21" x2="10" y2="14"></line>
                            </svg>
                        </button>
                        <button id="btn-drawer-close" class="drawer-action-btn" title="Thu nh\u1ECF v\u1EC1 ch\u1EA5m tr\xF2n">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                                <line x1="18" y1="6" x2="6" y2="18"></line>
                                <line x1="6" y1="6" x2="18" y2="18"></line>
                            </svg>
                        </button>
                    </div>
                </div>

                <div id="drawer-messages-body" class="drawer-body">
                    <div id="drawer-welcome-state" class="drawer-welcome-box">
                        <div class="drawer-welcome-icon">\u{1F6A2}</div>
                        <div class="drawer-welcome-text">
                            <strong>Xin ch\xE0o!</strong> T\xF4i l\xE0 Tr\u1EE3 l\xFD AI chuy\xEAn tr\xE1ch v\u1EC1 Bi\u1EC3u thu\u1EBF XNK, Th\xF4ng t\u01B0 85, Landed Cost v\xE0 h\xE0nh tr\xECnh t\xE0u.
                        </div>
                        <div class="drawer-quick-prompts">
                            <button class="drawer-prompt-btn" data-q="Theo Th\xF4ng t\u01B0 85/2026/TT-BTC, m\xE1y m\xF3c thi\u1EBFt b\u1ECB th\xE1o r\u1EDDi \u0111\u01B0\u1EE3c ph\xE2n lo\u1EA1i theo quy t\u1EAFc n\xE0o?">
                                \u{1F4DC} Th\xF4ng t\u01B0 85 & M\xE1y m\xF3c th\xE1o r\u1EDDi
                            </button>
                            <button class="drawer-prompt-btn" data-q="Ph\xE2n t\xEDch chi ti\u1EBFt sai l\u1EC7ch chi ph\xED th\u1EF1c t\u1EBF so v\u1EDBi d\u1EF1 to\xE1n cho h\u1ED3 s\u01A1 \u0111ang m\u1EDF">
                                \u{1F4CA} Ph\xE2n t\xEDch sai l\u1EC7ch chi ph\xED h\u1ED3 s\u01A1
                            </button>
                            <button class="drawer-prompt-btn" data-q="Ki\u1EC3m tra tr\u1EA1ng th\xE1i v\u1EADn chuy\u1EC3n, tuy\u1EBFn c\u1EA3ng v\xE0 ETA m\u1EDBi nh\u1EA5t c\u1EE7a h\u1ED3 s\u01A1 \u0111ang m\u1EDF">
                                \u{1F6A2} Theo d\xF5i h\xE0nh tr\xECnh & ETA
                            </button>
                            <button class="drawer-prompt-btn btn-open-rag-admin-center" style="border-left: 3px solid #0284c7; background: #f0f9ff; font-weight: 600; color: #0369a1; text-align: left;">
                                \u2699\uFE0F Qu\u1EA3n tr\u1ECB RAG & Kho Tri Th\u1EE9c HS &rarr;
                            </button>
                        </div>
                    </div>
                </div>

                <div class="drawer-footer">
                    <div class="drawer-input-row">
                        <textarea id="drawer-textarea" class="drawer-textarea" placeholder="H\u1ECFi nhanh AI Logistics... (Enter g\u1EEDi)" rows="1"></textarea>
                        <button id="btn-drawer-send" class="drawer-btn-send" disabled title="G\u1EEDi c\xE2u h\u1ECFi">
                            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                                <line x1="12" y1="19" x2="12" y2="5"></line>
                                <polyline points="5 12 12 5 19 12"></polyline>
                            </svg>
                        </button>
                    </div>
                </div>
            </div>
        `;$("body").append(t),e()}function e(){let t=$("#btn-logistics-fab"),i=$("#logistics-ai-drawer"),n=$("#drawer-textarea"),s=$("#btn-drawer-send"),a=$("#drawer-messages-body"),l=$("#drawer-welcome-state");t.on("click",function(h){h.stopPropagation(),i.is(":visible")?i.fadeOut(150):(i.fadeIn(180),n.focus())}),$("#btn-drawer-close").on("click",function(){i.fadeOut(150)}),$(document).off("click.lwDrawerRag","#btn-drawer-rag-admin, .btn-open-rag-admin-center").on("click.lwDrawerRag","#btn-drawer-rag-admin, .btn-open-rag-admin-center",function(h){h.preventDefault(),i.fadeOut(150),typeof frappe!="undefined"&&frappe.set_route?frappe.set_route("rag-knowledge-base"):window.location.href="/app/rag-knowledge-base"}),$("#btn-drawer-fullscreen").on("click",function(){i.fadeOut(150),typeof frappe!="undefined"&&frappe.set_route?frappe.set_route("logistics-ai-copilot"):window.location.href="/app/logistics-ai-copilot"}),n.on("input",function(){this.style.height="auto",this.style.height=Math.min(this.scrollHeight,120)+"px",s.prop("disabled",$(this).val().trim().length===0)}),n.on("keydown",function(h){h.key==="Enter"&&!h.shiftKey&&(h.preventDefault(),o())}),s.on("click",function(){o()}),$(".drawer-prompt-btn").on("click",function(){let h=$(this).data("q");h&&(n.val(h),n.trigger("input"),o())});let c=null;function o(){let h=n.val().trim();if(!h||c)return;l.hide(),n.val("").css("height","auto"),s.prop("disabled",!0),r("user",h);let d=r("assistant",'<span class="typing-dots"><i class="fa fa-circle-o-notch fa-spin"></i> \u0110ang suy lu\u1EADn...</span>'),v=$("#tc-case-selector:visible").val()||$("#tcd-case-selector:visible").val()||$("#copilot-context-case:visible").val()||$("#tc-case-selector").val()||$("#tcd-case-selector").val()||$("#copilot-context-case").val()||void 0,_="dreq-"+Date.now()+"-"+Math.random().toString(36).slice(2,6);c=_;let k="";if(typeof frappe!="undefined"&&frappe.realtime&&frappe.realtime.on&&frappe.realtime.on("copilot_progress",function(x){x&&x.request_id===_&&c===_&&x.step&&x.step!==k&&(k=x.step,d.find(".drawer-msg-bubble").html(`<span class="typing-dots"><i class="fa fa-circle-o-notch fa-spin"></i> ${frappe.utils.escape_html(x.step)}</span>`),u())}),typeof frappe!="undefined"&&frappe.call){let x=setInterval(function(){if(c!==_){clearInterval(x);return}frappe.call({method:"logistics_wizard.api.get_copilot_progress",args:{request_id:_},silent:!0,callback:function(m){if(c!==_)return;let g=m&&m.message&&Array.isArray(m.message.steps)?m.message.steps:[];if(g.length){let p=g[g.length-1].step||"";p&&p!==k&&(k=p,d.find(".drawer-msg-bubble").html(`<span class="typing-dots"><i class="fa fa-circle-o-notch fa-spin"></i> ${frappe.utils.escape_html(p)}</span>`),u())}}})},1200);frappe.call({method:"logistics_wizard.api.ask_ai_copilot",args:{query:h,case_id:v,request_id:_,drawer:!0},callback:function(m){if(clearInterval(x),c===_&&(c=null),m&&m.message&&m.message.success){let g=m.message,p="";if(g.route_label&&(p+=`<div style="font-size:11px;font-weight:600;color:#0369a1;margin-bottom:4px;">${frappe.utils.escape_html(g.route_label)}${g.cache_hit?" \u2022 Redis Cache":""}</div>`),g.thinking){let f=g.thinking.split(`
`)[0]||"Truy xu\u1EA5t RAG";p+=`<div class="drawer-thinking-mini">\u{1F4A1} <em>${frappe.utils.escape_html(f)}</em></div>`}p+=`<div class="drawer-answer-content">${g.answer||""}</div>`,Array.isArray(g.sources)&&g.sources.length&&(p+=`<div class="drawer-sources-mini"><strong>Ngu\u1ED3n:</strong> ${g.sources.map(f=>frappe.utils.escape_html(f.title)).join(", ")}</div>`),d.find(".drawer-msg-bubble").html(p)}else{let g=m&&m.message&&m.message.error||"L\u1ED7i x\u1EED l\xFD c\xE2u h\u1ECFi";d.find(".drawer-msg-bubble").html(`<span style="color:#ef4444;"><i class="fa fa-exclamation-triangle"></i> L\u1ED7i: ${frappe.utils.escape_html(g)}</span>`)}u()},error:function(){clearInterval(x),c===_&&(c=null),d.find(".drawer-msg-bubble").html('<span style="color:#ef4444;"><i class="fa fa-exclamation-triangle"></i> L\u1ED7i k\u1EBFt n\u1ED1i API</span>'),u()}})}else c=null,setTimeout(()=>{d.find(".drawer-msg-bubble").html("H\u1EC7 th\u1ED1ng AI Copilot \u0111ang tr\u1EF1c tuy\u1EBFn."),u()},400)}function r(h,d){let _=h==="user"?frappe.utils.escape_html(d).replace(/\n/g,"<br>"):d,k=$(`
                <div class="drawer-msg-row ${h}">
                    <div class="drawer-msg-bubble">
                        ${_}
                    </div>
                </div>
            `);return a.append(k),u(),k}function u(){a.stop().animate({scrollTop:a[0].scrollHeight},100)}}typeof frappe!="undefined"&&frappe.ready?frappe.ready(b):$(document).ready(b),typeof window!="undefined"&&(window.initLogisticsAIWidget=b)})();})();
//# sourceMappingURL=unified_logistics_hub.bundle.UMNA5CQG.js.map
