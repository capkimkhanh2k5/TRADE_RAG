window.UNIFIED_LOGISTICS_HUB_HTML = "<div class=\"logistics-page-container\">\n    <!-- LEFT VERTICAL SIDEBAR TAB NAVIGATION (Hidden - replaced by top horizontal tab bar to remove redundancy with Frappe system sidebar) -->\n    <aside class=\"logistics-tabs-nav\" id=\"logistics-sidebar-nav\" style=\"display: none !important;\">\n    </aside>\n\n    <!-- RIGHT MAIN CONTENT AREA (Takes 100% full width) -->\n    <div class=\"logistics-main-content\" style=\"width: 100%; flex: 1;\">\n        <!-- TOP HORIZONTAL TAB BAR (Sleek Modern SaaS Style) -->\n        <!-- HORIZONTAL TAB BAR REMOVED -->\n        <!-- TAB 1: EXECUTIVE DASHBOARD (GLOBAL OPERATIONS COMMAND CENTER) -->\n        <div class=\"logistics-tab-pane\" id=\"tab-pane-executive\">\n            <!-- Header bar with filter and refresh -->\n            <div class=\"exec-header-bar\">\n                <div class=\"exec-title-block\">\n                    <h2 class=\"exec-title\">\n                        <svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#0284c7\" stroke-width=\"2.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\">\n                            <rect x=\"3\" y=\"3\" width=\"7\" height=\"9\"></rect>\n                            <rect x=\"14\" y=\"3\" width=\"7\" height=\"5\"></rect>\n                            <rect x=\"14\" y=\"12\" width=\"7\" height=\"9\"></rect>\n                            <rect x=\"3\" y=\"16\" width=\"7\" height=\"5\"></rect>\n                        </svg>\n                        Executive Logistics Command Center\n                    </h2>\n                    \n                </div>\n                <div class=\"exec-header-actions\">\n                    <div class=\"exec-filter-group\">\n                        <label for=\"exec-time-range\" class=\"exec-filter-label\"><i class=\"fa fa-calendar\"></i> Chu k\u1ef3:</label>\n                        <select id=\"exec-time-range\" class=\"form-control exec-time-select\">\n                            <option value=\"today\">H\u00f4m nay</option>\n                            <option value=\"7d\">7 ng\u00e0y g\u1ea7n \u0111\u00e2y</option>\n                            <option value=\"30d\">30 ng\u00e0y g\u1ea7n \u0111\u00e2y</option>\n                            <option value=\"90d\">Qu\u00fd hi\u1ec7n t\u1ea1i (90d)</option>\n                            <option value=\"ytd\">N\u0103m nay (YTD)</option>\n                            <option value=\"all\" selected>T\u1ea5t c\u1ea3</option>\n                        </select>\n                    </div>\n                    <button class=\"btn btn-default btn-sm\" id=\"exec-btn-workload-sla\" style=\"display:none;\" title=\"Xem t\u1ea3i c\u00f4ng vi\u1ec7c v\u00e0 qu\u00e1 h\u1ea1n SLA theo nh\u00e2n s\u1ef1\"><i class=\"fa fa-users\"></i> Workload &amp; SLA nh\u00e2n s\u1ef1</button>\n                    <button class=\"btn btn-default btn-sm\" id=\"exec-btn-refresh\" title=\"L\u00e0m m\u1edbi s\u1ed1 li\u1ec7u\">\n                        <i class=\"fa fa-refresh\"></i> L\u00e0m m\u1edbi\n                    </button>\n                </div>\n            </div>\n\n            <!-- SECTION 1: 4 VISUAL METRIC TILES C\u00d3 MINI PROGRESS BAR -->\n            <div class=\"exec-kpi-grid\">\n                <!-- KPI 1: Active Cases -->\n                <div class=\"exec-kpi-card\">\n                    <div class=\"exec-kpi-top\">\n                        <div class=\"exec-kpi-info\">\n                            <span class=\"exec-kpi-label\">T\u1ed5ng \u0110\u01a1n H\u00e0ng \u0110ang Ch\u1ea1y</span>\n                            <div class=\"exec-kpi-val-row\">\n                                <span class=\"exec-kpi-value\" id=\"exec-val-total-cases\">--</span>\n                                <span class=\"exec-badge exec-badge-success\" id=\"exec-badge-growth\">Live</span>\n                            </div>\n                        </div>\n                        <div class=\"exec-kpi-icon-wrap icon-blue\">\n                            <svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\"><path d=\"M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z\"></path></svg>\n                        </div>\n                    </div>\n                    <div class=\"exec-kpi-progress\">\n                        <div class=\"exec-progress-bar bg-blue\" id=\"exec-bar-import\" style=\"width: 71%;\" title=\"Nh\u1eadp kh\u1ea9u: 20\"></div>\n                        <div class=\"exec-progress-bar bg-emerald\" id=\"exec-bar-export\" style=\"width: 29%;\" title=\"Xu\u1ea5t kh\u1ea9u: 8\"></div>\n                    </div>\n                    <div class=\"exec-kpi-footer\">\n                        <span><i class=\"fa fa-arrow-circle-down text-blue\"></i> Nh\u1eadp kh\u1ea9u: <strong id=\"exec-sub-import\">20</strong> (71%)</span>\n                        <span><i class=\"fa fa-arrow-circle-up text-emerald\"></i> Xu\u1ea5t kh\u1ea9u: <strong id=\"exec-sub-export\">8</strong> (29%)</span>\n                    </div>\n                </div>\n\n                <!-- KPI 2: In-Transit Shipments -->\n                <div class=\"exec-kpi-card\">\n                    <div class=\"exec-kpi-top\">\n                        <div class=\"exec-kpi-info\">\n                            <span class=\"exec-kpi-label\">L\u00f4 H\u00e0ng \u0110ang Di Chuy\u1ec3n</span>\n                            <div class=\"exec-kpi-val-row\">\n                                <span class=\"exec-kpi-value\" id=\"exec-val-in-transit\">18</span>\n                                <span class=\"exec-badge exec-badge-info\">64% Lu\u1ed3ng h\u00e0ng</span>\n                            </div>\n                        </div>\n                        <div class=\"exec-kpi-icon-wrap icon-cyan\">\n                            <svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\"><circle cx=\"12\" cy=\"12\" r=\"10\"></circle><polygon points=\"16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76\"></polygon></svg>\n                        </div>\n                    </div>\n                    <div class=\"exec-kpi-progress\">\n                        <div class=\"exec-progress-bar bg-cyan\" id=\"exec-bar-transit\" style=\"width: 78%;\"></div>\n                    </div>\n                    <div class=\"exec-kpi-footer\">\n                        <span><i class=\"fa fa-ship text-cyan\"></i> 14 \u0110\u01b0\u1eddng bi\u1ec3n</span>\n                        <span><i class=\"fa fa-plane text-blue\"></i> 4 H\u00e0ng kh\u00f4ng</span>\n                    </div>\n                </div>\n\n                <!-- KPI 3: Actionable Alerts -->\n                <div class=\"exec-kpi-card\">\n                    <div class=\"exec-kpi-top\">\n                        <div class=\"exec-kpi-info\">\n                            <span class=\"exec-kpi-label\">C\u1ea3nh B\u00e1o & R\u1ee7i Ro Ch\u1eadm Tr\u1ec5</span>\n                            <div class=\"exec-kpi-val-row\">\n                                <span class=\"exec-kpi-value text-amber\" id=\"exec-val-alerts\">3</span>\n                                <span class=\"exec-badge exec-badge-amber\">C\u1ea7n ch\u00fa \u00fd</span>\n                            </div>\n                        </div>\n                        <div class=\"exec-kpi-icon-wrap icon-amber\">\n                            <svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\"><path d=\"M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z\"></path><line x1=\"12\" y1=\"9\" x2=\"12\" y2=\"13\"></line><line x1=\"12\" y1=\"17\" x2=\"12.01\" y2=\"17\"></line></svg>\n                        </div>\n                    </div>\n                    <div class=\"exec-kpi-progress\">\n                        <div class=\"exec-progress-bar bg-amber\" style=\"width: 10%;\"></div>\n                    </div>\n                    <div class=\"exec-kpi-footer\">\n                        <span><i class=\"fa fa-exclamation-triangle text-amber\"></i> 1 Tr\u1ec5 l\u1ecbch ETA</span>\n                        <span><i class=\"fa fa-clock-o text-amber\"></i> 2 H\u1ea1n h\u1ea3i quan</span>\n                    </div>\n                </div>\n\n                <!-- KPI 4: Total Spend & Budget -->\n                <div class=\"exec-kpi-card\">\n                    <div class=\"exec-kpi-top\">\n                        <div class=\"exec-kpi-info\">\n                            <span class=\"exec-kpi-label\">T\u1ed5ng Chi Ph\u00ed & Ng\u00e2n S\u00e1ch</span>\n                            <div class=\"exec-kpi-val-row\">\n                                <span class=\"exec-kpi-value text-emerald\" id=\"exec-val-spend\">$1,245,500</span>\n                                <span class=\"exec-badge exec-badge-success\">-2.7% Ti\u1ebft ki\u1ec7m</span>\n                            </div>\n                        </div>\n                        <div class=\"exec-kpi-icon-wrap icon-emerald\">\n                            <svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\"><line x1=\"12\" y1=\"1\" x2=\"12\" y2=\"23\"></line><path d=\"M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6\"></path></svg>\n                        </div>\n                    </div>\n                    <div class=\"exec-kpi-progress\">\n                        <div class=\"exec-progress-bar bg-emerald\" style=\"width: 97.3%;\"></div>\n                    </div>\n                    <div class=\"exec-kpi-footer\">\n                        <span>D\u1ef1 to\u00e1n: <strong>$1,280,000</strong></span>\n                        <span>Ch\u00eanh l\u1ec7ch: <strong class=\"text-emerald\">-$34,500</strong></span>\n                    </div>\n                </div>\n            </div>\n\n            <div class=\"exec-bottlenecks-strip\" id=\"exec-bottlenecks-strip\"></div>\n\n            <!-- SECTION 2: END-TO-END OPERATIONAL PIPELINE FUNNEL -->\n            <div class=\"exec-pipeline-section\">\n                <div class=\"exec-section-header\">\n                    <div class=\"exec-section-title-wrap\">\n                        <h3 class=\"exec-section-title\">\n                            <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#0284c7\" stroke-width=\"2\"><polygon points=\"22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3\"></polygon></svg>\n                            D\u00f2ng Ch\u1ea3y H\u00e0ng H\u00f3a To\u00e0n H\u1ec7 Th\u1ed1ng (End-to-End Pipeline Funnel)\n                        </h3>\n                        \n                    </div>\n                </div>\n                <div class=\"exec-pipeline-flow\" id=\"exec-pipeline-container\">\n                    <!-- Populated dynamically via JS -->\n                </div>\n            </div>\n\n            <!-- SECTION 3: 2-COLUMN GRID (RADAR S\u1ee8C KH\u1eceE + C\u01a0 C\u1ea4U CHI PH\u00cd) -->\n            <div class=\"exec-grid-two-col\">\n                <!-- LEFT: OPERATIONAL HEALTH & MODALITY -->\n                <div class=\"exec-card\">\n                    <div class=\"exec-card-header\">\n                        <h4 class=\"exec-card-title\">\n                            <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#0284c7\" stroke-width=\"2\"><path d=\"M22 12h-4l-3 9L9 3l-3 9H2\"></path></svg>\n                            S\u1ee9c Kh\u1ecfe V\u1eadn H\u00e0nh & Ph\u01b0\u01a1ng Th\u1ee9c V\u1eadn Chuy\u1ec3n\n                        </h4>\n                    </div>\n                    <div class=\"exec-card-body\">\n                        <div class=\"exec-health-wrap\">\n                            <!-- SVG Donut Chart -->\n                            <div class=\"exec-donut-box\">\n                                <svg class=\"exec-donut-svg\" viewBox=\"0 0 36 36\">\n                                    <path class=\"donut-ring\" d=\"M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831\" fill=\"none\" stroke=\"#f1f5f9\" stroke-width=\"3.8\"/>\n                                    <path class=\"donut-segment segment-ontime\" id=\"donut-segment-ontime\" d=\"M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831\" fill=\"none\" stroke=\"#10b981\" stroke-width=\"3.8\" stroke-dasharray=\"81, 100\" stroke-dashoffset=\"0\"/>\n                                    <path class=\"donut-segment segment-atrisk\" id=\"donut-segment-atrisk\" d=\"M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831\" fill=\"none\" stroke=\"#f59e0b\" stroke-width=\"3.8\" stroke-dasharray=\"13, 100\" stroke-dashoffset=\"-81\"/>\n                                    <path class=\"donut-segment segment-critical\" id=\"donut-segment-critical\" d=\"M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831\" fill=\"none\" stroke=\"#ef4444\" stroke-width=\"3.8\" stroke-dasharray=\"6, 100\" stroke-dashoffset=\"-94\"/>\n                                </svg>\n                                <div class=\"exec-donut-center\">\n                                    <span class=\"donut-score\" id=\"exec-health-score\">94.2%</span>\n                                    <span class=\"donut-label\">\u1ed4n \u0110\u1ecbnh</span>\n                                </div>\n                            </div>\n                            <div class=\"exec-health-legend\" id=\"exec-health-legend\">\n                                <div class=\"legend-item exec-legend-filter\" data-health=\"Healthy\" style=\"cursor:pointer;\" title=\"B\u1ea5m \u0111\u1ec3 l\u1ecdc Trade Case \u1ed5n \u0111\u1ecbnh\">\n                                    <span class=\"legend-dot bg-emerald\"></span>\n                                    <span class=\"legend-text\">\u0110\u00fang Ti\u1ebfn \u0110\u1ed9 (On-Time)</span>\n                                    <strong class=\"legend-val\" id=\"legend-ontime-val\">26 \u0111\u01a1n (81%)</strong>\n                                </div>\n                                <div class=\"legend-item exec-legend-filter\" data-health=\"Attention\" style=\"cursor:pointer;\" title=\"B\u1ea5m \u0111\u1ec3 l\u1ecdc Trade Case c\u1ea7n theo d\u00f5i\">\n                                    <span class=\"legend-dot bg-amber\"></span>\n                                    <span class=\"legend-text\">C\u1ea7n Theo D\u00f5i (At Risk)</span>\n                                    <strong class=\"legend-val\" id=\"legend-atrisk-val\">4 \u0111\u01a1n (13%)</strong>\n                                </div>\n                                <div class=\"legend-item exec-legend-filter\" data-health=\"Critical\" style=\"cursor:pointer;\" title=\"B\u1ea5m \u0111\u1ec3 l\u1ecdc Trade Case nghi\u00eam tr\u1ecdng\">\n                                    <span class=\"legend-dot bg-coral\"></span>\n                                    <span class=\"legend-text\">S\u1ef1 C\u1ed1 / Ch\u1eadm Tr\u1ec5</span>\n                                    <strong class=\"legend-val\" id=\"legend-critical-val\">2 \u0111\u01a1n (6%)</strong>\n                                </div>\n                            </div>\n                        </div>\n\n                        <div class=\"exec-divider\"></div>\n\n                        <!-- Modality Split Progress Bars -->\n                        <div class=\"exec-modality-block\">\n                            <span class=\"exec-subhead\">T\u1ef7 Tr\u1ecdng Ph\u01b0\u01a1ng Th\u1ee9c V\u1eadn Chuy\u1ec3n:</span>\n                            <div class=\"modality-row\">\n                                <span class=\"modality-title\"><i class=\"fa fa-ship text-cyan\"></i> \u0110\u01b0\u1eddng bi\u1ec3n (FCL/LCL)</span>\n                                <div class=\"modality-bar-wrap\">\n                                    <div class=\"modality-bar bg-cyan\" style=\"width: 70%;\"></div>\n                                </div>\n                                <span class=\"modality-pct\">70% (22 l\u00f4)</span>\n                            </div>\n                            <div class=\"modality-row\">\n                                <span class=\"modality-title\"><i class=\"fa fa-plane text-blue\"></i> H\u00e0ng kh\u00f4ng (Air Cargo)</span>\n                                <div class=\"modality-bar-wrap\">\n                                    <div class=\"modality-bar bg-blue\" style=\"width: 20%;\"></div>\n                                </div>\n                                <span class=\"modality-pct\">20% (6 l\u00f4)</span>\n                            </div>\n                            <div class=\"modality-row\">\n                                <span class=\"modality-title\"><i class=\"fa fa-truck text-emerald\"></i> V\u1eadn t\u1ea3i b\u1ed9 (Trucking)</span>\n                                <div class=\"modality-bar-wrap\">\n                                    <div class=\"modality-bar bg-emerald\" style=\"width: 10%;\"></div>\n                                </div>\n                                <span class=\"modality-pct\">10% (3 l\u00f4)</span>\n                            </div>\n                        </div>\n                    </div>\n                </div>\n\n                <!-- RIGHT: FINANCIAL COST BREAKDOWN & BUDGET CONTROL -->\n                <div class=\"exec-card\">\n                    <div class=\"exec-card-header\">\n                        <h4 class=\"exec-card-title\">\n                            <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#0284c7\" stroke-width=\"2\"><line x1=\"18\" y1=\"20\" x2=\"18\" y2=\"10\"></line><line x1=\"12\" y1=\"20\" x2=\"12\" y2=\"4\"></line><line x1=\"6\" y1=\"20\" x2=\"6\" y2=\"14\"></line></svg>\n                            C\u01a1 C\u1ea5u Chi Ph\u00ed Logistics Theo Nh\u00f3m Nghi\u1ec7p V\u1ee5\n                        </h4>\n                        <span class=\"exec-badge exec-badge-success\">Ti\u1ebft ki\u1ec7m +$34,500</span>\n                    </div>\n                    <div class=\"exec-card-body\">\n                        <div class=\"exec-cost-bars-list\" id=\"exec-cost-breakdown-list\">\n                            <!-- Populated dynamically via JS -->\n                        </div>\n                    </div>\n                </div>\n            </div>\n\n            <!-- SECTION 3B: PRIORITY WATCHLIST -->\n            <div class=\"exec-card exec-priority-card\" id=\"exec-priority-cases-card\">\n                <div class=\"exec-card-header\">\n                    <h4 class=\"exec-card-title\">\n                        <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#0284c7\" stroke-width=\"2\"><path d=\"M9 11l3 3L22 4\"></path><path d=\"M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11\"></path></svg>\n                        H\u1ed3 S\u01a1 C\u1ea7n Ch\u00fa \u00dd &amp; \u0110i\u1ec1u H\u00e0nh Ngay (Priority Watchlist)\n                    </h4>\n                    <span class=\"exec-badge exec-badge-info\" id=\"exec-priority-count-badge\">Top 6</span>\n                </div>\n                <div class=\"exec-card-body\" style=\"padding: 0;\">\n                    <div class=\"table-responsive\">\n                        <table class=\"table exec-priority-table\" id=\"exec-priority-cases-table\">\n                            <thead>\n                                <tr>\n                                    <th>H\u1ed3 s\u01a1</th>\n                                    <th>Lo\u1ea1i h\u00ecnh &amp; \u0110\u1ed1i t\u00e1c</th>\n                                    <th>Ch\u1eb7ng hi\u1ec7n t\u1ea1i</th>\n                                    <th>S\u1ee9c kh\u1ecfe</th>\n                                    <th>S\u1ef1 c\u1ed1 m\u1edf</th>\n                                    <th>Ch\u1ee9ng t\u1eeb</th>\n                                    <th style=\"text-align:right;\">Thao t\u00e1c</th>\n                                </tr>\n                            </thead>\n                            <tbody id=\"exec-priority-cases-tbody\">\n                                <tr><td colspan=\"7\" class=\"text-muted text-center\" style=\"padding:14px;\">\u0110ang t\u1ea3i danh s\u00e1ch h\u1ed3 s\u01a1\u2026</td></tr>\n                            </tbody>\n                        </table>\n                    </div>\n                </div>\n            </div>\n\n            <!-- SECTION 4: 2-COLUMN GRID (H\u00c0NH LANG V\u1eacN T\u1ea2I + TH\u1eba C\u1ea2NH B\u00c1O H\u00c0NH \u0110\u1ed8NG NHANH) -->\n            <div class=\"exec-grid-two-col\">\n                <!-- LEFT: KEY TRADE CORRIDORS -->\n                <div class=\"exec-card\">\n                    <div class=\"exec-card-header\">\n                        <h4 class=\"exec-card-title\">\n                            <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#0284c7\" stroke-width=\"2\"><circle cx=\"12\" cy=\"12\" r=\"10\"></circle><line x1=\"2\" y1=\"12\" x2=\"22\" y2=\"12\"></line><path d=\"M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z\"></path></svg>\n                            H\u00e0nh Lang V\u1eadn T\u1ea3i Tr\u1ecdng \u0110i\u1ec3m & T\u1ea7n Su\u1ea5t\n                        </h4>\n                    </div>\n                    <div class=\"exec-card-body\" id=\"exec-corridors-container\">\n                        <!-- Populated dynamically via JS -->\n                    </div>\n                </div>\n\n                <!-- RIGHT: ACTIONABLE RADAR ALERTS -->\n                <div class=\"exec-card\">\n                    <div class=\"exec-card-header\">\n                        <h4 class=\"exec-card-title\">\n                            <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#ef4444\" stroke-width=\"2\"><path d=\"M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z\"></path><line x1=\"12\" y1=\"9\" x2=\"12\" y2=\"13\"></line><line x1=\"12\" y1=\"17\" x2=\"12.01\" y2=\"17\"></line></svg>\n                            S\u1ef1 C\u1ed1 C\u1ea7n Can Thi\u1ec7p Ngay (Action Radar)\n                        </h4>\n                        <span class=\"exec-subhead-badge text-amber\">3 V\u1ea5n \u0111\u1ec1</span>\n                    </div>\n                    <div class=\"exec-card-body\" id=\"exec-alerts-container\">\n                        <!-- Populated dynamically via JS with action button linking to Tab 2 -->\n                    </div>\n                </div>\n            </div>\n        </div>\n\n        <!-- TAB 2: TRADE CASE DOSSIER -->\n        <div class=\"logistics-tab-pane active\" id=\"tab-pane-trade-case\">\n        <!-- N\u00daT CH\u1eccN H\u1ed2 S\u01a0 N\u1eb0M NGAY TRONG TAB N\u00c0Y -->\n        <div class=\"tc-tab-control-bar\">\n            <div class=\"tc-select-case-group\">\n                <label for=\"tc-case-selector\" class=\"tc-select-label\">\n                    <i class=\"fa fa-folder-open\" style=\"color: #0284c7;\"></i> Ch\u1ecdn h\u1ed3 s\u01a1 Trade Case:\n                </label>\n                <div class=\"tc-select-wrapper\">\n                    <select id=\"tc-case-selector\" class=\"form-control tc-case-select-dropdown\">\n                        <!-- Populated dynamically via API -->\n                    </select>\n                </div>\n            </div>\n            <div class=\"tc-tab-control-actions\">\n                <button class=\"btn btn-default btn-sm\" id=\"tc-btn-refresh-case\" title=\"L\u00e0m m\u1edbi t\u1ed5ng quan\">\n                    <i class=\"fa fa-refresh\"></i> L\u00e0m m\u1edbi\n                </button>\n                <button class=\"btn btn-default btn-sm\" id=\"tc-btn-edit-case\" title=\"Ch\u1ec9nh s\u1eeda h\u1ed3 s\u01a1 DocType\">\n                    <i class=\"fa fa-pencil\"></i> Ch\u1ec9nh s\u1eeda Case\n                </button>\n            </div>\n        </div>\n\n        <!-- KH\u1ed0I 1: HEADER IDENTIFICATION -->\n        <div class=\"tc-card\" id=\"tc-header-card\">\n            <div class=\"tc-header-top\">\n                <div class=\"tc-id-badges\">\n                    <span class=\"tc-badge-id\" id=\"tc-id-text\"><span id=\"tc-header-id\">--</span></span>\n                    <span class=\"tc-badge-status\" id=\"tc-status-badge\"><span id=\"tc-header-status\">\u0110ANG T\u1ea2I</span></span>\n                    <span class=\"tc-badge-health neutral\" id=\"tc-health-badge\"><span id=\"tc-header-health\">Health: --</span></span>\n                    <span class=\"tc-badge-priority\" id=\"tc-priority-badge\"><span id=\"tc-header-priority\">--</span></span>\n                </div>\n                <div class=\"tc-header-actions\">\n                    <button class=\"btn btn-xs btn-default\" id=\"tc-btn-refresh\" title=\"L\u00e0m m\u1edbi\"><i class=\"fa fa-refresh\"></i> L\u00e0m m\u1edbi</button>\n                </div>\n            </div>\n            <div class=\"tc-master-grid\" id=\"tc-master-details\">\n                <div class=\"tc-detail-col\">\n                    <div class=\"tc-detail-label\">Lo\u1ea1i h\u00ecnh / \u0110\u1ed1i t\u00e1c:</div>\n                    <div class=\"tc-detail-val\" id=\"tc-party-text\"><span id=\"tc-meta-party\">\u0110ang t\u1ea3i h\u1ed3 s\u01a1\u2026</span></div>\n                </div>\n                <div class=\"tc-detail-col\">\n                    <div class=\"tc-detail-label\">\u0110\u01a1n mua h\u00e0ng (PO/SO):</div>\n                    <div class=\"tc-detail-val\" id=\"tc-docref-text\"><span id=\"tc-meta-po\">--</span></div>\n                </div>\n                <div class=\"tc-detail-col\">\n                    <div class=\"tc-detail-label\">Ph\u01b0\u01a1ng th\u1ee9c & Incoterm:</div>\n                    <div class=\"tc-detail-val\" id=\"tc-mode-incoterm\"><span id=\"tc-meta-mode-incoterm\">--</span></div>\n                </div>\n                <div class=\"tc-detail-col\">\n                    <div class=\"tc-detail-label\">Tuy\u1ebfn \u0111\u01b0\u1eddng (Origin \u2794 Dest):</div>\n                    <div class=\"tc-detail-val\" id=\"tc-route-text\"><span id=\"tc-meta-route\">--</span></div>\n                </div>\n                <div class=\"tc-detail-col\">\n                    <div class=\"tc-detail-label\">Ng\u01b0\u1eddi ph\u1ee5 tr\u00e1ch ch\u00ednh:</div>\n                    <div class=\"tc-detail-val\" id=\"tc-owner-text\"><span id=\"tc-meta-owner\">--</span></div>\n                </div>\n                <div class=\"tc-detail-col\">\n                    <div class=\"tc-detail-label\">Th\u1eddi h\u1ea1n d\u1ef1 ki\u1ebfn \u0111\u00f3ng:</div>\n                    <div class=\"tc-detail-val\" id=\"tc-expected-close\"><span id=\"tc-meta-expected-close\">--</span></div>\n                </div>\n            </div>\n        </div>\n\n        <!-- KH\u1ed0I 2: LIFECYCLE STEPPER -->\n        <div class=\"tc-card\" id=\"tc-lifecycle-card\">\n            <div class=\"tc-card-header\">\n                <div class=\"tc-card-title\">\n                    <i class=\"fa fa-map-signs\" style=\"color: #0284c7;\"></i> Ti\u1ebfn Tr\u00ecnh Nghi\u1ec7p V\u1ee5 To\u00e0n V\u00f2ng \u0110\u1eddi (Trade Case Lifecycle)\n                </div>\n                <div class=\"tc-current-stage-callout\" id=\"tc-current-stage-callout\">\n                    <span id=\"tc-lifecycle-current-label\">Giai \u0111o\u1ea1n hi\u1ec7n t\u1ea1i: <strong>\u0110ang t\u1ea3i\u2026</strong></span>\n                </div>\n            </div>\n            <div class=\"tc-lifecycle-stepper\" id=\"tc-lifecycle-stepper\">\n                <!-- Rendered dynamically via JS -->\n            </div>\n            <div class=\"tc-milestone-subgrid\">\n                <div class=\"tc-milestone-box prev\">\n                    <div class=\"tc-ms-tag\">M\u1ed0C V\u1eeaA QUA (PREVIOUS)</div>\n                    <div class=\"tc-ms-title\" id=\"tc-prev-ms-title\"><span id=\"tc-ms-prev-title\">--</span></div>\n                    <div class=\"tc-ms-date\" id=\"tc-prev-ms-date\"><span id=\"tc-ms-prev-date\">--</span></div>\n                </div>\n                <div class=\"tc-milestone-box next\">\n                    <div class=\"tc-ms-tag\">M\u1ed0C K\u1ebe TI\u1ebeP (NEXT)</div>\n                    <div class=\"tc-ms-title\" id=\"tc-next-ms-title\"><span id=\"tc-ms-next-title\">--</span></div>\n                    <div class=\"tc-ms-date\" id=\"tc-next-ms-date\"><span id=\"tc-ms-next-date\">--</span></div>\n                </div>\n            </div>\n        </div>\n\n        <!-- KH\u1ed0I 3: OVERALL HEALTH & READINESS GRID -->\n        <div class=\"tc-health-grid\" id=\"tc-health-grid\">\n            <!-- 6 th\u1ebb tr\u1ea1ng th\u00e1i Rendered dynamically via JS -->\n        </div>\n\n        <!-- KH\u1ed0I 4 & 5: SHIPMENT SUMMARY & DOCUMENT READINESS -->\n        <div class=\"tc-two-col-grid\">\n            <!-- KH\u1ed0I 4: SHIPMENT SUMMARY -->\n            <div class=\"tc-card\" id=\"tc-shipment-card\">\n                <div class=\"tc-card-header\">\n                    <div class=\"tc-card-title\">\n                        <i class=\"fa fa-ship\" style=\"color: #0284c7;\"></i> V\u1eadn \u0111\u01a1n & h\u00e0nh tr\u00ecnh\n                    </div>\n                    <button class=\"btn btn-xs btn-primary font-weight-bold tc-btn-goto-shipment tc-drill-down-shipment\" id=\"tc-btn-goto-shipment\" name=\"tc-btn-goto-shipment\">\n                        Xem Shipment Tracking <i class=\"fa fa-arrow-right\"></i>\n                    </button>\n                </div>\n                <div class=\"tc-shipment-summary-content\" id=\"tc-shipment-body\">\n                    <div id=\"tc-shipment-summary-body\"></div>\n                    <!-- Rendered dynamically via JS -->\n                </div>\n            </div>\n\n            <!-- KH\u1ed0I 5: DOCUMENT READINESS -->\n            <div class=\"tc-card\" id=\"tc-documents-card\">\n                <div class=\"tc-card-header\">\n                    <div class=\"tc-card-title\">\n                        <i class=\"fa fa-file-text-o\" style=\"color: #0284c7;\"></i> H\u1ed3 s\u01a1 & ch\u1ee9ng t\u1eeb\n                    </div>\n                    <span class=\"tc-badge-soft\" id=\"tc-docs-pct-badge\"><span id=\"tc-doc-readiness-badge\">\u0110ang t\u1ea3i\u2026</span></span>\n                </div>\n                <div class=\"tc-docs-content\" id=\"tc-docs-body\"><div id=\"tc-doc-readiness-body\"></div>\n                    <!-- Rendered dynamically via JS -->\n                </div>\n            </div>\n        </div>\n\n        <!-- KH\u1ed0I 6 & 7: CUSTOMS & LANDED COST -->\n        <div class=\"tc-two-col-grid\">\n            <!-- KH\u1ed0I 6: CUSTOMS & COMPLIANCE -->\n            <div class=\"tc-card\" id=\"tc-customs-card\">\n                <div class=\"tc-card-header\">\n                    <div class=\"tc-card-title\">\n                        <i class=\"fa fa-gavel\" style=\"color: #0284c7;\"></i> H\u1ea3i quan & tu\u00e2n th\u1ee7\n                    </div>\n                    <span class=\"tc-badge-soft\" id=\"tc-customs-status-badge\"><span id=\"tc-customs-badge\">\u0110ang t\u1ea3i\u2026</span></span>\n                </div>\n                <div class=\"tc-customs-content\" id=\"tc-customs-body\">\n                    <!-- Rendered dynamically via JS -->\n                </div>\n            </div>\n\n            <!-- KH\u1ed0I 7: COST SUMMARY (LANDED COST) -->\n            <div class=\"tc-card\" id=\"tc-cost-card\">\n                <div class=\"tc-card-header\">\n                    <div class=\"tc-card-title\">\n                        <i class=\"fa fa-calculator\" style=\"color: #0284c7;\"></i> Chi ph\u00ed & gi\u00e1 v\u1ed1n\n                    </div>\n                    <span class=\"tc-badge-soft\" id=\"tc-cost-status-badge\">\u0110ang t\u1ea3i\u2026</span>\n                </div>\n                <div class=\"tc-cost-content\" id=\"tc-cost-body\">\n                    <!-- Rendered dynamically via JS -->\n                </div>\n            </div>\n        </div>\n\n        <!-- KH\u1ed0I 8 & 9: WAREHOUSE & OPEN EXCEPTIONS -->\n        <div class=\"tc-two-col-grid\">\n            <!-- KH\u1ed0I 8: WAREHOUSE READINESS -->\n            <div class=\"tc-card\" id=\"tc-warehouse-card\">\n                <div class=\"tc-card-header\">\n                    <div class=\"tc-card-title\">\n                        <i class=\"fa fa-building-o\" style=\"color: #0284c7;\"></i> Kho h\u00e0ng & giao nh\u1eadn\n                    </div>\n                    <span class=\"tc-badge-soft\" id=\"tc-warehouse-status-badge\"><span id=\"tc-wh-badge\">\u0110ang t\u1ea3i\u2026</span></span>\n                </div>\n                <div class=\"tc-warehouse-content\" id=\"tc-warehouse-body\"><div id=\"tc-wh-body\"></div>\n                    <!-- Rendered dynamically via JS -->\n                </div>\n            </div>\n\n            <!-- KH\u1ed0I 9: OPEN EXCEPTIONS -->\n            <div class=\"tc-card\" id=\"tc-exceptions-card\">\n                <div class=\"tc-card-header\">\n                    <div class=\"tc-card-title\">\n                        <i class=\"fa fa-exclamation-triangle\" style=\"color: #d97706;\"></i> S\u1ef1 c\u1ed1 & ngo\u1ea1i l\u1ec7 \u0111ang m\u1edf\n                    </div>\n                    <span class=\"tc-badge-soft danger\" id=\"tc-open-exceptions-badge\"><span id=\"tc-exceptions-badge\">--</span></span>\n                </div>\n                <div class=\"tc-exceptions-content\" id=\"tc-exceptions-body\"><div id=\"tc-exceptions-body-inner\"></div>\n                    <!-- Rendered dynamically via JS -->\n                </div>\n            </div>\n        </div>\n\n        <!-- KH\u1ed0I 10 & 11: UPCOMING ACTIONS & ERP DOCUMENTS -->\n        <div class=\"tc-two-col-grid\">\n            <!-- KH\u1ed0I 10: UPCOMING ACTIONS & DEADLINES -->\n            <div class=\"tc-card\" id=\"tc-actions-card\">\n                <div class=\"tc-card-header\">\n                    <div class=\"tc-card-title\">\n                        <i class=\"fa fa-calendar-check-o\" style=\"color: #0284c7;\"></i> C\u00f4ng vi\u1ec7c & h\u1ea1n x\u1eed l\u00fd\n                    </div>\n                    <span class=\"tc-subtitle-tag\">B\u00e2y gi\u1edd c\u1ea7n l\u00e0m g\u00ec ti\u1ebfp theo?</span>\n                </div>\n                <div class=\"tc-actions-content\" id=\"tc-actions-body\">\n                    <!-- Rendered dynamically via JS -->\n                </div>\n            </div>\n\n            <!-- KH\u1ed0I 11: RELATED ERP DOCUMENTS -->\n            <div class=\"tc-card\" id=\"tc-erp-docs-card\">\n                <div class=\"tc-card-header\">\n                    <div class=\"tc-card-title\">\n                        <i class=\"fa fa-link\" style=\"color: #0284c7;\"></i> Ch\u1ee9ng T\u1eeb ERPNext Li\u00ean K\u1ebft (Related ERP Documents)\n                    </div>\n                </div>\n                <div class=\"tc-erp-docs-content\" id=\"tc-related-erp-body\">\n                    <!-- Rendered dynamically via JS -->\n                </div>\n            </div>\n        </div>\n\n        <!-- KH\u1ed0I 12 & 13: RESPONSIBILITY MATRIX & ACTIVITY TIMELINE -->\n        <div class=\"tc-two-col-grid\">\n            <!-- KH\u1ed0I 12: RESPONSIBILITY MATRIX -->\n            <div class=\"tc-card\" id=\"tc-responsibility-card\">\n                <div class=\"tc-card-header\">\n                    <div class=\"tc-card-title\">\n                        <i class=\"fa fa-users\" style=\"color: #0284c7;\"></i> Ph\u00e2n C\u00f4ng Tr\u00e1ch Nhi\u1ec7m (Responsibility Matrix)\n                    </div>\n                </div>\n                <div class=\"tc-responsibility-content\" id=\"tc-responsibility-body\">\n                    <!-- Rendered dynamically via JS -->\n                </div>\n            </div>\n\n            <!-- KH\u1ed0I 13: ACTIVITY TIMELINE -->\n            <div class=\"tc-card\" id=\"tc-timeline-card\">\n                <div class=\"tc-card-header\">\n                    <div class=\"tc-card-title\">\n                        <i class=\"fa fa-history\" style=\"color: #0284c7;\"></i> Nh\u1eadt K\u00fd Ho\u1ea1t \u0110\u1ed9ng & L\u1ecbch S\u1eed (Activity Audit Timeline)\n                    </div>\n                </div>\n                <div class=\"tc-timeline-content\" id=\"tc-activity-body\">\n                    <!-- Rendered dynamically via JS -->\n                </div>\n            </div>\n        </div>\n\n        <!-- KH\u1ed0I 14: QUICK ACTIONS & STAGE GATE -->\n        <div class=\"tc-card\" id=\"tc-stage-gate-card\">\n            <div class=\"tc-card-header\">\n                <div class=\"tc-card-title\">\n                    <i class=\"fa fa-bolt\" style=\"color: #0284c7;\"></i> Thao T\u00e1c Nhanh & Ch\u1ed1t Ch\u1eb7n H\u1ed3 S\u01a1 (Quick Actions & Stage Gate)\n                </div>\n            </div>\n            <div class=\"tc-stage-gate-content\" id=\"tc-stage-gate-body\">\n                <!-- Rendered dynamically via JS -->\n            </div>\n        </div>\n    </div>\n\n    <!-- TAB 2: SHIPMENT TRACKING HUB (100% NGUY\u00caN B\u1ea2N C\u1ee6A 7d1ef41) -->\n    <div class=\"logistics-tab-pane\" id=\"tab-pane-shipment-tracking\">\n        <div class=\"shipment-tracking-hub-container\">\n            <!-- Top Action Header -->\n            <div class=\"hub-header-bar\">\n                <div class=\"hub-title-block\">\n                    <h2 class=\"hub-title\">\n                        <span class=\"hub-title-icon\">\n                            <svg width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#0071E3\" stroke-width=\"2.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\">\n                                <polygon points=\"3 11 22 2 13 21 11 13 3 11\"/>\n                            </svg>\n                        </span>\n                        <span class=\"hub-title-text\">Trung T\u00e2m Qu\u1ea3n Tr\u1ecb V\u1eadn Chuy\u1ec3n To\u00e0n C\u1ea7u</span>\n                    </h2>\n                    \n                </div>\n                <div class=\"hub-header-actions\">\n                    <button class=\"btn btn-default btn-sm hub-btn-refresh\" id=\"hub-btn-refresh\" title=\"L\u00e0m m\u1edbi d\u1eef li\u1ec7u\">\n                        <i class=\"fa fa-refresh\"></i> L\u00e0m m\u1edbi\n                    </button>\n                    <button class=\"btn btn-primary btn-sm hub-btn-sync\" id=\"hub-btn-sync-now\" title=\"\u0110\u1ed3ng b\u1ed9 d\u1eef li\u1ec7u t\u1ee9c th\u00ec t\u1eeb h\u00e3ng v\u1eadn t\u1ea3i\">\n                        <i class=\"fa fa-cloud-download\"></i> \u0110\u1ed3ng b\u1ed9 t\u1ee9c th\u00ec (Sync Now)\n                    </button>\n                </div>\n            </div>\n\n            <!-- KH\u1ed0I 1: 4 Th\u1ebb KPI Metrics (Icon Vector SVG Monoline) -->\n            <div class=\"hub-kpi-grid\">\n                <div class=\"hub-kpi-card kpi-total\" data-filter=\"all\">\n                    <div class=\"kpi-icon-wrap\">\n                        <svg width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#0071E3\" stroke-width=\"2.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\">\n                            <line x1=\"16.5\" y1=\"9.4\" x2=\"7.5\" y2=\"4.21\"/>\n                            <path d=\"M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z\"/>\n                            <polyline points=\"3.27 6.96 12 12.01 20.73 6.96\"/>\n                            <line x1=\"12\" y1=\"22.08\" x2=\"12\" y2=\"12\"/>\n                        </svg>\n                    </div>\n                    <div class=\"kpi-data\">\n                        <div class=\"kpi-label\">T\u1ed5ng s\u1ed1 l\u00f4 h\u00e0ng</div>\n                        <div class=\"kpi-value\" id=\"kpi-val-total\">0</div>\n                        <div class=\"kpi-desc\">T\u1ea5t c\u1ea3 v\u1eadn \u0111\u01a1n trong h\u1ec7 th\u1ed1ng</div>\n                    </div>\n                </div>\n                <div class=\"hub-kpi-card kpi-transit active\" data-filter=\"In Transit\">\n                    <div class=\"kpi-icon-wrap\">\n                        <svg width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#0071E3\" stroke-width=\"2.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\">\n                            <polygon points=\"12 2 19 21 12 17 5 21 12 2\"/>\n                        </svg>\n                    </div>\n                    <div class=\"kpi-data\">\n                        <div class=\"kpi-label\">\u0110ang v\u1eadn chuy\u1ec3n</div>\n                        <div class=\"kpi-value\" id=\"kpi-val-transit\">0</div>\n                        <div class=\"kpi-desc\">T\u00e0u bi\u1ec3n & m\u00e1y bay \u0111ang h\u00e0nh tr\u00ecnh</div>\n                    </div>\n                </div>\n                <div class=\"hub-kpi-card kpi-delayed\" data-filter=\"Delayed\">\n                    <div class=\"kpi-icon-wrap\">\n                        <svg width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#DC2626\" stroke-width=\"2.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\">\n                            <path d=\"M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z\"/>\n                            <line x1=\"12\" y1=\"9\" x2=\"12\" y2=\"13\"/>\n                            <line x1=\"12\" y1=\"17\" x2=\"12.01\" y2=\"17\"/>\n                        </svg>\n                    </div>\n                    <div class=\"kpi-data\">\n                        <div class=\"kpi-label\">Ch\u1eadm ti\u1ebfn \u0111\u1ed9</div>\n                        <div class=\"kpi-value\" id=\"kpi-val-delayed\">0</div>\n                        <div class=\"kpi-desc\">H\u00e0nh tr\u00ecnh b\u1ecb l\u1ec7ch ETA > 1 ng\u00e0y</div>\n                    </div>\n                </div>\n                <div class=\"hub-kpi-card kpi-stale\" data-filter=\"Stale\">\n                    <div class=\"kpi-icon-wrap\">\n                        <svg width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#D97706\" stroke-width=\"2.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\">\n                            <circle cx=\"12\" cy=\"12\" r=\"10\"/>\n                            <polyline points=\"12 6 12 12 16 14\"/>\n                        </svg>\n                    </div>\n                    <div class=\"kpi-data\">\n                        <div class=\"kpi-label\">C\u1ea3nh b\u00e1o ngo\u1ea1i l\u1ec7</div>\n                        <div class=\"kpi-value\" id=\"kpi-val-stale\">0</div>\n                        <div class=\"kpi-desc\">Ch\u01b0a c\u00f3 t\u00edn hi\u1ec7u m\u1edbi t\u1eeb carrier</div>\n                    </div>\n                </div>\n            </div>\n\n            <!-- KH\u1ed0I 2: B\u1ea3n \u0111\u1ed3 Gi\u00e1m s\u00e1t To\u00e0n c\u1ea7u T\u01b0\u01a1ng t\u00e1c -->\n            <div class=\"hub-map-card\">\n                <div class=\"hub-card-header\">\n                    <div class=\"card-header-title\">\n                        <span class=\"header-icon\">\n                            <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#0071E3\" stroke-width=\"2.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\">\n                                <circle cx=\"12\" cy=\"12\" r=\"10\"/>\n                                <line x1=\"2\" y1=\"12\" x2=\"22\" y2=\"12\"/>\n                                <path d=\"M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z\"/>\n                            </svg>\n                        </span>\n                        <span class=\"header-text\" id=\"hub-map-title\">B\u1ea3n \u0111\u1ed3 Gi\u00e1m s\u00e1t To\u00e0n c\u1ea7u (Fleet Overview)</span>\n                    </div>\n                    <div class=\"card-header-controls\">\n                        <span class=\"badge badge-info\" id=\"hub-selected-shipment-badge\" style=\"display:none;\"></span>\n                        <button class=\"btn btn-xs btn-default\" id=\"hub-map-reset-btn\" title=\"Tr\u1edf v\u1ec1 g\u00f3c nh\u00ecn to\u00e0n c\u1ea7u\">\n                            <i class=\"fa fa-globe\"></i> To\u00e0n c\u1ea3nh\n                        </button>\n                    </div>\n                </div>\n                <div class=\"hub-map-wrapper\">\n                    <div id=\"lw-hub-map\" class=\"lw-hub-map-canvas\"></div>\n                    <div id=\"hub-map-loading\" class=\"hub-map-loading-overlay\" style=\"display:none;\">\n                        <div class=\"spinner-border text-primary\" role=\"status\"></div>\n                        <span>\u0110ang t\u1ea3i l\u1ed9 tr\u00ecnh & \u0111\u1ecbnh v\u1ecb ph\u01b0\u01a1ng ti\u1ec7n...</span>\n                    </div>\n                </div>\n            </div>\n\n            <!-- KH\u1ed0I 4: Visual Milestones Timeline Stepper (9 M\u1ed1c DCSA) -->\n            <div class=\"hub-timeline-card\" id=\"hub-stepper-card\">\n                <div class=\"hub-card-header\">\n                    <div class=\"card-header-title\">\n                        <span class=\"header-icon\">\n                            <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#0071E3\" stroke-width=\"2.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\">\n                                <circle cx=\"12\" cy=\"12\" r=\"4\"/>\n                                <line x1=\"1.05\" y1=\"12\" x2=\"8\" y2=\"12\"/>\n                                <line x1=\"16\" y1=\"12\" x2=\"22.95\" y2=\"12\"/>\n                            </svg>\n                        </span>\n                        <span class=\"header-text\">Ti\u1ebfn Tr\u00ecnh 9 M\u1ed1c S\u1ef1 Ki\u1ec7n Qu\u1ed1c T\u1ebf DCSA (Milestones Stepper)</span>\n                    </div>\n                    <div class=\"card-header-actions\">\n                        <span class=\"hub-stepper-shipment-name\" id=\"stepper-shipment-name\">Ch\u01b0a ch\u1ecdn l\u00f4 h\u00e0ng</span>\n                    </div>\n                </div>\n                <div class=\"hub-stepper-container\">\n                    <div class=\"hub-stepper-track\" id=\"hub-stepper-track\">\n                        <!-- S\u1ebd \u0111\u01b0\u1ee3c render \u0111\u1ed9ng qua JS (9 m\u1ed1c: BOOKED, GATE_IN, LOADED, DEPARTED, TRANSSHIPMENT, ARRIVED, DISCHARGED, GATE_OUT, DELIVERED) -->\n                    </div>\n                </div>\n            </div>\n\n            <!-- T\u1ea6NG D\u01af\u1edaI: Chia 2 C\u1ed9t (B\u1ea3ng l\u00f4 h\u00e0ng chi ti\u1ebft 65% + Trung t\u00e2m C\u1ea3nh b\u00e1o 35%) -->\n            <div class=\"hub-split-section\">\n                <!-- KH\u1ed0I 3: B\u1ea3ng Qu\u1ea3n tr\u1ecb L\u00f4 h\u00e0ng Chi ti\u1ebft (65%) -->\n                <div class=\"hub-table-panel\">\n                    <div class=\"hub-card-header\">\n                        <div class=\"card-header-title\">\n                            <span class=\"header-icon\">\n                                <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#0071E3\" stroke-width=\"2.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\">\n                                    <line x1=\"8\" y1=\"6\" x2=\"21\" y2=\"6\"/>\n                                    <line x1=\"8\" y1=\"12\" x2=\"21\" y2=\"12\"/>\n                                    <line x1=\"8\" y1=\"18\" x2=\"21\" y2=\"18\"/>\n                                    <line x1=\"3\" y1=\"6\" x2=\"3.01\" y2=\"6\"/>\n                                    <line x1=\"3\" y1=\"12\" x2=\"3.01\" y2=\"12\"/>\n                                    <line x1=\"3\" y1=\"18\" x2=\"3.01\" y2=\"18\"/>\n                                </svg>\n                            </span>\n                            <span class=\"header-text\">Danh S\u00e1ch L\u00f4 H\u00e0ng Qu\u1ed1c T\u1ebf</span>\n                        </div>\n                        <div class=\"hub-search-box\">\n                            <i class=\"fa fa-search hub-search-icon\"></i>\n                            <input type=\"text\" id=\"hub-search-input\" class=\"form-control input-sm\" placeholder=\"T\u00ecm m\u00e3 v\u1eadn \u0111\u01a1n, container, B/L, PO, h\u00e3ng t\u00e0u...\">\n                        </div>\n                    </div>\n\n                    <!-- Filter Tabs -->\n                    <div class=\"hub-filter-tabs\">\n                        <button class=\"hub-tab-btn active\" data-tab=\"all\">T\u1ea5t c\u1ea3 (<span id=\"tab-cnt-all\">0</span>)</button>\n                        <button class=\"hub-tab-btn\" data-tab=\"In Transit\">\u0110ang v\u1eadn chuy\u1ec3n (<span id=\"tab-cnt-transit\">0</span>)</button>\n                        <button class=\"hub-tab-btn\" data-tab=\"Delayed\">Tr\u1ec5 h\u1ea1n (<span id=\"tab-cnt-delayed\">0</span>)</button>\n                        <button class=\"hub-tab-btn\" data-tab=\"Stale\">M\u1ea5t t\u00edn hi\u1ec7u (<span id=\"tab-cnt-stale\">0</span>)</button>\n                        <button class=\"hub-tab-btn\" data-tab=\"Delivered\">\u0110\u00e3 giao h\u00e0ng (<span id=\"tab-cnt-delivered\">0</span>)</button>\n                    </div>\n\n                    <!-- Shipment Data Table -->\n                    <div class=\"hub-table-wrapper\">\n                        <table class=\"table table-hover hub-data-table\" id=\"hub-shipments-table\">\n                            <thead>\n                                <tr>\n                                    <th style=\"width: 22%;\">V\u1eadn \u0111\u01a1n / Container</th>\n                                    <th style=\"width: 18%;\">H\u00e3ng t\u00e0u & Ph\u01b0\u01a1ng ti\u1ec7n</th>\n                                    <th style=\"width: 20%;\">C\u1ea3ng \u0110i \u2794 \u0110\u1ebfn</th>\n                                    <th style=\"width: 15%;\">L\u1ecbch tr\u00ecnh (ETD / ETA)</th>\n                                    <th style=\"width: 13%;\">\u0110\u1ed9 tr\u1ec5</th>\n                                    <th style=\"width: 12%; text-align: center;\">Thao t\u00e1c</th>\n                                </tr>\n                            </thead>\n                            <tbody id=\"hub-shipments-tbody\">\n                                <tr>\n                                    <td colspan=\"6\" class=\"text-center text-muted\" style=\"padding: 30px;\">\n                                        <i class=\"fa fa-spinner fa-spin\"></i> \u0110ang t\u1ea3i d\u1eef li\u1ec7u v\u1eadn chuy\u1ec3n...\n                                    </td>\n                                </tr>\n                            </tbody>\n                        </table>\n                    </div>\n                </div>\n\n                <!-- KH\u1ed0I 5: Trung T\u00e2m C\u1ea3nh B\u00e1o Ngo\u1ea1i L\u1ec7 & Bi\u1ebfn \u0110\u1ed9ng ETA (35%) -->\n                <div class=\"hub-exceptions-panel\">\n                    <div class=\"hub-card-header\">\n                        <div class=\"card-header-title\">\n                            <span class=\"header-icon\">\n                                <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#DC2626\" stroke-width=\"2.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\">\n                                    <path d=\"M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z\"/>\n                                    <line x1=\"12\" y1=\"8\" x2=\"12\" y2=\"12\"/>\n                                    <line x1=\"12\" y1=\"16\" x2=\"12.01\" y2=\"16\"/>\n                                </svg>\n                            </span>\n                            <span class=\"header-text\">Trung T\u00e2m Ngo\u1ea1i L\u1ec7 & C\u1ea3nh B\u00e1o (Exception Center)</span>\n                        </div>\n                        <span class=\"badge badge-warning\" id=\"hub-exception-count-badge\">0 s\u1ef1 c\u1ed1</span>\n                    </div>\n                    <div class=\"hub-exceptions-list\" id=\"hub-exceptions-list\">\n                        <!-- S\u1ebd \u0111\u01b0\u1ee3c render \u0111\u1ed9ng qua JS -->\n                        <div class=\"text-center text-muted\" style=\"padding: 35px 15px;\">\n                            <i class=\"fa fa-check-circle text-success\" style=\"font-size: 28px; margin-bottom: 8px;\"></i>\n                            <p style=\"margin: 0; font-size: 13px;\">Kh\u00f4ng c\u00f3 s\u1ef1 c\u1ed1 ho\u1eb7c c\u1ea3nh b\u00e1o ngo\u1ea1i l\u1ec7 \u0111ang m\u1edf.</p>\n                        </div>\n                    </div>\n                </div>\n            </div>\n        </div>\n    </div>\n\n    <!-- TAB 3: TRADE COST & LANDED COST MANAGEMENT DASHBOARD -->\n    <div class=\"logistics-tab-pane\" id=\"tab-pane-trade-cost\">\n            <!-- 1. Top Control Bar (matching tc-tab-control-bar) -->\n            <div class=\"tc-tab-control-bar\">\n                <div class=\"tc-select-case-group\">\n                    <label for=\"tcd-case-selector\" class=\"tc-select-label\">\n                        <i class=\"fa fa-calculator\" style=\"color: #0284c7;\"></i> Ch\u1ecdn h\u1ed3 s\u01a1 Trade Case:\n                    </label>\n                    <div class=\"tc-select-wrapper\">\n                        <select id=\"tcd-case-selector\" class=\"form-control tc-case-select-dropdown\">\n                            <!-- Populated dynamically via API -->\n                        </select>\n                    </div>\n                </div>\n                <div class=\"tc-tab-control-actions\">\n                    <div class=\"hub-filter-tabs\" style=\"border: 1px solid #e2e8f0; border-radius: 6px; background: #ffffff; padding: 2px;\">\n                        <button class=\"hub-tab-btn active tcd-type-btn\" data-type=\"all\" title=\"Hi\u1ec3n th\u1ecb t\u1ea5t c\u1ea3 h\u1ed3 s\u01a1\">T\u1ea5t c\u1ea3</button>\n                        <button class=\"hub-tab-btn tcd-type-btn\" data-type=\"import\" title=\"Nh\u1eadp kh\u1ea9u (Landed Cost)\">Nh\u1eadp kh\u1ea9u</button>\n                        <button class=\"hub-tab-btn tcd-type-btn\" data-type=\"export\" title=\"Xu\u1ea5t kh\u1ea9u (Export Margin)\">Xu\u1ea5t kh\u1ea9u</button>\n                    </div>\n                    <button class=\"btn btn-default btn-sm\" id=\"tcd-btn-refresh\" title=\"L\u00e0m m\u1edbi\"><i class=\"fa fa-refresh\"></i> L\u00e0m m\u1edbi</button>\n                    <button class=\"btn btn-primary btn-sm hub-btn-sync\" id=\"tcd-btn-new-sheet\"><i class=\"fa fa-plus\"></i> L\u1eadp Cost Sheet</button>\n                </div>\n            </div>\n\n            <!-- 2. KPI Summary Grid (4 Cards matching Hub style) -->\n            <div class=\"hub-kpi-grid\">\n                <div class=\"hub-kpi-card kpi-total\">\n                    <div class=\"kpi-icon-wrap\">\n                        <svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#475569\" stroke-width=\"2\">\n                            <rect x=\"2\" y=\"4\" width=\"20\" height=\"16\" rx=\"2\"></rect>\n                            <line x1=\"12\" y1=\"8\" x2=\"12\" y2=\"16\"></line>\n                            <line x1=\"8\" y1=\"12\" x2=\"16\" y2=\"12\"></line>\n                        </svg>\n                    </div>\n                    <div class=\"kpi-data\">\n                        <div class=\"kpi-label\">Tr\u1ecb gi\u00e1 h\u00e0ng mua</div>\n                        <div class=\"kpi-value\" id=\"tcd-kpi-po-val\">$125,000.00</div>\n                        <div class=\"kpi-desc\">Tr\u1ecb gi\u00e1 tr\u00ean h\u1ee3p \u0111\u1ed3ng ngo\u1ea1i th\u01b0\u01a1ng</div>\n                    </div>\n                </div>\n\n                <div class=\"hub-kpi-card kpi-transit\">\n                    <div class=\"kpi-icon-wrap\">\n                        <svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#0284c7\" stroke-width=\"2\">\n                            <path d=\"M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z\"></path>\n                            <polyline points=\"14 2 14 8 20 8\"></polyline>\n                        </svg>\n                    </div>\n                    <div class=\"kpi-data\">\n                        <div class=\"kpi-label\">Chi ph\u00ed d\u1ef1 to\u00e1n</div>\n                        <div class=\"kpi-value\" id=\"tcd-kpi-est-val\" style=\"color: #0284c7;\">$16,800.00</div>\n                        <div class=\"kpi-desc\">\u0110\u1ecbnh m\u1ee9c chi ph\u00ed logistics d\u1ef1 ki\u1ebfn</div>\n                    </div>\n                </div>\n\n                <div class=\"hub-kpi-card\">\n                    <div class=\"kpi-icon-wrap\" style=\"background-color: #ecfdf5;\">\n                        <svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#059669\" stroke-width=\"2\">\n                            <line x1=\"12\" y1=\"1\" x2=\"12\" y2=\"23\"></line>\n                            <path d=\"M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6\"></path>\n                        </svg>\n                    </div>\n                    <div class=\"kpi-data\">\n                        <div class=\"kpi-label\">Chi ph\u00ed th\u1ef1c t\u1ebf</div>\n                        <div class=\"kpi-value\" id=\"tcd-kpi-act-val\" style=\"color: #059669;\">$18,350.00</div>\n                        <div class=\"kpi-desc\">T\u1ed5ng chi ph\u00ed theo h\u00f3a \u0111\u01a1n nh\u00e0 cung c\u1ea5p</div>\n                    </div>\n                </div>\n\n                <div class=\"hub-kpi-card kpi-delayed\">\n                    <div class=\"kpi-icon-wrap\">\n                        <svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#dc2626\" stroke-width=\"2\">\n                            <polyline points=\"23 6 13.5 15.5 8.5 10.5 1 18\"></polyline>\n                            <polyline points=\"17 6 23 6 23 12\"></polyline>\n                        </svg>\n                    </div>\n                    <div class=\"kpi-data\">\n                        <div class=\"kpi-label\">Ch\u00eanh l\u1ec7ch chi ph\u00ed</div>\n                        <div class=\"kpi-value\" id=\"tcd-kpi-var-val\" style=\"color: #dc2626;\">+$1,550.00 (+9.2%)</div>\n                        <div class=\"kpi-desc\" id=\"tcd-variance-caption\">So s\u00e1nh chi ph\u00ed th\u1ef1c t\u1ebf v\u1edbi d\u1ef1 to\u00e1n</div>\n                    </div>\n                </div>\n            </div>\n\n            <!-- 3. Split Section (65% / 35%) -->\n            <div class=\"hub-split-section\">\n                <!-- C\u1ed8T TR\u00c1I (65%): B\u1ea3ng K\u00ea Chi Ti\u1ebft 11 Kho\u1ea3n Chi Ph\u00ed & Custom Allocation Engine -->\n                <div class=\"hub-table-panel\">\n                    <div class=\"hub-card-header\">\n                        <div class=\"card-header-title\">\n                            <span class=\"header-icon\">\n                                <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#0284c7\" stroke-width=\"2\">\n                                    <rect x=\"2\" y=\"3\" width=\"20\" height=\"14\" rx=\"2\" ry=\"2\"></rect>\n                                    <line x1=\"8\" y1=\"21\" x2=\"16\" y2=\"21\"></line>\n                                    <line x1=\"12\" y1=\"17\" x2=\"12\" y2=\"21\"></line>\n                                </svg>\n                            </span>\n                            <span class=\"header-text\">B\u1ea3ng k\u00ea chi ti\u1ebft c\u00e1c kho\u1ea3n chi ph\u00ed logistics</span>\n                        </div>\n                        <div class=\"card-header-controls\">\n                            <span class=\"badge-status badge-in-transit\" id=\"tcd-status-badge\">\u0110ang \u0110\u1ed1i So\u00e1t</span>\n                        </div>\n                    </div>\n\n                    <div class=\"hub-table-wrapper\" style=\"max-height: 380px;\">\n                        <table class=\"table hub-data-table\">\n                            <thead>\n                                <tr>\n                                    <th>Lo\u1ea1i chi ph\u00ed</th>\n                                    <th>Nh\u00e0 Cung C\u1ea5p</th>\n                                    <th>S\u1ed1 H\u00f3a \u0110\u01a1n</th>\n                                    <th class=\"text-right\">D\u1ef1 To\u00e1n</th>\n                                    <th class=\"text-right\">Th\u1ef1c T\u1ebf</th>\n                                    <th class=\"text-right\">Ch\u00eanh L\u1ec7ch</th>\n                                    <th class=\"text-center\">Tr\u1ea1ng Th\u00e1i</th>\n                                </tr>\n                            </thead>\n                            <tbody id=\"tcd-cost-items-tbody\">\n                                <!-- Rendered dynamically -->\n                            </tbody>\n                        </table>\n                    </div>\n\n                    <!-- Custom Landed Cost Allocation Engine Card inside Panel -->\n                    <div style=\"border-top: 1px solid #e2e8f0; padding: 16px 18px; background: #ffffff;\">\n                        <div style=\"display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; flex-wrap: wrap; gap: 8px;\">\n                            <div>\n                                <h4 style=\"margin: 0; font-size: 13.5px; font-weight: 700; color: #0f172a; display: flex; align-items: center; gap: 8px;\">\n                                    <i class=\"fa fa-sliders\" style=\"color: #0d9488;\"></i>\n                                    Ph\u00e2n b\u1ed5 chi ph\u00ed gi\u00e1 v\u1ed1n nh\u1eadp kho LCV\n                                </h4>\n                                <span style=\"font-size: 11.5px; color: #64748b;\">T\u1ef1 \u0111\u1ed9ng ph\u00e2n b\u1ed5 chi ph\u00ed v\u00e0o t\u1eebng m\u1eb7t h\u00e0ng trong Purchase Receipt theo chu\u1ea9n k\u1ebf to\u00e1n ERPNext</span>\n                            </div>\n                            <div style=\"display: flex; gap: 6px;\">\n                                <button class=\"btn btn-xs btn-default tcd-alloc-btn active\" data-rule=\"weight\"><i class=\"fa fa-balance-scale\"></i> Theo tr\u1ecdng l\u01b0\u1ee3ng</button>\n                                <button class=\"btn btn-xs btn-default tcd-alloc-btn\" data-rule=\"value\"><i class=\"fa fa-dollar\"></i> Theo tr\u1ecb gi\u00e1</button>\n                                <button class=\"btn btn-xs btn-default tcd-alloc-btn\" data-rule=\"qty\"><i class=\"fa fa-cubes\"></i> Theo s\u1ed1 l\u01b0\u1ee3ng</button>\n                                <button class=\"btn btn-xs btn-default tcd-alloc-btn\" data-rule=\"volume\"><i class=\"fa fa-cube\"></i> Theo th\u1ec3 t\u00edch CBM</button>\n                            </div>\n                        </div>\n\n                        <div class=\"table-responsive\" style=\"overflow-x: auto;\">\n                            <table class=\"table table-bordered hub-data-table\" style=\"font-size: 12px;\">\n                                <thead>\n                                    <tr style=\"background: #f8fafc;\">\n                                        <th>M\u1eb7t h\u00e0ng</th>\n                                        <th>Ch\u1ee9ng t\u1eeb PR</th>\n                                        <th class=\"text-right\">S\u1ed1 l\u01b0\u1ee3ng</th>\n                                        <th class=\"text-right\">\u0110\u01a1n gi\u00e1 g\u1ed1c</th>\n                                        <th class=\"text-right\">Ph\u00ed ph\u00e2n b\u1ed5</th>\n                                        <th class=\"text-right\">Gi\u00e1 v\u1ed1n sau PB</th>\n                                        <th class=\"text-right\">% t\u0103ng</th>\n                                    </tr>\n                                </thead>\n                                <tbody id=\"tcd-allocation-tbody\">\n                                    <!-- Rendered dynamically -->\n                                </tbody>\n                            </table>\n                        </div>\n\n                        <div style=\"display: flex; justify-content: space-between; align-items: center; margin-top: 10px; padding-top: 8px; border-top: 1px dashed #e2e8f0; font-size: 12px; flex-wrap: wrap; gap: 8px;\">\n                            <span id=\"tcd-allocation-status\" role=\"status\" style=\"color: #475569; font-weight: 600;\">\u0110ang ki\u1ec3m tra \u0111i\u1ec1u ki\u1ec7n ph\u00e2n b\u1ed5\u2026</span>\n                            <button class=\"btn btn-xs btn-primary hub-btn-sync\" id=\"tcd-btn-apply-lcv\"><i class=\"fa fa-check\"></i> T\u1ea1o / c\u1eadp nh\u1eadt LCV nh\u00e1p</button>\n                        </div>\n                    </div>\n                </div>\n\n                <!-- C\u1ed8T PH\u1ea2I (35%): Audit, LCV Sync, Export Margin -->\n                <div class=\"hub-exceptions-panel\">\n                    <!-- 1. Audit & Anomaly Detection -->\n                    <div class=\"hub-card-header\">\n                        <div class=\"card-header-title\">\n                            <span class=\"header-icon\">\n                                <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#d97706\" stroke-width=\"2\">\n                                    <path d=\"M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z\"></path>\n                                    <line x1=\"12\" y1=\"9\" x2=\"12\" y2=\"13\"></line>\n                                    <line x1=\"12\" y1=\"17\" x2=\"12.01\" y2=\"17\"></line>\n                                </svg>\n                            </span>\n                            <span class=\"header-text\">Ki\u1ec3m to\u00e1n & r\u1ee7i ro chi ph\u00ed</span>\n                        </div>\n                        <span class=\"badge-status badge-stale\" id=\"tcd-audit-badge\">1 L\u01b0u \u00fd</span>\n                    </div>\n                    <div class=\"hub-exceptions-list\" id=\"tcd-audit-list\">\n                        <!-- Duplicate Check -->\n                        <div class=\"hub-exception-card\" style=\"border-left: 4px solid #10b981;\">\n                            <div class=\"exception-card-header\">\n                                <span class=\"exception-title\" style=\"color: #047857;\"><i class=\"fa fa-check\"></i> Ki\u1ec3m tra tr\u00f9ng l\u1eb7p h\u00f3a \u0111\u01a1n</span>\n                                <span class=\"delay-tag-ontime\">H\u1ee3p l\u1ec7</span>\n                            </div>\n                            <div class=\"exception-card-body\">Kh\u00f4ng ph\u00e1t hi\u1ec7n h\u00f3a \u0111\u01a1n tr\u00f9ng l\u1eb7p s\u1ed1 ch\u1ee9ng t\u1eeb ho\u1eb7c nh\u00e0 cung c\u1ea5p.</div>\n                        </div>\n\n                        <!-- Missing Critical Cost Check -->\n                        <div class=\"hub-exception-card warning\">\n                            <div class=\"exception-card-header\">\n                                <span class=\"exception-title\" style=\"color: #b45309;\"><i class=\"fa fa-exclamation-triangle\"></i> Ki\u1ec3m tra thi\u1ebfu chi ph\u00ed tr\u1ecdng y\u1ebfu</span>\n                                <span class=\"delay-tag-positive\">C\u1ea7n r\u00e0 so\u00e1t</span>\n                            </div>\n                            <div class=\"exception-card-body\">Ch\u01b0a nh\u1eadn h\u00f3a \u0111\u01a1n n\u00e2ng h\u1ea1 c\u1ea3ng \u0111\u00edch (Port Handling D/O). C\u1ea7n li\u00ean h\u1ec7 \u0111\u1ea1i l\u00fd h\u00e3ng t\u00e0u tr\u01b0\u1edbc ng\u00e0y 14/10.</div>\n                        </div>\n\n                        <!-- Wrong-case Check -->\n                        <div class=\"hub-exception-card\" style=\"border-left: 4px solid #10b981;\">\n                            <div class=\"exception-card-header\">\n                                <span class=\"exception-title\" style=\"color: #047857;\"><i class=\"fa fa-check\"></i> Ki\u1ec3m tra g\u1eafn \u0111\u00fang Trade Case</span>\n                                <span class=\"delay-tag-ontime\">Kh\u1edbp 100%</span>\n                            </div>\n                            <div class=\"exception-card-body\">T\u1ea5t c\u1ea3 6 h\u00f3a \u0111\u01a1n d\u1ecbch v\u1ee5 \u0111\u1ec1u tham chi\u1ebfu ch\u00ednh x\u00e1c s\u1ed1 PO-2026-0042 v\u00e0 Trade Case IMP-2026-001.</div>\n                        </div>\n                    </div>\n\n                    <!-- 2. ERPNext Landed Cost Voucher Status Card -->\n                    <div id=\"tcd-lcv-card\" style=\"border-top: 1px solid #e2e8f0; padding: 14px 16px; background: #ffffff;\">\n                        <div style=\"display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;\">\n                            <span style=\"font-size: 12.5px; font-weight: 700; color: #0f172a;\"><i class=\"fa fa-link\" style=\"color: #0284c7;\"></i> ERPNext Landed Cost Voucher</span>\n                            <span class=\"tc-badge-erp submitted\" id=\"tcd-lcv-badge\">LCV-2026-0004</span>\n                        </div>\n                        <div style=\"font-size: 11.5px; color: #64748b; line-height: 1.45; margin-bottom: 10px;\">\n                            D\u1eef li\u1ec7u ph\u00e2n b\u1ed5 \u0111\u01b0\u1ee3c ghi nh\u1eadn t\u1ef1 \u0111\u1ed9ng v\u00e0o ch\u1ee9ng t\u1eeb ti\u00eau chu\u1ea9n c\u1ee7a ERPNext, c\u1eadp nh\u1eadt tr\u1ef1c ti\u1ebfp v\u00e0o \u0111\u1ecbnh gi\u00e1 t\u1ed3n kho v\u00e0 gi\u00e1 v\u1ed1n h\u00e0ng b\u00e1n.\n                        </div>\n                        <div style=\"display: flex; gap: 8px;\">\n                            <a href=\"/app/landed-cost-voucher\" class=\"btn btn-default btn-xs\" style=\"flex: 1; text-align: center;\"><i class=\"fa fa-external-link\"></i> M\u1edf LCV ERPNext</a>\n                        </div>\n                    </div>\n\n                    <!-- 3. Export Profitability Card -->\n                    <div id=\"tcd-export-profitability-box\" style=\"border-top: 1px solid #e2e8f0; padding: 14px 16px; background: #ffffff;\">\n                        <div style=\"display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;\">\n                            <span style=\"font-size: 12.5px; font-weight: 700; color: #0f172a;\"><i class=\"fa fa-bar-chart\" style=\"color: #059669;\"></i> Hi\u1ec7u qu\u1ea3 l\u00f4 xu\u1ea5t kh\u1ea9u</span>\n                            <span class=\"delay-tag-ontime\">+24.3% Bi\u00ean L\u1ee3i Nhu\u1eadn</span>\n                        </div>\n                        <table class=\"table tc-table\" style=\"margin-bottom: 0;\">\n                            <tr>\n                                <td class=\"label-col\">Doanh thu xu\u1ea5t kh\u1ea9u:</td>\n                                <td class=\"val-col text-right\">$65,000.00</td>\n                            </tr>\n                            <tr>\n                                <td class=\"label-col\">Gi\u00e1 v\u1ed1n h\u00e0ng b\u00e1n:</td>\n                                <td class=\"val-col text-right\">$45,000.00</td>\n                            </tr>\n                            <tr>\n                                <td class=\"label-col\">Chi ph\u00ed logistics xu\u1ea5t kh\u1ea9u:</td>\n                                <td class=\"val-col text-right\">$4,200.00</td>\n                            </tr>\n                            <tr style=\"border-top: 1px solid #e2e8f0; font-weight: 700;\">\n                                <td class=\"label-col\" style=\"color: #059669;\">L\u1ee3i nhu\u1eadn g\u1ed9p th\u1ef1c t\u1ebf:</td>\n                                <td class=\"val-col text-right\" style=\"color: #059669; font-size: 13.5px;\">$15,800.00</td>\n                            </tr>\n                        </table>\n                    </div>\n                </div>\n            </div>\n        </div>\n\n                <!-- TAB 4: LOGISTICS AI COPILOT WORKSPACE (MODERN GEMINI/CLAUDE/CHATGPT STYLE) -->\n        <div class=\"logistics-tab-pane\" id=\"tab-pane-ai-copilot\">\n            <div class=\"lw-copilot-container\">\n                <!-- Left: Modern Chat Sessions Sidebar (Collapsible) -->\n                <aside class=\"lw-copilot-sessions-panel\">\n                    <div class=\"lw-copilot-sessions-header\">\n                        <button id=\"copilot-btn-new-chat\" class=\"lw-btn-new-chat\" title=\"T\u1ea1o cu\u1ed9c h\u1ed9i tho\u1ea1i m\u1edbi\">\n                            <svg width=\"15\" height=\"15\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2.5\" stroke-linecap=\"round\" stroke-linejoin=\"round\">\n                                <line x1=\"12\" y1=\"5\" x2=\"12\" y2=\"19\"></line>\n                                <line x1=\"5\" y1=\"12\" x2=\"19\" y2=\"12\"></line>\n                            </svg>\n                            <span>Cu\u1ed9c h\u1ed9i tho\u1ea1i m\u1edbi</span>\n                        </button>\n                    </div>\n                    <div class=\"lw-copilot-search-wrap\">\n                        <svg class=\"lw-copilot-search-icon\" width=\"13\" height=\"13\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#94a3b8\" stroke-width=\"2\">\n                            <circle cx=\"11\" cy=\"11\" r=\"8\"></circle>\n                            <line x1=\"21\" y1=\"21\" x2=\"16.65\" y2=\"16.65\"></line>\n                        </svg>\n                        <input type=\"text\" id=\"copilot-session-search\" class=\"form-control lw-copilot-search-input\" placeholder=\"T\u00ecm ki\u1ebfm h\u1ed9i tho\u1ea1i...\">\n                    </div>\n                    <div class=\"lw-copilot-sessions-list\" id=\"copilot-sessions-list\">\n                        <div class=\"lw-session-group-title\">G\u1ea7n \u0111\u00e2y</div>\n                        <div class=\"lw-session-item active\" data-prompt=\"Ph\u00e2n t\u00edch chi ti\u1ebft nguy\u00ean nh\u00e2n sai l\u1ec7ch chi ph\u00ed th\u1ef1c t\u1ebf so v\u1edbi ng\u00e2n s\u00e1ch d\u1ef1 to\u00e1n c\u1ee7a h\u1ed3 s\u01a1 IMP-2026-001\">\n                            <svg class=\"lw-session-icon\" width=\"14\" height=\"14\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\">\n                                <path d=\"M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z\"></path>\n                            </svg>\n                            <div class=\"lw-session-info\">\n                                <span class=\"lw-session-title\">Ph\u00e2n t\u00edch sai l\u1ec7ch chi ph\u00ed IMP-2026-001</span>\n                                <span class=\"lw-session-time\">10:45 AM</span>\n                            </div>\n                        </div>\n                        <div class=\"lw-session-item\" data-prompt=\"Cho bi\u1ebft t\u1ecda \u0111\u1ed9 AIS hi\u1ec7n t\u1ea1i, v\u1eadn t\u1ed1c h\u1ea3i l\u00fd v\u00e0 d\u1ef1 b\u00e1o th\u1eddi gian c\u1eadp c\u1ea3ng \u0110\u00e0 N\u1eb5ng c\u1ee7a t\u00e0u Maersk Mc-Kinney Moller\">\n                            <svg class=\"lw-session-icon\" width=\"14\" height=\"14\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\">\n                                <path d=\"M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z\"></path>\n                            </svg>\n                            <div class=\"lw-session-info\">\n                                <span class=\"lw-session-title\">Tra c\u1ee9u l\u1ecbch t\u00e0u Maersk Mc-Kinney</span>\n                                <span class=\"lw-session-time\">09:12 AM</span>\n                            </div>\n                        </div>\n                        <div class=\"lw-session-item\" data-prompt=\"Theo Th\u00f4ng t\u01b0 85/2026/TT-BTC, m\u00e1y m\u00f3c thi\u1ebft b\u1ecb th\u00e1o r\u1eddi ho\u1eb7c ch\u01b0a l\u1eafp r\u00e1p \u0111\u01b0\u1ee3c ph\u00e2n lo\u1ea1i theo quy t\u1eafc n\u00e0o v\u00e0 th\u1ee7 t\u1ee5c tr\u1eeb l\u00f9i ra sao?\">\n                            <svg class=\"lw-session-icon\" width=\"14\" height=\"14\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\">\n                                <path d=\"M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z\"></path>\n                            </svg>\n                            <div class=\"lw-session-info\">\n                                <span class=\"lw-session-title\">Th\u00f4ng t\u01b0 85/2026 m\u00e1y m\u00f3c th\u00e1o r\u1eddi</span>\n                                <span class=\"lw-session-time\">14 Oct</span>\n                            </div>\n                        </div>\n                    </div>\n                    <!-- Bottom Knowledge Corpus Badge -->\n                    <div class=\"lw-copilot-sidebar-footer\">\n                        <a href=\"/app/rag-knowledge-base#knowledge\" class=\"lw-kb-status-link\" title=\"Xem Kho tri th\u1ee9c RAG\">\n                            <span class=\"lw-status-indicator-dot\"></span>\n                            <span class=\"lw-status-text\" id=\"copilot-rag-status-text\"><strong>RAG Corpus:</strong> \u0110ang k\u1ebft n\u1ed1i...</span>\n                        </a>\n                    </div>\n                </aside>\n\n                <!-- Right: Modern Chat Conversation Canvas -->\n                <main class=\"lw-copilot-chat-workspace\">\n                    <!-- Modern Clean Header Bar -->\n                    <div class=\"lw-copilot-chat-header\">\n                        <div class=\"lw-copilot-title-group\">\n                            <div class=\"lw-copilot-avatar\">\n                                <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2.5\" stroke-linecap=\"round\" stroke-linejoin=\"round\">\n                                    <polygon points=\"13 2 3 14 12 14 11 22 21 10 12 10 13 2\"></polygon>\n                                </svg>\n                            </div>\n                            <div>\n                                <div class=\"lw-model-badge\">\n                                    <span class=\"lw-model-name\">Logistics AI Copilot</span>\n                                    <span class=\"lw-model-tag\">v2.4 \u2022 Hybrid RAG</span>\n                                </div>\n                            </div>\n                        </div>\n                        <div class=\"lw-copilot-actions\">\n                            <div class=\"tc-select-case-group\" style=\"margin: 0; display: flex; align-items: center; gap: 6px;\">\n                                <span style=\"font-size: 12px; font-weight: 600; color: #64748b;\">H\u1ed3 s\u01a1:</span>\n                                <select id=\"copilot-context-case\" class=\"form-control tc-case-select-dropdown\" style=\"height: 32px; font-size: 12px; min-width: 160px; border-radius: 6px;\">\n                                    <!-- Populated dynamically via API -->\n                                </select>\n                            </div>\n                            <button class=\"btn btn-default btn-xs\" id=\"copilot-btn-clear\" title=\"X\u00f3a m\u00e0n h\u00ecnh tr\u00f2 chuy\u1ec7n\" style=\"border-radius: 6px; padding: 5px 10px;\">\n                                <i class=\"fa fa-trash-o\"></i> X\u00f3a\n                            </button>\n                        </div>\n                    </div>\n\n                    <!-- Messages stream thread -->\n                    <div class=\"lw-copilot-messages-thread\" id=\"copilot-messages-thread\">\n                        <!-- Welcome hero banner with ChatGPT/Claude style prompt cards -->\n                        <div class=\"lw-copilot-welcome-box\">\n                            <div class=\"lw-welcome-hero-badge\">\n                                <svg width=\"26\" height=\"26\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#0284c7\" stroke-width=\"2.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\">\n                                    <path d=\"M12 2L2 7l10 5 10-5-10-5z\"></path>\n                                    <path d=\"M2 17l10 5 10-5\"></path>\n                                    <path d=\"M2 12l10 5 10-5\"></path>\n                                </svg>\n                            </div>\n                            <h3 class=\"lw-welcome-title\">Tr\u1ee3 L\u00fd AI Nghi\u1ec7p V\u1ee5 Logistics & Ngo\u1ea1i Th\u01b0\u01a1ng</h3>\n                            <p class=\"lw-welcome-sub\">\n                                K\u1ebft n\u1ed1i d\u1eef li\u1ec7u th\u1eddi gian th\u1ef1c t\u1eeb Bi\u1ec3u thu\u1ebf XNK, Th\u00f4ng t\u01b0 85/2026/TT-BTC, V\u1eadn \u0111\u01a1n DCSA v\u00e0 Ph\u00e2n b\u1ed5 Landed Cost ERPNext.\n                            </p>\n                            <div class=\"lw-starter-cards-grid\">\n                                <div class=\"lw-starter-card\" data-prompt=\"Theo Th\u00f4ng t\u01b0 85/2026/TT-BTC, m\u00e1y m\u00f3c thi\u1ebft b\u1ecb th\u00e1o r\u1eddi ho\u1eb7c ch\u01b0a l\u1eafp r\u00e1p \u0111\u01b0\u1ee3c ph\u00e2n lo\u1ea1i theo quy t\u1eafc n\u00e0o v\u00e0 th\u1ee7 t\u1ee5c tr\u1eeb l\u00f9i ra sao?\">\n                                    <div class=\"lw-card-icon icon-blue\">\n                                        <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\"><path d=\"M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z\"></path><polyline points=\"14 2 14 8 20 8\"></polyline><line x1=\"16\" y1=\"13\" x2=\"8\" y2=\"13\"></line><line x1=\"16\" y1=\"17\" x2=\"8\" y2=\"17\"></line><polyline points=\"10 9 9 9 8 9\"></polyline></svg>\n                                    </div>\n                                    <div class=\"lw-card-title\">Th\u00f4ng t\u01b0 85/2026/TT-BTC & GIR 2(a)</div>\n                                    <div class=\"lw-card-desc\">Quy t\u1eafc ph\u00e2n lo\u1ea1i m\u00e1y m\u00f3c th\u00e1o r\u1eddi v\u00e0 th\u1ee7 t\u1ee5c phi\u1ebfu tr\u1eeb l\u00f9i linh ki\u1ec7n.</div>\n                                </div>\n\n                                <div class=\"lw-starter-card\" data-prompt=\"Ph\u00e2n t\u00edch chi ti\u1ebft nguy\u00ean nh\u00e2n sai l\u1ec7ch chi ph\u00ed th\u1ef1c t\u1ebf so v\u1edbi ng\u00e2n s\u00e1ch d\u1ef1 to\u00e1n c\u1ee7a h\u1ed3 s\u01a1 IMP-2026-001\">\n                                    <div class=\"lw-card-icon icon-emerald\">\n                                        <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\"><line x1=\"12\" y1=\"1\" x2=\"12\" y2=\"23\"></line><path d=\"M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6\"></path></svg>\n                                    </div>\n                                    <div class=\"lw-card-title\">Ph\u00e2n t\u00edch sai l\u1ec7ch Landed Cost</div>\n                                    <div class=\"lw-card-desc\">Ki\u1ec3m tra ch\u00eanh l\u1ec7ch chi ph\u00ed th\u1ef1c t\u1ebf vs d\u1ef1 to\u00e1n l\u00f4 h\u00e0ng IMP-2026-001 (+9.2%).</div>\n                                </div>\n\n                                <div class=\"lw-starter-card\" data-prompt=\"Cho bi\u1ebft t\u1ecda \u0111\u1ed9 AIS hi\u1ec7n t\u1ea1i, v\u1eadn t\u1ed1c h\u1ea3i l\u00fd v\u00e0 d\u1ef1 b\u00e1o th\u1eddi gian c\u1eadp c\u1ea3ng \u0110\u00e0 N\u1eb5ng c\u1ee7a t\u00e0u Maersk Mc-Kinney Moller\">\n                                    <div class=\"lw-card-icon icon-cyan\">\n                                        <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\"><circle cx=\"12\" cy=\"12\" r=\"10\"></circle><polygon points=\"16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76\"></polygon></svg>\n                                    </div>\n                                    <div class=\"lw-card-title\">Theo d\u00f5i t\u00e0u Maersk v\u1ec1 \u0110\u00e0 N\u1eb5ng</div>\n                                    <div class=\"lw-card-desc\">T\u1ecda \u0111\u1ed9 AIS th\u1ef1c t\u1ebf, v\u1eadn t\u1ed1c h\u1ea3i l\u00fd v\u00e0 d\u1ef1 b\u00e1o th\u1eddi gian c\u1eadp c\u1ea3ng Ti\u00ean Sa.</div>\n                                </div>\n\n                                <div class=\"lw-starter-card\" data-prompt=\"Gi\u1ea3i th\u00edch Ch\u00fa gi\u1ea3i 4 v\u00e0 5 Ph\u1ea7n XVI v\u1ec1 ph\u00e2n lo\u1ea1i t\u1ed5 h\u1ee3p thi\u1ebft b\u1ecb m\u00e1y m\u00f3c li\u00ean k\u1ebft ch\u1ee9c n\u0103ng\">\n                                    <div class=\"lw-card-icon icon-amber\">\n                                        <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\"><path d=\"M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z\"></path><path d=\"M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z\"></path></svg>\n                                    </div>\n                                    <div class=\"lw-card-title\">Ch\u00fa gi\u1ea3i Ph\u1ea7n XVI & Bi\u1ec3u thu\u1ebf</div>\n                                    <div class=\"lw-card-desc\">Ch\u00fa gi\u1ea3i 4 & 5 Ph\u1ea7n XVI v\u1ec1 t\u1ed5 h\u1ee3p thi\u1ebft b\u1ecb v\u00e0 quy tr\u00ecnh tr\u1eeb l\u00f9i h\u1ea3i quan.</div>\n                                </div>\n                            </div>\n                        </div>\n\n                        <!-- Chat Messages List -->\n                        <div id=\"copilot-chat-history\"></div>\n                    </div>\n\n                    <!-- Modern Claude/ChatGPT style bottom floating input box -->\n                    <div class=\"lw-copilot-input-area\">\n                        <div class=\"lw-copilot-input-box\">\n                            <textarea id=\"copilot-input-textarea\" class=\"lw-copilot-textarea\" placeholder=\"H\u1ecfi AI Copilot v\u1ec1 Th\u00f4ng t\u01b0 85, ph\u00e2n b\u1ed5 gi\u00e1 v\u1ed1n, h\u00e0nh tr\u00ecnh t\u00e0u... (Enter g\u1eedi, Shift+Enter xu\u1ed1ng d\u00f2ng)\" rows=\"1\"></textarea>\n                            <button id=\"copilot-btn-send\" class=\"lw-copilot-send-btn\" title=\"G\u1eedi c\u00e2u h\u1ecfi\" disabled>\n                                <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2.5\" stroke-linecap=\"round\" stroke-linejoin=\"round\">\n                                    <line x1=\"12\" y1=\"19\" x2=\"12\" y2=\"5\"></line>\n                                    <polyline points=\"5 12 12 5 19 12\"></polyline>\n                                </svg>\n                            </button>\n                        </div>\n                    </div>\n                </main>\n            </div>\n        </div>\n    </div>\n</div>";
// Copyright (c) 2026, Logistics Wizard and contributors
// For license information, please see license.txt

/**
 * Logistics Wizard - Unified Management Hub
 * Bao gồm 2 Phân hệ Nghiệp vụ:
 * 1. Trade Case Overview (Hồ sơ Điều hành Ngoại thương Trung tâm)
 * 2. Shipment Tracking Hub (Trung tâm Quản trị Vận chuyển Toàn cầu)
 */

class UnifiedLogisticsHub {
    constructor(wrapper) {
        this.wrapper = wrapper;
        this.currentTab = 'executive';
        this.currentCaseId = '';
        this.executiveDashboard = wrapper ? wrapper.executive_dashboard : null;
        this.trackingHub = wrapper ? wrapper.shipment_tracking_hub : null;
        this.overviewController = wrapper ? wrapper.trade_case_overview : null;
        this.tradeCostDashboard = wrapper ? wrapper.trade_cost_dashboard : null;
        this.aiCopilot = wrapper ? wrapper.logistics_ai_copilot : null;
    }

    switch_tab(tabName, options) {
        options = options || {};
        if (typeof options === 'string') options = {case_id: options};
        if (options.case_id) this.currentCaseId = options.case_id;
        this.currentTab = tabName;
        const $page = this.wrapper ? $(this.wrapper) : $(document);

        let targetKey = 'executive';
        if (tabName === 'overview' || tabName === 'trade-case' || tabName === 'dossier') {
            targetKey = 'overview';
        } else if (tabName === 'tracking' || tabName === 'shipment-tracking-hub') {
            targetKey = 'tracking';
        } else if (tabName === 'cost' || tabName === 'trade-cost' || tabName === 'trade-cost-dashboard') {
            targetKey = 'cost';
        } else if (tabName === 'copilot' || tabName === 'ai-copilot' || tabName === 'logistics-ai-chatbot') {
            targetKey = 'copilot';
        } else if (tabName === 'executive' || tabName === 'exec' || tabName === 'command-center') {
            targetKey = 'executive';
        }

        // 1. Update active sidebar tab button
        $page.find('.logistics-nav-tab').removeClass('active');
        if (targetKey === 'executive') $page.find('#btn-tab-executive').addClass('active');
        else if (targetKey === 'overview') $page.find('#btn-tab-overview').addClass('active');
        else if (targetKey === 'tracking') $page.find('#btn-tab-tracking').addClass('active');
        else if (targetKey === 'cost') $page.find('#btn-tab-cost').addClass('active');
        else if (targetKey === 'copilot') $page.find('#btn-tab-copilot').addClass('active');

        // 2. Hide all tab panes cleanly without jQuery .hide() / inline display styles
        const $panes = $page.find('.logistics-tab-pane');
        $panes.removeClass('active').removeAttr('style');

        // 3. Show target pane with forced reflow for smooth keyframe entrance animation
        let targetSelector = '#tab-pane-executive';
        if (targetKey === 'overview') targetSelector = '#tab-pane-trade-case';
        else if (targetKey === 'tracking') targetSelector = '#tab-pane-shipment-tracking';
        else if (targetKey === 'cost') targetSelector = '#tab-pane-trade-cost';
        else if (targetKey === 'copilot') targetSelector = '#tab-pane-ai-copilot';

        const $target = $page.find(targetSelector);
        if ($target.length) {
            void $target[0].offsetWidth; // trigger reflow
            $target.addClass('active');
        }

        // 4. Update Desk Page Title
        if (this.wrapper && this.wrapper.shipment_tracking_hub && this.wrapper.shipment_tracking_hub.page) {
            const titles = {
                executive: __('Executive Logistics Command Center'),
                overview: __('Trade Case Dossier'),
                tracking: __('Shipment Tracking Hub'),
                cost: __('Trade Cost & Landed Cost Dashboard'),
                copilot: __('Logistics AI Copilot')
            };
            this.wrapper.shipment_tracking_hub.page.set_title(titles[targetKey] || titles.executive);
        }

        // 5. Trigger sub-controller logic lazily for the active tab only
        if (targetKey === 'executive') {
            if (this.executiveDashboard) {
                this.executiveDashboard.load_data();
            }
        } else if (targetKey === 'tracking') {
            if (this.trackingHub) {
                if (typeof this.trackingHub.ensure_init === 'function') {
                    this.trackingHub.ensure_init();
                }
                if (this.trackingHub.map) {
                    setTimeout(() => {
                        this.trackingHub.map.invalidateSize();
                    }, 150);
                }

                if (options.shipment_id) {
                    if (this.trackingHub.data) {
                        this.trackingHub.select_shipment(options.shipment_id);
                    }
                    this.trackingHub.refresh(options.shipment_id);
                } else {
                    const currentShp = (this.trackingHub.selectedShipment && this.trackingHub.selectedShipment.name) || null;
                    this.trackingHub.refresh(currentShp);
                }
            }
        } else if (targetKey === 'overview') {
            if (this.overviewController) {
                if (!this.overviewController._initialized) {
                    this.overviewController.init(options.case_id || this.currentCaseId || '');
                } else if (options.case_id) {
                    this.overviewController.load_case(options.case_id);
                } else if (!this.overviewController.currentData) {
                    this.overviewController.load_case(this.currentCaseId || '');
                }
            }
        } else if (targetKey === 'cost') {
            if (this.tradeCostDashboard) {
                if (typeof this.tradeCostDashboard.ensure_init === 'function') {
                    this.tradeCostDashboard.ensure_init();
                }
                let savedId = '';
                if (typeof window !== 'undefined' && window.sessionStorage) {
                    try { savedId = window.sessionStorage.getItem('lw_active_case_id') || ''; } catch (_) {}
                }
                const caseId = options.case_id || this.currentCaseId || savedId || '';
                this.tradeCostDashboard.load_data(caseId);
            }
        } else if (targetKey === 'copilot') {
            if (this.aiCopilot) {
                if (!this.aiCopilot._initialized) {
                    this.aiCopilot._initialized = true;
                    this.aiCopilot.init();
                }
                // Only attach a case when explicitly passed via options.case_id; never auto-attach stale lw_active_case_id
                const copilotOpts = (options && options.case_id) ? { case_id: options.case_id } : {};
                this.aiCopilot.on_tab_shown(copilotOpts);
            }
        }
    }
}

function make_page_full_bleed(wrapper) {
    if (!wrapper) return;
    try {
        const $w = $(wrapper);
        $w.addClass('logistics-full-bleed-page');
        const $pageContainer = $w.closest('.page-container');
        if ($pageContainer.length) {
            $pageContainer.addClass('logistics-full-width');
            $pageContainer.css({ 'max-width': '100%', 'padding': '0', 'margin': '0', 'width': '100%' });
        }
        $w.find('.page-content.container').removeClass('container').addClass('container-fluid');
        $w.find('.container').removeClass('container').addClass('container-fluid');
        $w.find('.page-body, .page-content, .container-fluid, .layout-main-section-wrapper, .layout-main-section, .layout-main').css({
            'max-width': '100%',
            'width': '100%',
            'padding': '0',
            'margin': '0',
            'border': 'none',
            'box-shadow': 'none',
            'background': 'transparent'
        });
    } catch (e) {
        console.warn('make_page_full_bleed warning:', e);
    }
}

const LOGISTICS_PAGE_CONFIGS = {
    'trade-case-overview': 'overview',
    'executive-dashboard': 'executive',
    'shipment-tracking-hub': 'tracking',
    'trade-cost-dashboard': 'cost',
    'logistics-ai-copilot': 'copilot',
    'managementLogistic': 'overview',
    'managementlogistic': 'overview',
    'management-logistic': 'overview',
    'management_logistic': 'overview',
    'manageLogistic': 'overview',
    'managelogistic': 'overview',
    'manage-logistic': 'overview',
    'manage_logistic': 'overview'
};

function init_logistics_hub_page(pageName, defaultTab, wrapper) {
    if (!wrapper) return;
    make_page_full_bleed(wrapper);

    if (!wrapper.unifiedHub) {
        wrapper.executive_dashboard = new ExecutiveDashboardController(wrapper);
        wrapper.shipment_tracking_hub = new ShipmentTrackingHub(wrapper, pageName);
        wrapper.trade_case_overview = new TradeCaseOverviewController(wrapper, wrapper.shipment_tracking_hub);
        wrapper.trade_cost_dashboard = new EmbeddedTradeCostDashboardController(wrapper);
        wrapper.logistics_ai_copilot = new EmbeddedLogisticsAICopilot(wrapper);
        wrapper.unifiedHub = new UnifiedLogisticsHub(wrapper);
        wrapper.unifiedHub.executiveDashboard = wrapper.executive_dashboard;
        wrapper.unifiedHub.trackingHub = wrapper.shipment_tracking_hub;
        wrapper.unifiedHub.overviewController = wrapper.trade_case_overview;
        wrapper.unifiedHub.tradeCostDashboard = wrapper.trade_cost_dashboard;
        wrapper.unifiedHub.aiCopilot = wrapper.logistics_ai_copilot;
        wrapper.executive_dashboard.unifiedHub = wrapper.unifiedHub;
        wrapper.trade_case_overview.unifiedHub = wrapper.unifiedHub;
        wrapper.trade_cost_dashboard.unifiedHub = wrapper.unifiedHub;
        wrapper.logistics_ai_copilot.unifiedHub = wrapper.unifiedHub;

        wrapper.switch_to_tab = function (tabName, extraParam) {
            if (typeof extraParam === 'string') {
                if (tabName === 'shipment-tracking-hub' || tabName === 'tracking') {
                    wrapper.unifiedHub.switch_tab('tracking', { shipment_id: extraParam });
                } else if (tabName === 'cost' || tabName === 'trade-cost' || tabName === 'trade-cost-dashboard') {
                    wrapper.unifiedHub.switch_tab('cost', { case_id: extraParam });
                } else if (tabName === 'copilot' || tabName === 'ai-copilot') {
                    wrapper.unifiedHub.switch_tab('copilot', extraParam ? { case_id: extraParam } : {});
                } else if (tabName === 'executive' || tabName === 'exec') {
                    wrapper.unifiedHub.switch_tab('executive');
                } else {
                    wrapper.unifiedHub.switch_tab('overview', { case_id: extraParam });
                }
            } else {
                wrapper.unifiedHub.switch_tab(tabName, extraParam);
            }
        };

        setup_logistics_hub_tabs(wrapper);
        if (typeof window !== 'undefined' && window.initLogisticsAIWidget) {
            window.initLogisticsAIWidget();
        }
        make_page_full_bleed(wrapper);
    }

    show_logistics_hub_page(wrapper, defaultTab);
}

function show_logistics_hub_page(wrapper, defaultTab) {
    if (!wrapper || !wrapper.unifiedHub) return;
    make_page_full_bleed(wrapper);
    let focusShipment = null;
    let focusCase = null;
    let explicitCase = false;
    let focusException = null;
    let focusAction = null;
    let targetTab = defaultTab || 'overview';
    if (frappe.route_options) {
        if (frappe.route_options.shipment) {
            focusShipment = frappe.route_options.shipment;
            targetTab = 'tracking';
        }
        if (frappe.route_options.case_id) {
            focusCase = frappe.route_options.case_id;
            explicitCase = true;
            if (!frappe.route_options.tab && !['cost','trade-cost','trade-cost-dashboard'].includes(targetTab)) targetTab = 'overview';
        }
        if (frappe.route_options.tab) {
            targetTab = frappe.route_options.tab;
        }
        focusException = frappe.route_options.exception || null;
        focusAction = frappe.route_options.action || null;
        frappe.route_options = null;
    }

    const query = frappe.utils.get_query_params ? frappe.utils.get_query_params() : {};
    if (!focusCase && query.case_id) {
        focusCase = query.case_id;
        explicitCase = true;
    }
    if (!focusException && query.exception) focusException = query.exception;
    if (!focusAction && query.action) focusAction = query.action;
    if (typeof window !== 'undefined' && window.location && window.location.search) {
        try {
            const urlParams = new URLSearchParams(window.location.search);
            if (!focusShipment && urlParams.get('shipment')) {
                focusShipment = urlParams.get('shipment');
                targetTab = 'tracking';
            }
            if (!focusCase && urlParams.get('case_id')) {
                focusCase = urlParams.get('case_id');
                explicitCase = true;
                if (!urlParams.get('tab') && !['cost','trade-cost','trade-cost-dashboard'].includes(targetTab)) targetTab = 'overview';
            }
            if (urlParams.get('tab')) {
                targetTab = urlParams.get('tab');
            }
            if (!focusException && urlParams.get('exception')) focusException = urlParams.get('exception');
            if (!focusAction && urlParams.get('action')) focusAction = urlParams.get('action');
        } catch (_) {}
    }
    wrapper.pendingFocusException = focusException;
    wrapper.pendingFocusAction = focusAction;
    if (!focusCase && !focusShipment && targetTab !== 'copilot' && targetTab !== 'ai-copilot') {
        try {
            focusCase = wrapper.unifiedHub.currentCaseId || (typeof sessionStorage !== 'undefined' && sessionStorage.getItem('lw_active_case_id')) || null;
        } catch (_) {}
    }
    if ((targetTab === 'copilot' || targetTab === 'ai-copilot') && wrapper.unifiedHub && wrapper.unifiedHub.switch_tab) {
        wrapper.unifiedHub.switch_tab('copilot', (explicitCase && focusCase) ? { case_id: focusCase } : {});
    } else if (focusShipment && wrapper.switch_to_tab) {
        wrapper.switch_to_tab('tracking', focusShipment);
    } else if (focusCase && wrapper.switch_to_tab && targetTab !== 'tracking') {
        wrapper.switch_to_tab(targetTab, focusCase);
    } else if (wrapper.switch_to_tab) {
        wrapper.switch_to_tab(targetTab);
    }
}

function register_logistics_hub_page(pageName, defaultTab) {
    if (typeof frappe !== 'undefined' && frappe.pages && frappe.pages[pageName]) {
        frappe.pages[pageName].on_page_load = function (wrapper) {
            init_logistics_hub_page(pageName, defaultTab, wrapper);
        };
        frappe.pages[pageName].on_page_show = function (wrapper) {
            show_logistics_hub_page(wrapper, defaultTab);
        };
    }
}

/**
 * ExecutiveDashboardController
 * Trung tâm chỉ huy vận hành vĩ mô (Macro Operations Command Center)
 * Hiển thị trực quan toàn bộ sức khỏe hệ thống, phễu luồng hàng, cơ cấu chi phí và radar sự cố
 */
class ExecutiveDashboardController {
    constructor(wrapper) {
        this.wrapper = wrapper;
        this.data = null;
        this.currentTimeRange = 'all';
        this.bind_events();
    }

    _$find(selector) {
        return this.wrapper ? $(this.wrapper).find(selector) : $(selector);
    }

    is_manager() {
        if (typeof frappe === 'undefined') return false;
        if (frappe.session && frappe.session.user === 'Administrator') return true;
        if (Array.isArray(frappe.user_roles) && (frappe.user_roles.includes('System Manager') || frappe.user_roles.includes('Logistics Manager'))) return true;
        if (frappe.user && typeof frappe.user.has_role === 'function' && (frappe.user.has_role('System Manager') || frappe.user.has_role('Logistics Manager'))) return true;
        return false;
    }

    bind_events() {
        const self = this;
        const $scope = this.wrapper ? $(this.wrapper) : $(document);
        $scope.find('#exec-btn-workload-sla').toggle(this.is_manager());

        $scope.off('click.execDash', '#exec-btn-refresh').on('click.execDash', '#exec-btn-refresh', function (e) {
            e.preventDefault();
            self.load_data();
        });

        $scope.off('click.execDash', '#exec-btn-workload-sla').on('click.execDash', '#exec-btn-workload-sla', function (e) {
            e.preventDefault();
            self.open_workload_sla_modal();
        });

        $scope.off('change.execDash', '#exec-time-range').on('change.execDash', '#exec-time-range', function () {
            self.currentTimeRange = $(this).val();
            self.load_data();
        });

        // Clicking on Action Alert buttons routes directly to the relevant resolution screen
        $scope.off('click.execDash', '.exec-action-btn').on('click.execDash', '.exec-action-btn', function (e) {
            e.preventDefault();
            const $btn = $(this);
            const caseId = $btn.attr('data-case') || '';
            const rawRoute = $btn.attr('data-route') || '';
            const rawOpts = $btn.attr('data-route-options') || '';
            let route = null;
            let routeOpts = null;
            try { if (rawRoute) route = JSON.parse(rawRoute); } catch (err) { route = null; }
            try { if (rawOpts) routeOpts = JSON.parse(rawOpts); } catch (err) { routeOpts = null; }

            if (typeof frappe !== 'undefined' && frappe.set_route) {
                if (Array.isArray(route) && route.length > 0) {
                    if (routeOpts && Object.keys(routeOpts).length > 0) {
                        frappe.route_options = routeOpts;
                    }
                    frappe.set_route.apply(frappe, route);
                    return;
                }
                frappe.route_options = { case_id: caseId, tab: 'overview' };
                frappe.set_route('trade-case-overview');
            } else if (caseId && self.wrapper && self.wrapper.unifiedHub) {
                self.wrapper.unifiedHub.switch_tab('overview', { case_id: caseId });
            }
        });

        $scope.off('click.execDash', '.exec-resolve-btn').on('click.execDash', '.exec-resolve-btn', function (e) {
            e.preventDefault();
            const excId = $(this).attr('data-exception') || '';
            if (excId && typeof frappe !== 'undefined' && frappe.set_route) {
                frappe.set_route('Form', 'Shipment Exception', excId);
            }
        });

        // Clicking on Priority Watchlist row/button opens Trade Case Overview directly
        $scope.off('click.execDash', '.exec-priority-open-btn').on('click.execDash', '.exec-priority-open-btn', function (e) {
            e.preventDefault();
            const caseId = $(this).attr('data-case') || '';
            if (!caseId) return;
            if (typeof frappe !== 'undefined' && frappe.set_route) {
                frappe.route_options = { case_id: caseId, tab: 'overview' };
                frappe.set_route('trade-case-overview');
            } else if (self.wrapper && self.wrapper.unifiedHub) {
                self.wrapper.unifiedHub.switch_tab('overview', { case_id: caseId });
            }
        });

        // Clicking on Bottleneck Pills opens corresponding filtered list or page
        $scope.off('click.execDash', '.exec-bottleneck-pill').on('click.execDash', '.exec-bottleneck-pill', function (e) {
            e.preventDefault();
            const target = $(this).attr('data-target') || '';
            if (typeof frappe === 'undefined' || !frappe.set_route) return;
            if (target === 'missing-docs') {
                frappe.route_options = { status: ['in', ['Missing', 'Expired']], is_mandatory: 1 };
                frappe.set_route('List', 'Trade Document');
            } else if (target === 'customs') {
                frappe.route_options = { workflow_status: ['in', ['Declared', 'Processing', 'Rejected']] };
                frappe.set_route('List', 'Customs Declaration');
            } else if (target === 'stale') {
                frappe.set_route('shipment-tracking-hub');
            } else if (target === 'lcv') {
                frappe.route_options = { cost_finalization_status: ['not in', ['ALLOCATED', 'FINALIZED']] };
                frappe.set_route('List', 'Trade Cost Sheet');
            } else if (target === 'warehouse') {
                frappe.route_options = { discrepancy_alert: 1 };
                frappe.set_route('List', 'Trade Warehouse Receipt');
            } else if (target === 'actions') {
                frappe.route_options = { status: ['in', ['Open', 'In Progress']] };
                frappe.set_route('List', 'Trade Action Item');
            }
        });

        // Clicking on Health Legend items filters Trade Case list
        $scope.off('click.execDash', '.exec-legend-filter').on('click.execDash', '.exec-legend-filter', function (e) {
            e.preventDefault();
            const healthVal = $(this).attr('data-health') || '';
            if (healthVal && typeof frappe !== 'undefined' && frappe.set_route) {
                frappe.route_options = { overall_health: healthVal };
                frappe.set_route('List', 'Trade Case');
            }
        });

        // Clicking on a pipeline step opens filtered Trade Case list for that operational gate
        $scope.off('click.execDash', '.pipeline-step').on('click.execDash', '.pipeline-step', function (e) {
            e.preventDefault();
            const stepKey = $(this).attr('data-step') || $(this).data('step');
            const STAGE_MAP = {
                order: ['PO', 'SO'],
                booking: ['Booking', 'Export Port'],
                transit: ['In Transit'],
                customs: ['Import Port', 'Customs'],
                delivery: ['Warehouse', 'Cost Finalization']
            };
            const stages = STAGE_MAP[stepKey];
            if (stages && typeof frappe !== 'undefined' && frappe.set_route) {
                frappe.route_options = { current_stage: ['in', stages], status: ['not in', ['Closed', 'Cancelled', 'Completed']] };
                frappe.set_route('List', 'Trade Case');
            }
        });
    }

    open_workload_sla_modal() {
        const esc = v => frappe.utils.escape_html(String(v == null ? '' : v));
        const DEPT_LABEL = { Logistics: 'Điều vận', Customs: 'Hải quan', Warehouse: 'Kho vận', Accounting: 'Kế toán', Operations: 'Vận hành', Management: 'Quản lý', Procurement: 'Mua hàng' };
        const mapDept = v => DEPT_LABEL[v] || v || '';
        const mapOwner = v => (!v || v === 'Unassigned') ? 'Chưa phân công' : v;
        frappe.call({
            method: 'logistics_wizard.exception_engine.api.get_admin_workload_sla',
            freeze: true,
            freeze_message: __('Đang tổng hợp Workload & SLA nhân sự...'),
            callback: function (r) {
                const res = r && r.message;
                if (!res || res.success === false) {
                    frappe.msgprint(esc((res && res.error) || 'Không tải được dữ liệu Workload & SLA.'));
                    return;
                }
                const s = res.summary || {};
                const wRows = (res.workload || []).map(row => `<tr>
                    <td>
                        <strong style="color:#0f172a;">${esc(row.display_name)}</strong>
                        <div class="text-muted" style="font-size:11px;">${esc((row.departments || []).map(mapDept).join(', ') || 'Điều vận')}</div>
                    </td>
                    <td class="text-right" style="font-variant-numeric:tabular-nums;">${Number(row.open_actions || 0)}</td>
                    <td class="text-right"><span class="lw-sla-pill ${row.overdue_actions ? 'danger' : 'neutral'}">${Number(row.overdue_actions || 0)}</span></td>
                    <td class="text-right" style="font-variant-numeric:tabular-nums;">${Number(row.open_exceptions || 0)} <span class="text-muted" style="font-size:11px;">(${Number(row.critical_exceptions || 0)} Nghiêm trọng)</span></td>
                    <td class="text-right"><span class="lw-sla-pill ${row.overdue_exceptions ? 'danger' : 'neutral'}">${Number(row.overdue_exceptions || 0)}</span></td>
                </tr>`).join('') || '<tr><td colspan="5" class="text-muted text-center" style="padding:14px;">Không có việc hoặc sự cố tồn đọng.</td></tr>';

                const allOverdue = (res.overdue_items || []).slice(0, 30);
                const actionCount = allOverdue.filter(o => String(o.kind) === 'Action').length;
                const excCount = allOverdue.filter(o => String(o.kind) === 'Exception').length;
                const oRowsHtml = allOverdue.map(o => {
                    const isAction = String(o.kind) === 'Action';
                    const kindCls = isAction ? 'action' : 'exception';
                    const kindLabel = isAction ? 'Công việc' : 'Sự cố';
                    return `<tr class="lw-sla-overdue-row" data-kind="${esc(o.kind || '')}">
                        <td style="white-space:nowrap;"><span class="lw-sla-kind-badge ${kindCls}">${esc(kindLabel)}</span></td>
                        <td style="white-space:nowrap;"><strong style="color:#0284c7;">${esc(o.case_id || '--')}</strong></td>
                        <td style="min-width:260px;">${esc(o.title || '')}</td>
                        <td style="white-space:nowrap;color:#334155;">${esc(mapOwner(o.owner))}</td>
                        <td style="white-space:nowrap;color:#b91c1c;font-weight:600;font-variant-numeric:tabular-nums;">${esc(o.due_date || '--')}</td>
                        <td style="text-align:right;white-space:nowrap;">
                            <a href="${esc(o.deep_link || '#')}" class="btn btn-xs btn-default lw-sla-open-link">Mở &rarr;</a>
                        </td>
                    </tr>`;
                }).join('');

                const kpiHtml = `
                    <div class="lw-sla-kpi-grid">
                        <div class="lw-sla-kpi-card">
                            <span class="lw-sla-kpi-label">Công việc đang mở</span>
                            <span class="lw-sla-kpi-val">${Number(s.total_open_actions || 0)}</span>
                        </div>
                        <div class="lw-sla-kpi-card ${Number(s.total_overdue_actions || 0) > 0 ? 'is-danger' : ''}">
                            <span class="lw-sla-kpi-label">Công việc quá hạn</span>
                            <span class="lw-sla-kpi-val">${Number(s.total_overdue_actions || 0)}</span>
                        </div>
                        <div class="lw-sla-kpi-card">
                            <span class="lw-sla-kpi-label">Sự cố đang mở</span>
                            <span class="lw-sla-kpi-val">${Number(s.total_open_exceptions || 0)}</span>
                        </div>
                        <div class="lw-sla-kpi-card ${Number(s.total_overdue_exceptions || 0) > 0 ? 'is-danger' : ''}">
                            <span class="lw-sla-kpi-label">Sự cố quá hạn / Nghiêm trọng</span>
                            <span class="lw-sla-kpi-val">${Number(s.total_overdue_exceptions || 0)} <small>/ ${Number(s.total_critical_exceptions || 0)} NT</small></span>
                        </div>
                    </div>
                `;

                const overdueSectionHtml = allOverdue.length ? `
                    <div class="lw-sla-section-head">
                        <div>
                            <h6 style="margin:0;font-weight:700;color:#0f172a;">Danh sách quá hạn cần xử lý ngay (${allOverdue.length})</h6>
                            <span class="text-muted" style="font-size:11.5px;">Hiển thị tối đa 30 đầu mục ưu tiên quá hạn theo ngày đến hạn</span>
                        </div>
                        <div class="lw-sla-filter-group">
                            <button type="button" class="btn btn-xs btn-default lw-sla-filter-btn active" data-kind="all">Tất cả (${allOverdue.length})</button>
                            <button type="button" class="btn btn-xs btn-default lw-sla-filter-btn" data-kind="Action">Công việc (${actionCount})</button>
                            <button type="button" class="btn btn-xs btn-default lw-sla-filter-btn" data-kind="Exception">Sự cố (${excCount})</button>
                        </div>
                    </div>
                    <div class="lw-sla-overdue-wrap">
                        <table class="lw-sla-table lw-sla-overdue-table">
                            <thead>
                                <tr>
                                    <th>Loại</th>
                                    <th>Hồ sơ</th>
                                    <th>Nội dung cần xử lý</th>
                                    <th>Phụ trách</th>
                                    <th>Hạn xử lý</th>
                                    <th class="text-right">Thao tác</th>
                                </tr>
                            </thead>
                            <tbody>${oRowsHtml}</tbody>
                        </table>
                    </div>
                ` : '<div class="alert alert-success" style="margin-top:12px;margin-bottom:0;font-size:12.5px;">Không có đầu việc hoặc sự cố nào bị quá hạn SLA.</div>';

                const d = new frappe.ui.Dialog({
                    title: __('Bảng tổng hợp Workload & SLA nhân sự (Toàn hệ thống)'),
                    size: 'extra-large',
                    fields: [{
                        fieldname: 'sla_body',
                        fieldtype: 'HTML',
                        options: `
                            <div class="lw-sla-modal-body">
                                ${kpiHtml}
                                <div class="lw-sla-section-head" style="margin-top:14px;">
                                    <h6 style="margin:0;font-weight:700;color:#0f172a;">Phân bổ tải theo nhân sự &amp; phòng ban</h6>
                                </div>
                                <div class="lw-sla-staff-wrap">
                                    <table class="lw-sla-table">
                                        <thead>
                                            <tr>
                                                <th>Nhân sự / Phòng ban</th>
                                                <th class="text-right">Việc mở</th>
                                                <th class="text-right">Việc quá hạn</th>
                                                <th class="text-right">Sự cố mở</th>
                                                <th class="text-right">Sự cố quá hạn</th>
                                            </tr>
                                        </thead>
                                        <tbody>${wRows}</tbody>
                                    </table>
                                </div>
                                ${overdueSectionHtml}
                            </div>
                        `
                    }],
                    primary_action_label: __('Đóng'),
                    primary_action() { d.hide(); }
                });
                if (d.$wrapper) d.$wrapper.addClass('lw-sla-modal');
                d.show();
                const $w = d.fields_dict.sla_body.$wrapper;
                $w.off('click.slaFilter', '.lw-sla-filter-btn').on('click.slaFilter', '.lw-sla-filter-btn', function () {
                    const kind = $(this).attr('data-kind') || 'all';
                    $w.find('.lw-sla-filter-btn').removeClass('active');
                    $(this).addClass('active');
                    const $rows = $w.find('.lw-sla-overdue-row');
                    if (kind === 'all') $rows.show();
                    else $rows.each(function () { $(this).toggle($(this).attr('data-kind') === kind); });
                });
                $w.off('click.slaOpen', '.lw-sla-open-link').on('click.slaOpen', '.lw-sla-open-link', function () {
                    d.hide();
                });
            }
        });
    }

    init() {
        this.load_data();
    }

    load_data() {
        const self = this;
        this._$find('#exec-btn-workload-sla').toggle(this.is_manager());
        const $sel = this._$find('#exec-time-range');
        if ($sel.length && $sel.val()) {
            this.currentTimeRange = $sel.val();
        }
        frappe.call({
            method: "logistics_wizard.api.get_executive_dashboard_summary",
            args: { time_range: self.currentTimeRange },
            callback: function (r) {
                if (r && r.message && r.message.status === 'success') {
                    self.data = r.message.data;
                    self.render();
                } else if (r && r.message && r.message.metrics) {
                    self.data = r.message;
                    self.render();
                }
            }
        });
    }

    render() {
        if (!this.data) return;
        const d = this.data;
        this._$find('#exec-btn-workload-sla').toggle(this.is_manager());

        // 1. Render Macro KPIs (100% Live Metrics, Sub-Labels & Progress Bars)
        if (d.metrics) {
            const m = d.metrics;
            const totalCases = Number(m.total_cases ?? 0);
            const impCases = Number(m.import_cases ?? 0);
            const expCases = Number(m.export_cases ?? 0);
            const impPct = totalCases > 0 ? Math.round((impCases / totalCases) * 100) : 0;
            const expPct = totalCases > 0 ? (100 - impPct) : 0;

            this._$find('#exec-val-total-cases').text(totalCases);
            this._$find('#exec-bar-import').css('width', impPct + '%').attr('title', `Nhập khẩu: ${impCases}`);
            this._$find('#exec-bar-export').css('width', expPct + '%').attr('title', `Xuất khẩu: ${expCases}`);

            const $kpiCards = this._$find('#tab-pane-executive .exec-kpi-card');
            if ($kpiCards.length >= 4) {
                // Card 1: Total cases & Import/Export split
                const closedCases = Number(m.closed_cases ?? Math.max(0, totalCases - Number(m.active_cases ?? totalCases)));
                $kpiCards.eq(0).find('.exec-badge').text(`${Number(m.active_cases ?? totalCases)} đang chạy${closedCases ? ` · ${closedCases} đóng` : ''}`);
                $kpiCards.eq(0).find('.exec-kpi-footer').html(
                    `<span><i class="fa fa-arrow-circle-down text-blue"></i> Nhập khẩu: <strong id="exec-sub-import">${impCases}</strong> (${impPct}%)</span>` +
                    `<span><i class="fa fa-arrow-circle-up text-emerald"></i> Xuất khẩu: <strong id="exec-sub-export">${expCases}</strong> (${expPct}%)</span>`
                );

                // Card 2: In-Transit Shipments & Modality split
                const inTransit = Number(m.in_transit_shipments ?? 0);
                const transitPct = totalCases > 0 ? Math.min(100, Math.round((inTransit / totalCases) * 100)) : 0;
                const mod = d.modality_split || {};
                const seaCnt = Number((mod.sea && mod.sea.count) ?? 0);
                const airCnt = Number((mod.air && mod.air.count) ?? 0);
                this._$find('#exec-val-in-transit').text(inTransit);
                this._$find('#exec-bar-transit').css('width', transitPct + '%');
                $kpiCards.eq(1).find('.exec-badge').text(`${transitPct}% Luồng hàng`);
                $kpiCards.eq(1).find('.exec-kpi-footer').html(
                    `<span><i class="fa fa-ship text-cyan"></i> ${seaCnt} Đường biển</span>` +
                    `<span><i class="fa fa-plane text-blue"></i> ${airCnt} Hàng không</span>`
                );

                // Card 3: Alerts & Delay/Customs/Critical breakdown
                const alertsCnt = Number(m.active_exceptions ?? 0);
                const critCnt = Number(m.critical_exceptions ?? 0);
                const delayedCnt = Number(m.delayed_shipments ?? 0);
                const customsStuck = Number(m.customs_stuck ?? 0);
                const alertPct = totalCases > 0 ? Math.min(100, Math.round((alertsCnt / Math.max(totalCases, 1)) * 100)) : 0;
                this._$find('#exec-val-alerts').text(alertsCnt);
                $kpiCards.eq(2).find('.exec-progress-bar').css('width', alertPct + '%');
                $kpiCards.eq(2).find('.exec-badge')
                    .attr('class', 'exec-badge ' + (critCnt > 0 ? 'exec-badge-danger' : (alertsCnt > 0 ? 'exec-badge-amber' : 'exec-badge-success')))
                    .text(critCnt > 0 ? `${critCnt} Nghiêm trọng` : (alertsCnt > 0 ? 'Cần chú ý' : 'Ổn định'));
                $kpiCards.eq(2).find('.exec-kpi-footer').html(
                    `<span><i class="fa fa-exclamation-triangle text-amber"></i> ${delayedCnt} Trễ lịch ETA</span>` +
                    `<span><i class="fa fa-clock-o text-amber"></i> ${customsStuck} Hạn hải quan</span>`
                );

                // Card 4: Total Spend, Estimated & Variance (including NK/XK split)
                const actualSpend = Number(m.total_spend ?? 0);
                const estSpend = Number(m.total_estimated_spend ?? (d.cost_breakdown && d.cost_breakdown.total_estimated) ?? 0);
                const diffSpend = actualSpend - estSpend;
                const varPct = estSpend > 0 ? Math.round((diffSpend / estSpend) * 1000) / 10 : 0;
                const isOver = diffSpend > 0;
                const diffSign = diffSpend > 0 ? '+' : '-';
                const pctSign = varPct > 0 ? '+' : '';
                const spendBarPct = estSpend > 0 ? Math.min(100, Math.round((actualSpend / estSpend) * 100)) : 0;
                const impVar = Number(m.import_variance_pct ?? 0);
                const expVar = Number(m.export_variance_pct ?? 0);

                this._$find('#exec-val-spend').text('$' + actualSpend.toLocaleString('en-US'));
                $kpiCards.eq(3).find('.exec-badge')
                    .attr('class', 'exec-badge ' + (isOver ? 'exec-badge-amber' : 'exec-badge-success'))
                    .text(isOver ? `${pctSign}${varPct}% Vượt dự toán` : `${pctSign}${varPct}% Tiết kiệm`);
                $kpiCards.eq(3).find('.exec-progress-bar')
                    .attr('class', 'exec-progress-bar ' + (isOver ? 'bg-amber' : 'bg-emerald'))
                    .css('width', spendBarPct + '%');
                $kpiCards.eq(3).find('.exec-kpi-footer').html(
                    `<span>Dự toán: <strong>$${estSpend.toLocaleString('en-US')}</strong></span>` +
                    `<span title="Chênh lệch dự toán Nhập khẩu vs Xuất khẩu">NK ${impVar > 0 ? '+' : ''}${impVar}% · XK ${expVar > 0 ? '+' : ''}${expVar}% · <strong class="${isOver ? 'text-amber' : 'text-emerald'}">${diffSpend === 0 ? '$0' : (diffSign + '$' + Math.abs(diffSpend).toLocaleString('en-US'))}</strong></span>`
                );
            } else {
                this._$find('#exec-sub-import').text(impCases);
                this._$find('#exec-sub-export').text(expCases);
                this._$find('#exec-val-in-transit').text(m.in_transit_shipments ?? 0);
                this._$find('#exec-val-alerts').text(m.active_exceptions ?? 0);
                this._$find('#exec-val-spend').text('$' + Number(m.total_spend ?? 0).toLocaleString('en-US'));
            }

            // 1a. Render Operational Bottlenecks Strip
            const bnIcons = {
                'missing-docs': '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
                'customs': '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>',
                'stale': '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="2" y1="2" x2="22" y2="22"/><path d="M8.5 16.5a5 5 0 0 1 7 0"/><path d="M2 8.82a15 15 0 0 1 4.17-2.65"/><path d="M10.66 5c4.01-.36 8.14.9 11.34 3.76"/><line x1="12" y1="20" x2="12.01" y2="20"/></svg>',
                'lcv': '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="8" y1="6" x2="16" y2="6"/><line x1="8" y1="10" x2="16" y2="10"/><line x1="8" y1="14" x2="12" y2="14"/><line x1="8" y1="18" x2="16" y2="18"/></svg>',
                'warehouse': '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/></svg>',
                'actions': '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 17 2 2 4-4"/><path d="m3 7 2 2 4-4"/><path d="M13 6h8"/><path d="M13 12h8"/><path d="M13 18h8"/></svg>'
            };
            const bottlenecks = [
                { key: 'missing-docs', label: 'Chứng từ thiếu', count: Number(m.missing_documents ?? 0), warn: Number(m.missing_documents ?? 0) > 0, tone: 'danger', sub: 'Chứng từ bắt buộc' },
                { key: 'customs', label: 'Đang / kẹt thông quan', count: Number(m.customs_processing ?? 0), warn: Number(m.customs_stuck ?? 0) > 0, tone: 'amber', sub: `${Number(m.customs_stuck ?? 0)} quá hạn / Đỏ` },
                { key: 'stale', label: 'Mất tín hiệu AIS', count: Number(m.stale_shipments ?? 0), warn: Number(m.stale_shipments ?? 0) > 0, tone: 'amber', sub: 'Vận đơn quá hạn sync' },
                { key: 'lcv', label: 'Chưa chốt LCV / Chi phí', count: Number(m.waiting_cost_finalization ?? 0), warn: Number(m.waiting_cost_finalization ?? 0) > 0, tone: 'amber', sub: 'Chờ quyết toán' },
                { key: 'warehouse', label: 'Bất thường kho / KCS', count: Number(m.warehouse_discrepancies ?? 0), warn: Number(m.warehouse_discrepancies ?? 0) > 0, tone: 'danger', sub: 'Chênh lệch chưa duyệt' },
                { key: 'actions', label: 'Công việc tồn / quá hạn', count: Number(m.open_actions ?? 0), warn: Number(m.overdue_actions ?? 0) > 0, tone: 'danger', sub: `${Number(m.overdue_actions ?? 0)} việc quá hạn` }
            ];
            const bHtml = bottlenecks.map(b => {
                const toneCls = b.warn ? `tone-${b.tone}` : 'tone-neutral';
                return `
                    <button type="button" class="exec-bottleneck-pill ${toneCls}" data-target="${b.key}">
                        <div class="exec-bn-top">
                            <span class="exec-bn-label">
                                <span class="exec-bn-icon">${bnIcons[b.key] || ''}</span>
                                <span>${b.label}</span>
                            </span>
                            <span class="exec-bn-count">${b.count}</span>
                        </div>
                        <div class="exec-bn-sub">${b.sub}</div>
                    </button>
                `;
            }).join('');
            this._$find('#exec-bottlenecks-strip').html(bHtml);
        }

        // 1b. Render Live Modality Split Bars
        if (d.modality_split) {
            const ms = d.modality_split;
            const modItems = [
                { key: 'sea', icon: 'fa-ship text-cyan', label: 'Đường biển (FCL/LCL)', bar: 'bg-cyan' },
                { key: 'air', icon: 'fa-plane text-blue', label: 'Hàng không (Air Cargo)', bar: 'bg-blue' },
                { key: 'road', icon: 'fa-truck text-emerald', label: 'Vận tải bộ (Trucking)', bar: 'bg-emerald' }
            ];
            const modRowsHtml = modItems.map(mi => {
                const entry = ms[mi.key] || { pct: 0, count: 0 };
                return `
                    <div class="modality-row">
                        <span class="modality-title"><i class="fa ${mi.icon}"></i> ${mi.label}</span>
                        <div class="modality-bar-wrap">
                            <div class="modality-bar ${mi.bar}" style="width: ${Number(entry.pct || 0)}%;"></div>
                        </div>
                        <span class="modality-pct">${Number(entry.pct || 0)}% (${Number(entry.count || 0)} lô)</span>
                    </div>
                `;
            }).join('');
            const $modBlock = this._$find('#tab-pane-executive .exec-modality-block');
            if ($modBlock.length) {
                $modBlock.html('<span class="exec-subhead">Tỷ Trọng Phương Thức Vận Chuyển:</span>' + modRowsHtml);
            }
        }

        // 2. Render Pipeline Funnel
        if (d.pipeline && d.pipeline.length > 0) {
            const html = d.pipeline.map(p => {
                const isWarn = p.status === 'warning' ? 'step-warning' : '';
                return `
                    <div class="pipeline-step ${isWarn}" data-step="${p.key}" style="cursor: pointer;" title="Bấm để xem các hồ sơ ở chặng này">
                        <div class="pipeline-step-header">
                            <span class="pipeline-step-num">${p.step_no}</span>
                            <span class="pipeline-step-count">${p.count} đơn</span>
                        </div>
                        <div class="pipeline-step-name">${p.label}</div>
                        <span class="pipeline-step-sub">${p.sub_label}</span>
                        <div class="pipeline-step-bar">
                            <div class="pipeline-step-fill ${p.status === 'warning' ? 'bg-amber' : 'bg-blue'}" style="width: ${p.pct}%;"></div>
                        </div>
                    </div>
                `;
            }).join('');
            this._$find('#exec-pipeline-container').html(html);
        }

        // 3. Render Health Donut SVG
        if (d.health_donut) {
            const hd = d.health_donut;
            this._$find('#exec-health-score').text(hd.score_pct + '%');
            const segs = hd.segments || [];
            let offset = 0;
            segs.forEach(s => {
                if (s.key === 'on_time') {
                    this._$find('#donut-segment-ontime').attr('stroke-dasharray', `${s.pct}, 100`).attr('stroke-dashoffset', offset);
                    this._$find('#legend-ontime-val').text(`${s.count} đơn (${s.pct}%)`);
                } else if (s.key === 'at_risk') {
                    this._$find('#donut-segment-atrisk').attr('stroke-dasharray', `${s.pct}, 100`).attr('stroke-dashoffset', -offset);
                    this._$find('#legend-atrisk-val').text(`${s.count} đơn (${s.pct}%)`);
                } else if (s.key === 'critical') {
                    this._$find('#donut-segment-critical').attr('stroke-dasharray', `${s.pct}, 100`).attr('stroke-dashoffset', -offset);
                    this._$find('#legend-critical-val').text(`${s.count} đơn (${s.pct}%)`);
                }
                offset += s.pct;
            });
        }

        // 4. Render Cost Breakdown Bars & Header Variance Badge
        if (d.cost_breakdown) {
            const cb = d.cost_breakdown;
            const $cbBadge = this._$find('#exec-cost-breakdown-list').closest('.exec-card').find('.exec-card-header .exec-badge');
            if ($cbBadge.length) {
                const savAmt = Number(cb.savings_amount ?? ((cb.total_estimated || 0) - (cb.total_actual || 0)));
                const isOver = savAmt < 0;
                $cbBadge
                    .attr('class', 'exec-badge ' + (isOver ? 'exec-badge-amber' : 'exec-badge-success'))
                    .text(isOver ? `Vượt +$${Math.abs(savAmt).toLocaleString('en-US')}` : `Tiết kiệm +$${savAmt.toLocaleString('en-US')}`);
            }
        }
        if (d.cost_breakdown && d.cost_breakdown.categories) {
            const html = d.cost_breakdown.categories.map(c => {
                const varSign = c.variance_pct > 0 ? '+' : '';
                const barBg = c.variance_pct <= 0 ? 'bg-emerald' : 'bg-amber';
                return `
                    <div class="cost-bar-item">
                        <div class="cost-bar-header">
                            <span class="cost-bar-name">${c.name}</span>
                            <div class="cost-bar-figures">
                                <span class="cost-bar-amount">$${Number(c.amount).toLocaleString()}</span>
                                <span class="exec-badge ${c.variance_pct <= 0 ? 'exec-badge-success' : 'exec-badge-amber'}">${varSign}${c.variance_pct}%</span>
                            </div>
                        </div>
                        <div class="cost-bar-progress">
                            <div class="cost-bar-fill ${barBg}" style="width: ${c.pct_of_total}%;"></div>
                        </div>
                    </div>
                `;
            }).join('');
            this._$find('#exec-cost-breakdown-list').html(html);
        }

        // 5. Render Priority Watchlist (Top Active Cases needing attention)
        const pCases = Array.isArray(d.priority_cases) ? d.priority_cases : [];
        this._$find('#exec-priority-count-badge').text(`${pCases.length} hồ sơ ưu tiên`);
        if (pCases.length > 0) {
            const esc = v => frappe.utils.escape_html(String(v == null ? '' : v));
            const pHtml = pCases.map(pc => {
                const h = String(pc.overall_health || 'Healthy');
                const hCls = h === 'Critical' ? 'exec-badge-danger' : (h === 'Attention' ? 'exec-badge-amber' : 'exec-badge-success');
                const excCnt = Number(pc.open_exceptions_count || 0);
                const docPct = Number(pc.document_readiness_pct || 0);
                return `
                    <tr>
                        <td>
                            <strong style="color:#0284c7;">${esc(pc.case_id)}</strong>
                            <div class="text-muted" style="font-size:11px;">${esc(pc.case_owner || '')}</div>
                        </td>
                        <td>
                            <span class="exec-badge ${pc.trade_type === 'Export' ? 'exec-badge-info' : 'exec-badge-success'}" style="margin-right:4px;">${pc.trade_type === 'Export' ? 'Xuất khẩu' : 'Nhập khẩu'}</span>
                            <span style="font-weight:500;">${esc(pc.party)}</span>
                        </td>
                        <td><span class="tc-badge-soft">${esc(pc.current_stage)}</span></td>
                        <td><span class="exec-badge ${hCls}">${esc(h)}</span></td>
                        <td><strong class="${excCnt > 0 ? 'text-danger' : 'text-muted'}">${excCnt} sự cố</strong></td>
                        <td>${docPct}%</td>
                        <td style="text-align:right;white-space:nowrap;">
                            <button type="button" class="btn btn-xs btn-default exec-priority-open-btn" data-case="${esc(pc.case_id)}">Mở Overview &rarr;</button>
                        </td>
                    </tr>
                `;
            }).join('');
            this._$find('#exec-priority-cases-tbody').html(pHtml);
        } else {
            this._$find('#exec-priority-cases-tbody').html('<tr><td colspan="7" class="text-muted text-center" style="padding:14px;">Không có hồ sơ đang chạy trong chu kỳ đã chọn.</td></tr>');
        }

        // 6. Render Corridors
        if (d.corridors && d.corridors.length > 0) {
            const shipSvg = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 21c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1 .6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1"/><path d="M19.38 20A11.6 11.6 0 0 0 21 14l-9-4-9 4c0 2.9.94 5.34 2.81 7.76"/><path d="M19 13V7a2 2 0 0 0-2-2H7a2 2 0 0 0-2 2v6"/><path d="M12 1v4"/></svg>';
            const planeSvg = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/></svg>';
            const html = d.corridors.map(c => {
                const iconSvg = c.mode === 'Air' ? planeSvg : shipSvg;
                const badgeClass = c.health_level === 'danger'
                    ? 'exec-badge-danger'
                    : (c.health_level === 'warning' ? 'exec-badge-amber' : 'exec-badge-success');
                return `
                    <div class="corridor-item">
                        <div class="corridor-main">
                            <div class="corridor-mode-icon">
                                ${iconSvg}
                            </div>
                            <div>
                                <span class="corridor-name">${frappe.utils.escape_html(c.route || '')}</span>
                                <span class="corridor-meta">${Number(c.active_voyages || 0)} lô hàng • Thời gian: ${frappe.utils.escape_html(c.avg_transit || '')}</span>
                            </div>
                        </div>
                        <div class="corridor-status">
                            <span class="exec-badge ${badgeClass}">${frappe.utils.escape_html(c.status || '')}</span>
                        </div>
                    </div>
                `;
            }).join('');
            this._$find('#exec-corridors-container').html(html);
        } else {
            this._$find('#exec-corridors-container').html('<div class="text-muted" style="padding: 12px 0;">Chưa có tuyến vận tải trong chu kỳ đã chọn.</div>');
        }

        // 7. Render Actionable Alerts
        const alertsList = Array.isArray(d.action_alerts) ? d.action_alerts : [];
        const totalOpenCount = Number((d.metrics && d.metrics.active_exceptions) ?? alertsList.length);
        this._$find('#tab-pane-executive .exec-subhead-badge').text(totalOpenCount > alertsList.length ? `Top ${alertsList.length} / ${totalOpenCount} Vấn đề` : `${alertsList.length} Vấn đề`);
        if (alertsList.length > 0) {
            const html = alertsList.map(a => {
                const isCrit = a.severity === 'critical';
                const cardClass = isCrit ? 'alert-critical' : 'alert-warning';
                const iconColor = isCrit ? 'text-coral' : 'text-amber';
                const iconName = isCrit ? 'fa-exclamation-circle' : 'fa-exclamation-triangle';
                const btnClass = isCrit ? 'btn-primary' : 'btn-default';
                const shpTag = a.shipment_id ? ` (${frappe.utils.escape_html(a.shipment_id)})` : '';
                const titleStr = (a.title || '').trim();
                const descStr = (a.description || '').trim();
                const descHtml = (descStr && !titleStr.includes(descStr))
                    ? `<p class="exec-alert-desc">${frappe.utils.escape_html(descStr)}</p>`
                    : '';
                const routeJson = frappe.utils.escape_html(JSON.stringify(Array.isArray(a.target_route) ? a.target_route : []));
                const optsJson = frappe.utils.escape_html(JSON.stringify(a.target_options || {}));
                const resolveBtnHtml = (a.id && a.target_tab !== 'exception')
                    ? `<button class="btn btn-xs btn-default exec-resolve-btn" data-exception="${frappe.utils.escape_html(a.id)}" title="Mở phiếu sự cố để phân công / đóng">Xử Lý Sự Cố</button>`
                    : '';
                return `
                    <div class="exec-alert-card ${cardClass}">
                        <div class="exec-alert-top">
                            <span class="exec-alert-title">
                                <i class="fa ${iconName} ${iconColor}"></i>
                                ${frappe.utils.escape_html(titleStr)}
                            </span>
                            <span class="exec-badge ${isCrit ? 'exec-badge-danger' : 'exec-badge-amber'}">${frappe.utils.escape_html(a.badge_label || '')}</span>
                        </div>
                        ${descHtml}
                        <div class="exec-alert-footer">
                            <span class="exec-alert-tags">Hồ sơ: <strong>${frappe.utils.escape_html(a.case_id || '')}</strong>${shpTag}</span>
                            <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;">
                                ${resolveBtnHtml}
                                <button class="btn btn-xs ${btnClass} exec-action-btn" data-case="${frappe.utils.escape_html(a.case_id || '')}" data-route="${routeJson}" data-route-options="${optsJson}">
                                    ${frappe.utils.escape_html(a.action_text || 'Xử Lý Sự Cố')} &rarr;
                                </button>
                            </div>
                        </div>
                    </div>
                `;
            }).join('');
            this._$find('#exec-alerts-container').html(html);
        } else {
            this._$find('#exec-alerts-container').html('<div class="text-muted" style="padding: 12px 0;">Không có sự cố nào cần can thiệp ngay.</div>');
        }
    }
}

function setup_logistics_hub_tabs(wrapper) {
    const $page = (wrapper && wrapper.shipment_tracking_hub && wrapper.shipment_tracking_hub.page)
        ? $(wrapper.shipment_tracking_hub.page.body)
        : $(document);

    $page.off('click', '.logistics-nav-tab').on('click', '.logistics-nav-tab', function (e) {
        e.preventDefault();
        const tab = $(this).data('tab');
        const route = $(this).attr('data-route') || $(this).data('route');
        const hub = wrapper ? wrapper.unifiedHub : null;
        const activeCase = (hub && hub.overviewController && hub.overviewController.currentCaseId)
            || (hub && hub.tradeCostDashboard && hub.tradeCostDashboard.currentCaseId)
            || (hub && hub.currentCaseId)
            || '';
        const activeShipment = (hub && hub.trackingHub && hub.trackingHub.selectedShipment && hub.trackingHub.selectedShipment.name) || '';

        if (route) {
            const currentRoute = (typeof frappe !== 'undefined' && frappe.get_route_str) ? frappe.get_route_str() : '';
            if (currentRoute !== route && currentRoute !== ('logistics-wizard/' + route)) {
                const nextOpts = { tab: tab || 'overview' };
                if ((tab === 'overview' || tab === 'cost') && activeCase) {
                    nextOpts.case_id = activeCase;
                }
                if (tab === 'tracking' && activeShipment) {
                    nextOpts.shipment = activeShipment;
                }
                frappe.route_options = nextOpts;
                frappe.set_route(route);
                return;
            }
        }
        if (tab === 'rag-admin' || tab === 'rag-admin-center') {
            if (typeof frappe !== 'undefined' && frappe.set_route) {
                frappe.set_route('rag-admin-center');
            } else {
                window.location.href = '/app/rag-admin-center';
            }
            return;
        }
        if (tab && wrapper.unifiedHub) {
            wrapper.unifiedHub.switch_tab(tab, { case_id: activeCase, shipment_id: activeShipment });
        }
    });

    $page.off('click', '.lw-quick-doctype-link').on('click', '.lw-quick-doctype-link', function (e) {
        e.preventDefault();
        const dt = $(this).attr('data-doctype');
        if (dt && typeof frappe !== 'undefined' && frappe.set_route) {
            if (dt === 'Shipment Exception') {
                frappe.set_route('List', dt, { status: ['in', ['Open', 'Investigating', 'Acknowledged', 'Pending Vendor', 'Escalated']] });
            } else {
                frappe.set_route('List', dt);
            }
        }
    });
}


class TradeCaseOverviewController {
    constructor(wrapper, trackingHub) {
        this.wrapper = wrapper;
        this.trackingHub = trackingHub;
        this.currentCaseId = '';
        this.availableCases = [];
        
        this.currentData = null;
        this.bind_events();
    }

    init(preferredCaseId = null) {
        const self = this;
        this._initialized = true;
        if (preferredCaseId) {
            this.currentCaseId = preferredCaseId;
        }
        this.set_loading_state(this.currentCaseId);
        frappe.call({
            method: "logistics_wizard.api.get_trade_case_list",
            callback: function (r) {
                if (r && r.message && r.message.length > 0) {
                    self.availableCases = r.message;
                    let opts = r.message.map(c => 
                        `<option value="${c.case_id}">${c.label || (c.case_id + " - " + c.party)}</option>`
                    ).join("");
                    self.$el("#tc-case-selector").html(opts);
                    let savedId = null;
                    if (typeof window !== 'undefined' && window.sessionStorage) {
                        try { savedId = window.sessionStorage.getItem('lw_active_case_id'); } catch (_) {}
                    }
                    if (!self.currentCaseId && savedId && r.message.some(c => c.case_id === savedId)) {
                        self.currentCaseId = savedId;
                    }
                    const hasCurrent = self.currentCaseId && r.message.some(c => c.case_id === self.currentCaseId);
                    if (!hasCurrent) {
                        self.currentCaseId = r.message[0].case_id;
                    }
                    self.$el("#tc-case-selector").val(self.currentCaseId);
                    if (!self._loadSeq) {
                        self.load_case(self.currentCaseId);
                    }
                } else {
                    self.load_case(self.currentCaseId || "");
                }
            }
        });
    }

    $root() {
        return this.wrapper ? $(this.wrapper) : $(document);
    }

    $el(selector) {
        return this.wrapper ? $(this.wrapper).find(selector) : $(selector);
    }

    bind_events() {
        const self = this;
        const $root = this.$root();
        const ns = '.lwOverview';
        // Case Selector inside Tab
        $root.off('change' + ns, '#tc-case-selector').on('change' + ns, '#tc-case-selector', function () {
            let selectedId = $(this).val();
            if (selectedId) {
                self.load_case(selectedId);
            }
        });

        // Refresh Case button inside Tab
        $root.off('click' + ns, '#tc-btn-refresh-case').on('click' + ns, '#tc-btn-refresh-case', function () {
            const $btn = $(this);
            $btn.find('i').addClass('fa-spin');
            self.load_case(self.currentCaseId);
            setTimeout(() => {
                $btn.find('i').removeClass('fa-spin');
            }, 600);
        });


        // Refresh overview
        $root.off('click' + ns, '#tc-btn-refresh').on('click' + ns, '#tc-btn-refresh', function () {
            const $btn = $(this);
            $btn.find('i').addClass('fa-spin');
            self.load_case(self.currentCaseId);
            setTimeout(() => {
                $btn.find('i').removeClass('fa-spin');
            }, 600);
        });

        // Edit Case form
        $root.off('click' + ns, '#tc-btn-edit-case').on('click' + ns, '#tc-btn-edit-case', function () {
            if (self.currentData && self.currentData.case_id) {
                frappe.set_route('Form', 'Trade Case', self.currentData.case_id);
            }
        });

        // Drilldown to shipment tracking
        $root.off('click' + ns, '#tc-btn-goto-shipment, #tc-drill-down-shipment').on('click' + ns, '#tc-btn-goto-shipment, #tc-drill-down-shipment', function () {
            let shpId = null;
            if (self.currentData && self.currentData.shipment_summary) {
                shpId = self.currentData.shipment_summary.shipment_id;
            }
            if (typeof frappe !== 'undefined' && frappe.set_route) {
                frappe.route_options = { shipment: shpId, tab: 'tracking' };
                frappe.set_route('shipment-tracking-hub');
            } else if (self.unifiedHub) {
                self.unifiedHub.switch_tab('tracking', { shipment_id: shpId });
            } else if (self.wrapper && self.wrapper.switch_to_tab) {
                self.wrapper.switch_to_tab('shipment-tracking-hub', shpId);
            }
        });

        // Quick action: Close Case with Stage-Gate validation
        $root.off('click' + ns, '#tc-btn-close-case').on('click' + ns, '#tc-btn-close-case', function () {
            self.attempt_close_case();
        });

        $root.off('click' + ns, '#tc-btn-view-docs').on('click' + ns, '#tc-btn-view-docs', function () {
            const caseId = self.$el("#tc-case-selector").val() || (self.currentData && self.currentData.case_id) || self.currentCaseId;
            if (caseId) {
                frappe.route_options = { trade_case: caseId };
            }
            frappe.set_route('List', 'Trade Document');
        });

        $root.off('click' + ns, '#tc-btn-ai-doc-checklist').on('click' + ns, '#tc-btn-ai-doc-checklist', function () {
            const caseId = (self.currentData && self.currentData.case_id) || self.currentCaseId;
            if (caseId) {
                self.open_ai_document_checklist_dialog(caseId, $(this));
            }
        });

        $root.off('click' + ns, '#tc-btn-ai-customs-draft').on('click' + ns, '#tc-btn-ai-customs-draft', function () {
            const caseId = (self.currentData && self.currentData.case_id) || self.currentCaseId;
            if (caseId) {
                self.open_ai_customs_draft_dialog(caseId, $(this));
            }
        });

        // Quick actions: Wired to real Phase 2-5 Backend APIs
        $root.off('click' + ns, '#btn-upload-doc').on('click' + ns, '#btn-upload-doc', function () {
            const caseId = (self.currentData && self.currentData.case_id) || self.currentCaseId;
            frappe.prompt([
                {
                    fieldname: 'document_code',
                    fieldtype: 'Select',
                    label: 'Loại chứng từ (Document Code)',
                    options: 'DOC-CI\nDOC-PL\nDOC-BL\nDOC-AWB\nDOC-CO\nDOC-INS\nDOC-DO\nDOC-CUS-IMP\nDOC-CUS-EXP\nDOC-LIC',
                    default: 'DOC-CO',
                    reqd: 1
                },
                { fieldname: 'file_url', fieldtype: 'Attach', label: 'Tệp đính kèm (File)', reqd: 1 },
                { fieldname: 'document_number', fieldtype: 'Data', label: 'Số chứng từ' },
                { fieldname: 'expiry_date', fieldtype: 'Date', label: 'Ngày hết hạn (nếu có)' },
                { fieldname: 'change_notes', fieldtype: 'Data', label: 'Ghi chú phiên bản', default: 'Uploaded from Trade Case Overview' }
            ], function (vals) {
                frappe.call({
                    method: 'logistics_wizard.document_engine.api.upload_trade_document_version',
                    args: {
                        case_id: caseId,
                        document_code: vals.document_code,
                        file_url: vals.file_url,
                        document_number: vals.document_number,
                        expiry_date: vals.expiry_date,
                        change_notes: vals.change_notes
                    },
                    callback: function (r) {
                        const res = r.message || {};
                        if (res.success) {
                            frappe.show_alert({
                                message: __(`Đã tải lên ${res.document_code} (v${res.current_version}) — Trạng thái: ${res.status}`),
                                indicator: 'green'
                            });
                            self.load_case(caseId);
                        } else {
                            frappe.msgprint({ title: __('Lỗi tải chứng từ'), message: res.error || 'Không thể lưu chứng từ.', indicator: 'red' });
                        }
                    }
                });
            }, __('Tải lên Chứng từ Xuất Nhập Khẩu'), __('Lưu chứng từ'));
        });

        $root.off('click' + ns, '#btn-update-customs').on('click' + ns, '#btn-update-customs', function () {
            const caseId = (self.currentData && self.currentData.case_id) || self.currentCaseId;
            const declName = (self.currentData && self.currentData.customs_readiness && self.currentData.customs_readiness.declaration_name) || '';
            if (!declName) {
                frappe.prompt([
                    { fieldname: 'customs_office_code', fieldtype: 'Data', label: 'Mã Chi cục Hải quan (VD: 02CI, 03CC)', default: '02CI' },
                    { fieldname: 'co_form', fieldtype: 'Select', label: 'Mẫu C/O ưu đãi', options: 'None\nForm E (ACFTA)\nForm D (ATIGA)\nEUR.1 (EVFTA)\nCPTPP\nForm B (Non-Preferential)', default: 'None' },
                    { fieldname: 'item_name', fieldtype: 'Data', label: 'Tên mặt hàng chính', reqd: 1 },
                    { fieldname: 'qty', fieldtype: 'Float', label: 'Số lượng', default: 1, reqd: 1 },
                    { fieldname: 'unit_price', fieldtype: 'Currency', label: 'Đơn giá khai báo', default: 100, reqd: 1 },
                    { fieldname: 'suggested_hs_code', fieldtype: 'Data', label: 'Mã HS đề xuất (8 chữ số)' }
                ], function (vals) {
                    frappe.call({
                        method: 'logistics_wizard.customs_engine.api.create_customs_declaration',
                        args: {
                            case_id: caseId,
                            customs_office_code: vals.customs_office_code,
                            co_form: vals.co_form,
                            items: JSON.stringify([{
                                item_name: vals.item_name,
                                qty: vals.qty,
                                unit_price: vals.unit_price,
                                suggested_hs_code: vals.suggested_hs_code || '',
                                hs_approval_status: vals.suggested_hs_code ? 'Proposed' : 'Pending',
                                vat_rate: 10
                            }])
                        },
                        callback: function (r) {
                            const res = r.message || {};
                            if (res.success) {
                                frappe.show_alert({ message: __(`Đã lập tờ khai Hải quan ${res.name}`), indicator: 'green' });
                                self.load_case(caseId);
                            } else {
                                frappe.msgprint({ title: __('Lỗi lập tờ khai'), message: res.error || 'Không thể tạo tờ khai.', indicator: 'red' });
                            }
                        }
                    });
                }, __('Khởi tạo Tờ khai Hải quan'), __('Tạo tờ khai'));
                return;
            }

            frappe.prompt([
                {
                    fieldname: 'action_mode',
                    fieldtype: 'Select',
                    label: 'Nghiệp vụ Hải quan cần thực hiện',
                    options: 'Cập nhật trạng thái tờ khai\nGợi ý mã HS bằng AI/RAG\nPhê duyệt / Từ chối HS (Chuyên viên)',
                    default: 'Cập nhật trạng thái tờ khai',
                    reqd: 1
                },
                { fieldname: 'target_status', fieldtype: 'Select', label: 'Chuyển trạng thái quy trình', options: 'Ready\nDeclared\nProcessing\nCleared\nRejected\nPreparing', default: 'Ready', depends_on: 'eval:doc.action_mode=="Cập nhật trạng thái tờ khai"' },
                { fieldname: 'declaration_no', fieldtype: 'Data', label: 'Số tờ khai VNACCS/VCIS', default: (self.currentData.customs_readiness && self.currentData.customs_readiness.declaration_no) || '', depends_on: 'eval:doc.action_mode=="Cập nhật trạng thái tờ khai"' },
                { fieldname: 'customs_lane', fieldtype: 'Select', label: 'Phân luồng Hải quan', options: 'Not Declared\nGreen\nYellow\nRed', default: (self.currentData.customs_readiness && self.currentData.customs_readiness.channel) || 'Green', depends_on: 'eval:doc.action_mode=="Cập nhật trạng thái tờ khai"' },
                { fieldname: 'rejection_reason', fieldtype: 'Small Text', label: 'Lý do từ chối / Ghi chú (nếu Rejected)', depends_on: 'eval:doc.action_mode=="Cập nhật trạng thái tờ khai"' },
                { fieldname: 'item_idx', fieldtype: 'Int', label: 'Số thứ tự dòng hàng (1-based)', default: 1, depends_on: 'eval:doc.action_mode!="Cập nhật trạng thái tờ khai"' },
                { fieldname: 'item_description', fieldtype: 'Small Text', label: 'Mô tả kỹ thuật hàng hóa (AI/RAG)', depends_on: 'eval:doc.action_mode=="Gợi ý mã HS bằng AI/RAG"' },
                { fieldname: 'use_llm', fieldtype: 'Check', label: 'Kết hợp LLM giải trình GIR', default: 0, depends_on: 'eval:doc.action_mode=="Gợi ý mã HS bằng AI/RAG"' },
                { fieldname: 'approval_action', fieldtype: 'Select', label: 'Quyết định Chuyên viên', options: 'approve\nreject', default: 'approve', depends_on: 'eval:doc.action_mode=="Phê duyệt / Từ chối HS (Chuyên viên)"' },
                { fieldname: 'approved_hs_code', fieldtype: 'Data', label: 'Mã HS phê duyệt (để trống = xác nhận mã đề xuất)', depends_on: 'eval:doc.action_mode=="Phê duyệt / Từ chối HS (Chuyên viên)"' },
                { fieldname: 'approval_notes', fieldtype: 'Small Text', label: 'Ghi chú thẩm định chuyên viên', default: 'Đã đối chiếu biểu thuế TT31/2022/TT-BTC.', depends_on: 'eval:doc.action_mode=="Phê duyệt / Từ chối HS (Chuyên viên)"' }
            ], function (vals) {
                if (vals.action_mode === 'Gợi ý mã HS bằng AI/RAG') {
                    frappe.call({
                        method: 'logistics_wizard.customs_engine.api.suggest_hs_code_with_rag',
                        args: {
                            declaration_name: declName,
                            item_idx: vals.item_idx || 1,
                            item_description: vals.item_description || undefined,
                            auto_propose: 1,
                            use_llm: vals.use_llm ? 1 : 0
                        },
                        freeze: true,
                        freeze_message: __('Đang tra cứu AI/RAG & biểu thuế HS...'),
                        callback: function (r) {
                            const res = r.message || {};
                            if (res.success && res.primary_recommendation) {
                                const top = res.primary_recommendation;
                                frappe.msgprint({
                                    title: __(`AI/RAG Đề xuất HS: ${top.hs_code} (${top.confidence_score}%)`),
                                    indicator: 'blue',
                                    message: `<p><b>Mô tả:</b> ${frappe.utils.escape_html(top.description || '')}</p>` +
                                        `<p><b>Căn cứ pháp lý:</b> ${frappe.utils.escape_html(top.legal_basis || '')}</p>` +
                                        `<p style="color:#b45309;"><b>Lưu ý kiểm soát:</b> Trạng thái đã lưu là <b>Proposed</b>. Chuyên viên Hải quan cần bấm <b>Phê duyệt HS</b> trước khi truyền tờ khai.</p>`
                                });
                                self.load_case(caseId);
                            } else {
                                frappe.msgprint({ title: __('Kết quả AI/RAG'), message: res.error || res.message || 'Không tìm thấy mã HS phù hợp.', indicator: 'orange' });
                            }
                        }
                    });
                    return;
                }

                if (vals.action_mode === 'Phê duyệt / Từ chối HS (Chuyên viên)') {
                    frappe.call({
                        method: 'logistics_wizard.customs_engine.api.approve_hs_code',
                        args: {
                            declaration_name: declName,
                            item_idx: vals.item_idx || 1,
                            action: vals.approval_action || 'approve',
                            approved_hs_code: vals.approved_hs_code || undefined,
                            notes: vals.approval_notes || undefined
                        },
                        callback: function (r) {
                            const res = r.message || {};
                            if (res.success) {
                                frappe.show_alert({ message: __(`Đã cập nhật thẩm định HS dòng #${res.item_idx}: ${res.hs_approval_status} (${res.approved_hs_code || 'N/A'})`), indicator: 'green' });
                                self.load_case(caseId);
                            } else {
                                frappe.msgprint({ title: __('Lỗi phê duyệt HS'), message: res.error || 'Không thể phê duyệt HS.', indicator: 'red' });
                            }
                        }
                    });
                    return;
                }

                frappe.call({
                    method: 'logistics_wizard.customs_engine.api.advance_customs_workflow',
                    args: {
                        declaration_name: declName,
                        target_status: vals.target_status,
                        declaration_no: vals.declaration_no || undefined,
                        customs_lane: vals.customs_lane,
                        rejection_reason: vals.rejection_reason || undefined
                    },
                    callback: function (r) {
                        const res = r.message || {};
                        if (res.success) {
                            frappe.show_alert({ message: __(`Đã cập nhật ${declName} → ${res.workflow_status} (${res.customs_lane})`), indicator: 'green' });
                            self.load_case(caseId);
                        } else {
                            frappe.msgprint({ title: __('Chặn cập nhật Hải quan'), message: res.error || 'Không thể chuyển trạng thái tờ khai.', indicator: 'red' });
                        }
                    }
                });
            }, __(`Thao tác Hải quan & AI/RAG — ${declName}`), __('Thực hiện'));
        });

        $root.off('click' + ns, '#btn-add-cost').on('click' + ns, '#btn-add-cost', function () {
            const caseId = (self.currentData && self.currentData.case_id) || self.currentCaseId;
            frappe.prompt([
                {
                    fieldname: 'cost_type',
                    fieldtype: 'Select',
                    label: 'Loại chi phí (Cost Type)',
                    options: 'Freight\nInsurance\nDuty\nTax\nPort\nHandling\nStorage\nDemurrage/Detention\nTrucking\nBroker Fee\nOther',
                    default: 'Freight',
                    reqd: 1
                },
                { fieldname: 'cost_description', fieldtype: 'Data', label: 'Diễn giải chi phí', reqd: 1 },
                { fieldname: 'invoice_number', fieldtype: 'Data', label: 'Số hóa đơn' },
                { fieldname: 'estimated_cost', fieldtype: 'Currency', label: 'Chi phí dự toán', default: 0 },
                { fieldname: 'actual_cost', fieldtype: 'Currency', label: 'Chi phí thực tế', default: 0, reqd: 1 },
                { fieldname: 'currency', fieldtype: 'Link', options: 'Currency', label: 'Tiền tệ chi phí (để trống theo Cost Sheet)' },
                { fieldname: 'exchange_rate', fieldtype: 'Float', label: 'Tỷ giá quy đổi sang tiền công ty (nhập nếu khác tiền tệ)' },
                { fieldname: 'status', fieldtype: 'Select', label: 'Trạng thái đối soát', options: [{ label: 'Bản nháp', value: 'Draft' }, { label: 'Đã xác minh', value: 'Verified' }], default: 'Verified' }
            ], function (vals) {
                frappe.call({
                    method: 'logistics_wizard.costing_engine.api.add_cost_item_to_case',
                    args: {
                        case_id: caseId,
                        cost_type: vals.cost_type,
                        cost_description: vals.cost_description,
                        invoice_number: vals.invoice_number,
                        estimated_cost: vals.estimated_cost,
                        actual_cost: vals.actual_cost,
                        currency: vals.currency || undefined,
                        exchange_rate: vals.exchange_rate || undefined,
                        status: vals.status
                    },
                    callback: function (r) {
                        const res = r.message || {};
                        if (res.success) {
                            frappe.show_alert({ message: __(`Đã ghi nhận chi phí vào ${res.cost_sheet_name}`), indicator: 'green' });
                            self.load_case(caseId);
                        } else {
                            frappe.msgprint({ title: __('Lỗi ghi nhận chi phí'), message: res.error || 'Không thể lưu dòng chi phí.', indicator: 'red' });
                        }
                    }
                });
            }, __('Ghi nhận hóa đơn chi phí'), __('Lưu chi phí'));
        });

        // M6 controls are bound after permission-checked reads for the current case.

    }

    attempt_close_case() {
        const self = this;
        const caseId = self.currentData && self.currentData.case_id;
        if (!caseId) return;
        const escape = value => frappe.utils.escape_html(String(value));
        let qa = (this.currentData && this.currentData.quick_actions) ? this.currentData.quick_actions : {};
        if (!qa.can_close) {
            let reasonsHtml = (qa.close_reasons || []).map(r => `<li style="margin-bottom: 4px; color: #b91c1c;">${escape(r)}</li>`).join('');
            frappe.msgprint({
                title: __('⛔ KHÔNG THỂ ĐÓNG HỒ SƠ'),
                message: `
                    <div style="font-size: 13px;">
                        <p>Hồ sơ <strong>${escape(caseId)}</strong> chưa thỏa mãn các tiêu chí chốt chặn để đóng case:</p>
                        <ul style="padding-left: 18px; margin: 10px 0;">
                            ${reasonsHtml}
                        </ul>
                        <p style="color: #64748b; font-style: italic;">Vui lòng hoàn tất bàn giao hàng, thông quan, chốt chi phí và giải quyết triệt để các sự cố trước khi đóng hồ sơ!</p>
                    </div>
                `,
                indicator: 'red'
            });
        } else {
            frappe.confirm(
                `Bạn có chắc chắn muốn đóng hoàn tất hồ sơ Trade Case <strong>${escape(caseId)}</strong>?`,
                function () {
                    frappe.call({
                        method: 'logistics_wizard.api.close_trade_case',
                        args: { case_id: caseId },
                        type: 'POST',
                        callback: function (r) {
                            if (r && r.message && r.message.success) {
                                frappe.show_alert({ message: r.message.message, indicator: 'green' });
                                self.load_case(caseId);
                            } else {
                                frappe.msgprint(r.message.message || 'Lỗi khi đóng case.');
                            }
                        },
                        error: function (r) {
                            const response = (r && (r.responseJSON || r)) || {};
                            let reason = 'Không thể đóng Case. Làm mới để kiểm tra Stage Gate.';
                            try {
                                const messages = JSON.parse(response._server_messages || '[]');
                                reason = messages.map(m => (typeof m === 'string' ? JSON.parse(m) : m).message).filter(Boolean).join('; ') || reason;
                            } catch (_) { /* Keep a safe fallback for transport errors. */ }
                            frappe.msgprint({title: __('Không thể đóng hồ sơ'), message: escape(reason), indicator: 'red'});
                            if (self.currentCaseId === caseId) self.load_case(caseId);
                        }
                    });
                }
            );
        }
    }

    
    load_case(caseId, includeAiDigest = true) {
        const self = this;
        this._initialized = true;
        this._loadSeq = (this._loadSeq || 0) + 1;
        const reqSeq = this._loadSeq;
        this.currentCaseId = caseId || this.currentCaseId || "";
        if (this.unifiedHub) this.unifiedHub.currentCaseId = this.currentCaseId;
        this.$el("#tc-current-case-badge").text(this.currentCaseId || "--");
        if (this.currentCaseId && this.$el("#tc-case-selector").val() !== this.currentCaseId) {
            this.$el("#tc-case-selector").val(this.currentCaseId);
        }

        this.set_loading_state(this.currentCaseId);

        const fail = () => {
            self.currentData = null; self._m6Ticket = (self._m6Ticket || 0) + 1;
            const select = selector => self.$el ? self.$el(selector) : $(selector);
            select('#tc-header-card').text('Không đủ quyền hoặc không đọc được hồ sơ. Chọn Case được phép và làm mới.');
            select('#tc-stage-gate-body,#tc-exceptions-body,#tc-actions-body').empty();
        };
        return frappe.call({
            silent: true,
            error: fail,
            method: "logistics_wizard.api.get_trade_case_overview_data",
            args: { case_id: this.currentCaseId || undefined, include_ai_digest: includeAiDigest ? 1 : 0 },
            callback: function (r) {
                if (reqSeq !== self._loadSeq) return;
                if (r && r.message) {
                    if (Array.isArray(r.message.available_cases) && r.message.available_cases.length > 0) {
                        self.availableCases = r.message.available_cases;
                        const opts = r.message.available_cases.map(c =>
                            `<option value="${frappe.utils.escape_html(c.case_id)}">${frappe.utils.escape_html(c.label || (c.case_id + " - " + (c.party || "N/A")))}</option>`
                        ).join("");
                        self.$el("#tc-case-selector").html(opts);
                    }
                    const resolvedId = (r.message.header && r.message.header.case_id) || r.message.case_id || self.currentCaseId;
                    if (resolvedId) {
                        self.currentCaseId = resolvedId;
                        if (self.unifiedHub) self.unifiedHub.currentCaseId = resolvedId;
                        try { if (typeof sessionStorage !== 'undefined') sessionStorage.setItem('lw_active_case_id', resolvedId); } catch (_) {}
                        self.$el("#tc-current-case-badge").text(resolvedId);
                        self.$el("#tc-case-selector").val(resolvedId);
                    }
                    self.currentData = r.message;
                    self.render(r.message);
                }
            }
        });
    }

    set_loading_state(caseId) {
        const $s = sel => (this.$el ? this.$el(sel) : $(sel));
        this.currentData = null;
        this._m5WarehouseTicket = (this._m5WarehouseTicket || 0) + 1;
        this._m6Ticket = (this._m6Ticket || 0) + 1;
        $s("#tc-id-text, #tc-header-id").text(caseId || "--");
        $s("#tc-status-badge, #tc-header-status").text("ĐANG TẢI");
        $s("#tc-health-badge, #tc-header-health").attr("class", "tc-badge-health neutral").text("Health: --");
        $s("#tc-priority-badge, #tc-header-priority").text("--");
        $s("#tc-party-text, #tc-meta-party").text("Đang tải hồ sơ…");
        $s("#tc-docref-text, #tc-meta-po, #tc-mode-incoterm, #tc-meta-mode-incoterm, #tc-route-text, #tc-meta-route, #tc-owner-text, #tc-meta-owner, #tc-expected-close, #tc-meta-expected-close").text("--");
        $s("#tc-executive-digest-banner").hide().empty();
        $s("#tc-current-stage-callout, #tc-lifecycle-current-label").html("Giai đoạn hiện tại: <strong>Đang tải…</strong>");
        $s("#tc-lifecycle-stepper, #tc-health-grid").empty();
        $s("#tc-prev-ms-title, #tc-ms-prev-title, #tc-prev-ms-date, #tc-ms-prev-date, #tc-next-ms-title, #tc-ms-next-title, #tc-next-ms-date, #tc-ms-next-date").text("--");
        $s("#tc-doc-readiness-badge, #tc-docs-pct-badge, #tc-customs-badge, #tc-customs-status-badge, #tc-cost-status-badge, #tc-wh-badge, #tc-warehouse-status-badge").text("Đang tải…");
        $s("#tc-exceptions-badge, #tc-open-exceptions-badge").text("--");
        const loadingHtml = '<div class="text-muted" style="padding:8px 0;">Đang tải dữ liệu hồ sơ…</div>';
        $s("#tc-shipment-body").html('<div id="tc-shipment-summary-body">' + loadingHtml + '</div>');
        $s("#tc-docs-body").html('<div id="tc-doc-readiness-body">' + loadingHtml + '</div>');
        $s("#tc-customs-body, #tc-cost-body, #tc-actions-body, #tc-related-erp-body, #tc-responsibility-body, #tc-timeline-body, #tc-stage-gate-body").html(loadingHtml);
        $s("#tc-warehouse-body").html('<div id="tc-wh-body">' + loadingHtml + '</div>');
        $s("#tc-exceptions-body").html('<div id="tc-exceptions-body-inner">' + loadingHtml + '</div>');
    }

    async open_ai_document_checklist_dialog(caseId, triggerEl) {
        const self = this;
        const esc = frappe.utils.escape_html;
        if (!window.LogisticsAIModalManager && typeof frappe !== 'undefined' && frappe.require) {
            await frappe.require('business_ai.bundle.js');
        }
        return window.LogisticsAIModalManager.runOrReopen({
            key: `doc_checklist:${caseId}`,
            title: __('AI Rà soát Chứng từ & Incoterms — {0}', [caseId]),
            shortTitle: `Chứng từ ${caseId}`,
            size: 'large',
            headerBadge: 'Chứng từ & Incoterms',
            subtitle: caseId,
            loadingMessage: __('Đang phân tích bộ chứng từ & điều kiện Incoterms...'),
            triggerEl,
            triggerResolver: () => self.$el('#tc-btn-ai-doc-checklist'),
            primaryActionLabel: __('Đóng'),
            primaryAction() { this.hide(); },
            fetchFn: async () => {
                const r = await frappe.call({
                    method: 'logistics_wizard.document_engine.api.advise_case_document_checklist_ai',
                    args: { case_id: caseId }
                });
                const res = r && r.message;
                if (!res || res.ok === false) {
                    throw new Error((res && res.error) || 'Không thể phân tích bộ chứng từ cho hồ sơ này.');
                }
                return res;
            },
            renderFn: (_dialog, $wrap, res) => {
                const recs = res.missing_or_recommended || [];
                const notes = res.compliance_notes || [];
                const priorityStyle = (p) => {
                    const key = String(p || 'Recommended').toLowerCase();
                    if (key === 'mandatory') return 'color:#991b1b;background:#fef2f2;border:1px solid #fecaca;';
                    if (key === 'conditional') return 'color:#92400e;background:#fffbeb;border:1px solid #fde68a;';
                    return 'color:#0f766e;background:#f0fdfa;border:1px solid #99f6e4;';
                };
                const recRows = recs.length
                    ? `<table class="table table-bordered table-sm" style="margin-top:10px;font-size:12.5px;">
                        <thead><tr><th style="width:36px;text-align:center;"><input type="checkbox" class="tc-doc-check-all" title="Chọn tất cả"/></th><th style="width:105px;">Mức độ</th><th style="width:120px;">Mã</th><th>Tên chứng từ</th><th>Lý do theo Incoterms / Tuyến</th></tr></thead>
                        <tbody>${recs.map((item, idx) => {
                            const isMandatory = String(item.priority || '').toLowerCase() === 'mandatory';
                            return `
                            <tr>
                                <td style="text-align:center;"><input type="checkbox" class="tc-doc-add-chk" data-idx="${idx}" ${isMandatory ? 'checked' : ''}/></td>
                                <td><span style="display:inline-block;padding:2px 8px;border-radius:10px;font-size:11px;font-weight:600;${priorityStyle(item.priority)}">${esc(item.priority || 'Recommended')}</span></td>
                                <td><code>${esc(item.document_code || '—')}</code></td>
                                <td><strong>${esc(item.document_name || '')}</strong></td>
                                <td>${esc(item.reason || '')}</td>
                            </tr>`;
                        }).join('')}
                        </tbody></table>`
                    : `<div class="alert alert-success" style="font-size:12.5px;margin-top:8px;">Không phát hiện chứng từ bắt buộc nào còn thiếu theo thông tin hiện có.</div>`;
                const notesHtml = notes.length
                    ? `<div style="margin-top:10px;padding:10px 12px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:6px;">
                        <strong style="color:#0f172a;font-size:12.5px;">Lưu ý tuân thủ Incoterms &amp; Hải quan:</strong>
                        <ul style="margin:6px 0 0 18px;padding:0;font-size:12.5px;color:#334155;">${notes.map(n => `<li>${esc(n)}</li>`).join('')}</ul>
                       </div>`
                    : '';
                const actionBar = recs.length
                    ? `<div style="margin-top:10px;display:flex;justify-content:flex-end;gap:8px;flex-wrap:wrap;">
                        <button type="button" class="btn btn-xs btn-default tc-btn-doc-request-ncc"><i class="fa fa-plus-square-o"></i> Soạn việc yêu cầu NCC bổ sung</button>
                        <button type="button" class="btn btn-xs btn-primary tc-btn-doc-add-checklist"><i class="fa fa-check-circle-o"></i> Thêm chứng từ đã chọn vào Checklist</button>
                       </div><div class="tc-doc-apply-feedback" style="margin-top:8px;"></div>`
                    : '';
                $wrap.html(`
                    <div class="m46-ai-modal-head">
                        <div><span class="m46-ai-badge">Chứng từ &amp; Incoterms</span> <strong style="margin-left:6px;">${esc(caseId)}</strong></div>
                        <span class="tc-badge-soft">AI Advisor</span>
                    </div>
                    <div style="font-size:13px;line-height:1.55;color:#1e293b;">
                        <div style="padding:10px 12px;border-radius:6px;background:#f0fdfa;border:1px solid #99f6e4;color:#0f766e;margin-bottom:10px;">
                            <strong>Actionable Checklist (Human-in-the-Loop):</strong> Tick các chứng từ còn thiếu để khởi tạo dòng <code>Required</code> vào <b>${esc(caseId)}</b> hoặc tạo đầu việc yêu cầu NCC.
                        </div>
                        ${res.summary_html || ''}
                        ${recRows}
                        ${notesHtml}
                        ${actionBar}
                    </div>
                `);
                $wrap.find('.tc-doc-check-all').off('change').on('change', function () {
                    $wrap.find('.tc-doc-add-chk').prop('checked', $(this).is(':checked'));
                });
                $wrap.find('.tc-btn-doc-add-checklist').off('click').on('click', function () {
                    const selected = [];
                    $wrap.find('.tc-doc-add-chk:checked').each(function () {
                        const it = recs[Number($(this).attr('data-idx'))];
                        if (it) selected.push(it);
                    });
                    if (!selected.length) {
                        frappe.msgprint(__('Hãy chọn ít nhất 1 chứng từ trong bảng.'));
                        return;
                    }
                    const btnEl = $(this);
                    btnEl.prop('disabled', true);
                    frappe.call({
                        method: 'logistics_wizard.document_engine.api.add_case_documents_from_ai',
                        args: { case_id: caseId, documents: JSON.stringify(selected) },
                        callback: function (ar) {
                            btnEl.prop('disabled', false);
                            const out = ar && ar.message;
                            if (!out || !out.ok) {
                                $wrap.find('.tc-doc-apply-feedback').html(`<div class="alert alert-danger" style="padding:6px 10px;font-size:12px;">${esc((out && out.error) || 'Không thể thêm chứng từ.')}</div>`);
                                return;
                            }
                            const skippedTxt = (out.skipped_codes && out.skipped_codes.length)
                                ? ` (bỏ qua mã đã có: ${esc(out.skipped_codes.join(', '))})`
                                : '';
                            $wrap.find('.tc-doc-apply-feedback').html(`<div class="alert alert-success" style="padding:6px 10px;font-size:12px;">Đã thêm <strong>${esc(out.created_count)}</strong> chứng từ mới vào Checklist${skippedTxt}.</div>`);
                            frappe.show_alert({ message: __('Đã cập nhật checklist chứng từ cho {0}', [caseId]), indicator: 'green' });
                            if (self && self.load_case) self.load_case(caseId, false);
                        },
                        error: function () { btnEl.prop('disabled', false); }
                    });
                });
                $wrap.find('.tc-btn-doc-request-ncc').off('click').on('click', async function () {
                    await frappe.require('exception_operations.bundle.js');
                    const missingNames = recs.map(x => `${x.document_code || ''}: ${x.document_name || ''}`.trim()).join('; ');
                    window.LogisticsExceptionUI.newAction(caseId, null, {
                        action_title: `Yêu cầu NCC / Đối tác bổ sung chứng từ (${caseId})`.slice(0, 140),
                        department: 'Procurement',
                        priority: recs.some(x => String(x.priority || '').toLowerCase() === 'mandatory') ? 'High' : 'Medium',
                        notes: `Chứng từ cần rà soát: ${missingNames}\nLưu ý: ${(notes || []).slice(0, 3).join(' | ')}`
                    });
                });
            }
        });
    }

    async open_ai_customs_draft_dialog(caseId, triggerEl) {
        const self = this;
        const esc = frappe.utils.escape_html;
        if (!window.LogisticsAIModalManager && typeof frappe !== 'undefined' && frappe.require) {
            await frappe.require('business_ai.bundle.js');
        }
        return window.LogisticsAIModalManager.runOrReopen({
            key: `customs_draft:${caseId}`,
            title: __('AI Chuẩn hóa Mô tả Khai báo VNACCS — {0}', [caseId]),
            shortTitle: `VNACCS ${caseId}`,
            size: 'large',
            headerBadge: 'Hải quan & VNACCS',
            subtitle: caseId,
            loadingMessage: __('Đang chuẩn hóa mô tả khai báo VNACCS...'),
            triggerEl,
            triggerResolver: () => self.$el('#tc-btn-ai-customs-draft'),
            primaryActionLabel: __('Đóng'),
            primaryAction() { this.hide(); },
            fetchFn: async () => {
                const r = await frappe.call({
                    method: 'logistics_wizard.customs_engine.api.draft_customs_item_description_ai',
                    args: { case_id: caseId }
                });
                const res = r && r.message;
                if (!res || res.ok === false) {
                    throw new Error((res && res.error) || 'Chưa có tờ khai hoặc mặt hàng để chuẩn hóa cho hồ sơ này.');
                }
                return res;
            },
            renderFn: (dialog, $wrap, res) => {
                const items = res.items || [];
                const canApply = Boolean(res.can_apply_draft && res.declaration_name);
                const wfStatus = res.workflow_status || '';
                const declLabel = res.declaration_name ? ` (${esc(res.declaration_name)})` : '';
                if (typeof dialog.set_title === 'function') {
                    dialog.set_title(__('AI Chuẩn hóa Mô tả Khai báo VNACCS — {0}{1}', [caseId, res.declaration_name ? ` (${res.declaration_name})` : '']));
                }
                const allFlags = [];
                const cards = items.length
                    ? items.map((it, idx) => {
                        const vi = String(it.standardized_description_vi || '');
                        const orig = String(it.original_description || '');
                        const en = String(it.standardized_description_en || '');
                        const missing = it.missing_attributes || [];
                        const flags = it.specialized_inspection_flags || [];
                        flags.forEach(f => { if (f && !allFlags.includes(f)) allFlags.push(f); });
                        const charCount = vi.length;
                        const countColor = charCount > 200 ? '#dc2626' : '#0f766e';
                        return `<div style="border:1px solid #cbd5e1;border-radius:8px;padding:12px;margin-bottom:10px;background:#ffffff;">
                            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px;">
                                <label style="margin:0;color:#0f172a;font-weight:700;cursor:pointer;">
                                    ${canApply ? `<input type="checkbox" class="tc-vnaccs-apply-chk" data-idx="${idx}" checked style="margin-right:6px;"/>` : ''}
                                    ${idx + 1}. ${esc(it.commercial_name || it.item_code || 'Mặt hàng')}
                                </label>
                                <div style="display:flex;align-items:center;gap:6px;">
                                    <span style="font-size:11px;font-weight:600;color:${countColor};">${charCount}/200 ký tự</span>
                                    <button type="button" class="btn btn-xs btn-default tc-copy-vnaccs-btn" data-text="${esc(vi)}"><i class="fa fa-copy"></i> Copy VNACCS</button>
                                </div>
                            </div>
                            <div style="display:grid;grid-template-columns:1fr;gap:6px;">
                                <div style="padding:6px 10px;background:#f1f5f9;border-left:3px solid #94a3b8;border-radius:4px;font-size:12px;color:#475569;"><strong>Mô tả hiện tại (Trước):</strong> ${esc(orig || '(Trống)')}</div>
                                <div style="padding:8px 10px;background:#f8fafc;border-left:3px solid #0284c7;border-radius:4px;font-family:monospace;font-size:12.5px;color:#0f172a;"><strong>Mô tả VNACCS (Sau):</strong> ${esc(vi)}</div>
                            </div>
                            ${en ? `<div style="margin-top:6px;font-size:12px;color:#475569;"><strong>EN:</strong> ${esc(en)}</div>` : ''}
                            ${missing.length ? `<div style="margin-top:6px;font-size:12px;color:#92400e;"><strong>Thông số cần bổ sung:</strong> ${esc(missing.join(', '))}</div>` : ''}
                            ${flags.length ? `<div style="margin-top:4px;font-size:12px;color:#991b1b;"><strong>Kiểm tra chuyên ngành / Giấy phép:</strong> ${esc(flags.join('; '))}</div>` : ''}
                        </div>`;
                    }).join('')
                    : `<div class="text-muted">Không có dòng hàng nào được chuẩn hóa.</div>`;
                const statusNotice = canApply
                    ? `<div style="padding:8px 12px;background:#f0fdfa;border:1px solid #99f6e4;border-radius:6px;font-size:12px;color:#0f766e;margin-bottom:10px;"><strong>Tờ khai ${esc(res.declaration_name)} (${esc(wfStatus)}):</strong> Có thể áp dụng mô tả VNACCS trực tiếp vào bản nháp tờ khai.</div>`
                    : `<div style="padding:8px 12px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:6px;font-size:12px;color:#475569;margin-bottom:10px;"><strong>Chế độ tham khảo (${esc(wfStatus || 'Chưa gắn tờ khai nháp')}):</strong> Chỉ cho phép ghi trực tiếp khi tờ khai ở trạng thái <code>Preparing</code> hoặc <code>Ready</code>.</div>`;
                const reminder = res.compliance_reminder
                    ? `<div style="padding:8px 12px;background:#fffbeb;border:1px solid #fde68a;border-radius:6px;font-size:12px;color:#92400e;"><em>${esc(res.compliance_reminder)}</em></div>`
                    : '';
                const actionBar = items.length
                    ? `<div style="margin-top:10px;display:flex;justify-content:flex-end;gap:8px;flex-wrap:wrap;">
                        ${allFlags.length ? '<button type="button" class="btn btn-xs btn-default tc-btn-customs-insp-action"><i class="fa fa-plus-square-o"></i> Soạn việc kiểm tra chuyên ngành</button>' : ''}
                        ${canApply ? '<button type="button" class="btn btn-xs btn-primary tc-btn-customs-apply-draft"><i class="fa fa-check-circle-o"></i> Áp dụng mô tả đã chọn vào Tờ khai nháp</button>' : ''}
                       </div><div class="tc-customs-apply-feedback" style="margin-top:8px;"></div>`
                    : '';
                $wrap.html(`
                    <div class="m46-ai-modal-head">
                        <div><span class="m46-ai-badge">Hải quan &amp; VNACCS</span> <strong style="margin-left:6px;">${esc(caseId)}${declLabel}</strong></div>
                        <span class="tc-badge-soft">VNACCS AI</span>
                    </div>
                    <div>${statusNotice}${cards}${reminder}${actionBar}</div>
                `);
                $wrap.find('.tc-copy-vnaccs-btn').off('click').on('click', function () {
                    const txt = $(this).attr('data-text') || '';
                    if (frappe.utils && frappe.utils.copy_to_clipboard) {
                        frappe.utils.copy_to_clipboard(txt);
                    } else if (navigator.clipboard) {
                        navigator.clipboard.writeText(txt);
                    }
                    frappe.show_alert({ message: __('Đã sao chép mô tả VNACCS.'), indicator: 'green' });
                });
                $wrap.find('.tc-btn-customs-apply-draft').off('click').on('click', function () {
                    const updates = [];
                    $wrap.find('.tc-vnaccs-apply-chk:checked').each(function () {
                        const idx = Number($(this).attr('data-idx'));
                        const it = items[idx];
                        if (it && it.standardized_description_vi) {
                            updates.push({
                                item_code: it.item_code || '',
                                row_idx: idx,
                                description: it.standardized_description_vi
                            });
                        }
                    });
                    if (!updates.length) {
                        frappe.msgprint(__('Hãy chọn ít nhất 1 mặt hàng để áp dụng.'));
                        return;
                    }
                    const btnEl = $(this);
                    btnEl.prop('disabled', true);
                    frappe.call({
                        method: 'logistics_wizard.customs_engine.api.apply_customs_descriptions_draft',
                        args: { declaration_name: res.declaration_name, updates: JSON.stringify(updates) },
                        callback: function (ar) {
                            btnEl.prop('disabled', false);
                            const out = ar && ar.message;
                            if (!out || !out.ok) {
                                $wrap.find('.tc-customs-apply-feedback').html(`<div class="alert alert-danger" style="padding:6px 10px;font-size:12px;">${esc((out && out.error) || 'Không thể cập nhật Tờ khai.')}</div>`);
                                return;
                            }
                            $wrap.find('.tc-customs-apply-feedback').html(`<div class="alert alert-success" style="padding:6px 10px;font-size:12px;">Đã cập nhật mô tả VNACCS cho <strong>${esc(out.updated_count)}</strong> dòng hàng trên <strong>${esc(out.declaration_name)}</strong> (${esc(out.workflow_status)}).</div>`);
                            frappe.show_alert({ message: __('Đã cập nhật bản nháp {0}', [out.declaration_name]), indicator: 'green' });
                            if (self && self.load_case) self.load_case(caseId, false);
                        },
                        error: function () { btnEl.prop('disabled', false); }
                    });
                });
                $wrap.find('.tc-btn-customs-insp-action').off('click').on('click', async function () {
                    await frappe.require('exception_operations.bundle.js');
                    window.LogisticsExceptionUI.newAction(caseId, null, {
                        action_title: `Hoàn tất kiểm tra chuyên ngành / Giấy phép (${caseId})`.slice(0, 140),
                        department: 'Customs',
                        priority: 'High',
                        notes: `Cờ kiểm tra chuyên ngành: ${allFlags.join('; ')}`
                    });
                });
            }
        });
    }

    render(data) {
        if (!data) return;
        this.currentData = data;
        const $q = sel => (this.wrapper ? $(this.wrapper).find(sel) : $(sel));

        // 1. Header
        let h = data.header || {};
        const resolvedCaseId = h.case_id || data.case_id || this.currentCaseId || '';
        $q("#tc-id-text, #tc-header-id").text(h.case_id || "--");
        $q("#tc-status-badge, #tc-header-status").text(h.status ? h.status.toUpperCase() : "ACTIVE");

        let healthClass = (h.health || "Attention").toLowerCase();
        let healthBadgeClass = healthClass === "healthy" ? "badge-success" : (healthClass === "critical" ? "badge-danger" : "badge-warning");
        const canCloseCase = Boolean(data.quick_actions && data.quick_actions.can_close);
        const healthNote = (h.health === "Healthy" && !canCloseCase && !["Closed", "Completed"].includes(h.status)) ? " · Còn Stage Gate" : "";
        $q("#tc-health-badge, #tc-header-health")
            .attr("class", `tc-badge-health ${healthClass} ${healthBadgeClass}`)
            .attr("title", (data.overall_health && data.overall_health.summary) || "")
            .text(`Health: ${(h.health || "Attention").toUpperCase()}${healthNote}`);
        $q("#tc-priority-badge, #tc-header-priority").text(`${h.priority || "Normal"} Priority`);

        $q("#tc-party-text, #tc-meta-party").text(`${h.trade_type || "Import"} Case — ${h.supplier || h.customer || "N/A"}`);
        $q("#tc-docref-text, #tc-meta-po").html(`<a href="${(h.purchase_order ? "/app/purchase-order/" + h.purchase_order : "#")}" class="tc-link">${h.purchase_order || h.sales_order || "N/A"}</a>`);
        $q("#tc-mode-incoterm, #tc-meta-mode-incoterm").text(`${h.mode || "Ocean"} • ${h.incoterm || "FOB"}`);
        $q("#tc-route-text, #tc-meta-route").text(`${h.origin || "N/A"} ➔ ${h.destination || "N/A"}`);
        $q("#tc-owner-text, #tc-meta-owner").text(`${h.owner || "Chưa phân công"} (${h.department || "Logistics"})`);
        $q("#tc-expected-close, #tc-meta-expected-close").text(h.expected_close || "N/A");

        // 1b. Executive Case Digest Banner (M1)
        const digest = data.executive_digest || {};
        const digestSummary = (digest.summary || "").trim();
        let $digestBanner = $q("#tc-executive-digest-banner");
        if (digestSummary) {
            if (!$digestBanner.length) {
                $digestBanner = $(`<div id="tc-executive-digest-banner" style="margin: 12px 0 16px 0; padding: 12px 16px; border-radius: 10px; border: 1px solid #bae6fd; background: #f0f9ff; color: #0c4a6e; font-size: 13.5px; line-height: 1.6; display: flex; gap: 10px; align-items: flex-start;"></div>`);
                const $anchor = $q("#tc-lifecycle-card .tc-card-header").first();
                if ($anchor.length) {
                    $anchor.after($digestBanner);
                } else {
                    $q("#tab-pane-overview").prepend($digestBanner);
                }
            }
            const sourceLabel = digest.source === "llm" ? "AI Digest" : (digest.source === "cache" ? "AI Digest (Cached)" : "Tóm tắt điều hành");
            const safeSummary = frappe.utils.escape_html(digestSummary);
            $digestBanner.html(`<span style="font-weight: 700; white-space: nowrap; color: #0369a1;">[${sourceLabel}]</span><span>${safeSummary}</span>`);
            $digestBanner.show();
        } else if ($digestBanner.length) {
            $digestBanner.hide();
        }

        // 2. Lifecycle Stepper
        if (data.lifecycle) {
            let lc = data.lifecycle;
            $q("#tc-current-stage-callout, #tc-lifecycle-current-label").html(`Giai đoạn hiện tại: <strong>${lc.current_stage || "IN TRANSIT"}</strong>`);

            let $stepper = $q("#tc-lifecycle-stepper");
            $stepper.empty();
            let stages = lc.stages || [];
            stages.forEach((st, idx) => {
                let statusClass = st.status;
                let iconContent = statusClass === "completed" ? "✓" : (statusClass === "current" ? "●" : "○");
                let nodeHtml = `
                    <div class="tc-step-item ${statusClass}">
                        <div class="tc-step-circle">${iconContent}</div>
                        <div class="tc-step-label">${st.label}</div>
                    </div>
                `;
                $stepper.append(nodeHtml);
            });

            if (lc.previous_milestone) {
                $q("#tc-prev-ms-title, #tc-ms-prev-title").text(lc.previous_milestone.title);
                $q("#tc-prev-ms-date, #tc-ms-prev-date").text(lc.previous_milestone.date);
            }
            if (lc.next_milestone) {
                $q("#tc-next-ms-title, #tc-ms-next-title").text(lc.next_milestone.title);
                $q("#tc-next-ms-date, #tc-ms-next-date").text(lc.next_milestone.eta);
            }
        }

        // 3. Health & Readiness Grid (6 Cards)
        if (data.overall_health && data.overall_health.cards) {
            const isExportCase = data.header && String(data.header.trade_type || '').toLowerCase() === 'export';
            const lcvEffective = Boolean(data.cost_summary && data.cost_summary.stock_cost_effective);
            const cardLabelMap = { warehouse: 'Kho hàng', cost: 'Chi phí', exceptions: 'Sự cố' };
            const cardValueMap = {
                'NOT READY': 'Chưa sẵn sàng', 'NOT APPLICABLE': 'Không áp dụng', 'IN PROGRESS': 'Đang xử lý', 'COMPLETED': 'Hoàn tất',
                'DISCREPANCY': 'Chênh lệch KCS', 'DRAFT': 'Bản nháp',
                'ALMOST READY': isExportCase ? 'Chờ chốt chi phí' : 'Chờ lập LCV',
                'ALLOCATED': isExportCase ? 'Đã chốt chi phí' : (lcvEffective ? 'Đã phân bổ LCV' : 'Chờ LCV hợp lệ'),
                'FINALIZED': isExportCase ? 'Đã chốt chi phí' : (lcvEffective ? 'Đã ghi nhận LCV' : 'Chờ LCV hợp lệ')
            };
            let $grid = $q('#tc-health-grid');
            $grid.empty();
            data.overall_health.cards.forEach(card => {
                let label = cardLabelMap[card.key] || card.label;
                let val = card.value;
                let sub = card.sub;
                let cls = card.class || 'neutral';
                if (card.key === 'warehouse') {
                    if (isExportCase) {
                        val = 'Không áp dụng';
                        sub = 'Không áp dụng cho xuất khẩu';
                        cls = 'neutral';
                    } else {
                        val = cardValueMap[val] || val;
                    }
                } else if (card.key === 'cost') {
                    val = cardValueMap[val] || val;
                } else if (card.key === 'exceptions') {
                    val = String(val || '').replace(/\bOPEN\b/i, 'Đang mở');
                    sub = String(sub || '').replace(/\bCritical\b/i, 'Nghiêm trọng');
                }
                let cardHtml = `
                    <div class="tc-health-card ${cls}">
                        <div class="tc-hc-label">${label}</div>
                        <div class="tc-hc-val">${val}</div>
                        <div class="tc-hc-sub">${sub}</div>
                    </div>
                `;
                $grid.append(cardHtml);
            });
        }

        // 4. Shipment Summary
        if (data.shipment_summary) {
            let s = data.shipment_summary;
            let multiText = s.total_shipments > 1 ? `<div style="margin-top: 8px; font-size: 11px; color: #64748b; font-weight: 600;">Tổng số: <strong>${s.total_shipments} Shipments</strong> (${s.shipment_counts.in_transit} Đang đi, ${s.shipment_counts.delivered} Đã đến)</div>` : '';
            let html = `
                <table class="tc-kv-table">
                    <tr><td class="tc-kv-key">Mã vận đơn (Shipment ID):</td><td class="tc-kv-val font-weight-bold text-primary">${s.shipment_id || 'N/A'}</td></tr>
                    <tr><td class="tc-kv-key">Hãng vận tải (Carrier):</td><td class="tc-kv-val">${s.carrier || 'N/A'}</td></tr>
                    <tr><td class="tc-kv-key">Tên phương tiện (Vessel/Flight):</td><td class="tc-kv-val">${s.vessel || 'N/A'}</td></tr>
                    <tr><td class="tc-kv-key">Số lượng Container:</td><td class="tc-kv-val">${s.container_count || 1} Containers</td></tr>
                    <tr><td class="tc-kv-key">Cảng xuất (POL):</td><td class="tc-kv-val">${s.pol || 'N/A'}</td></tr>
                    <tr><td class="tc-kv-key">Cảng nhập (POD):</td><td class="tc-kv-val">${s.pod || 'N/A'}</td></tr>
                    <tr><td class="tc-kv-key">Ngày khởi hành (ATD):</td><td class="tc-kv-val">${s.atd || 'N/A'}</td></tr>
                    <tr><td class="tc-kv-key">Lịch dự kiến ban đầu (Original ETA):</td><td class="tc-kv-val">${s.original_eta || 'N/A'}</td></tr>
                    <tr><td class="tc-kv-key">ETA hiện tại:</td><td class="tc-kv-val text-primary font-weight-bold">${s.current_eta || 'N/A'}</td></tr>
                    <tr><td class="tc-kv-key">Độ trễ hành trình (Delay):</td><td class="tc-kv-val ${s.delay_days > 0 ? 'text-danger' : 'text-success'} font-weight-bold">${s.delay_days > 0 ? '+' + s.delay_days + ' ngày (Delay)' : 'Đúng hạn (On-time)'}</td></tr>
                    ${s.predictive_delay ? `<tr><td class="tc-kv-key">Dự báo trễ (Predictive AI):</td><td class="tc-kv-val ${s.predictive_delay.risk_level === 'High' ? 'text-danger' : (s.predictive_delay.risk_level === 'Medium' ? 'text-warning' : 'text-success')} font-weight-bold">${s.predictive_delay.predicted_delay_days} ngày (${frappe.utils.escape_html(s.predictive_delay.risk_level)})</td></tr>` : ''}
                    ${s.free_time_guardian ? `<tr><td class="tc-kv-key">Free-time DEM/DET:</td><td class="tc-kv-val ${s.free_time_guardian.at_risk ? 'text-danger font-weight-bold' : 'text-muted'}">${frappe.utils.escape_html(s.free_time_guardian.message)}</td></tr>` : ''}
                </table>
                ${multiText}
            `;
            $q('#tc-shipment-summary-body, #tc-shipment-body').html(html);
        }

        // 5. Document Readiness
        if (data.document_readiness) {
            let doc = data.document_readiness;
            $q('#tc-doc-readiness-badge, #tc-docs-pct-badge').text(`${doc.ready_count} / ${doc.total_count} Sẵn sàng (${doc.percentage}%)`);
            let alertHtml = '';
            if (doc.missing_urgent && doc.missing_urgent.length > 0) {
                alertHtml = doc.missing_urgent.map(m => `
                    <div class="tc-urgent-doc-alert">
                        <strong>⚠ Thiếu khẩn cấp: ${m.name}</strong><br>
                        <span style="font-size: 11px;">Hạn chót: ${m.deadline} • ${m.note}</span>
                    </div>
                `).join('');
            }
            let catsHtml = (doc.categories || []).map(cat => `
                <div class="tc-doc-cat-box">
                    <span>${cat.name}</span>
                    <span class="${cat.status === 'completed' ? 'text-success' : 'text-warning'} font-weight-bold">
                        ${cat.ready}/${cat.total} ${cat.status === 'completed' ? '✓' : '⚠'}
                    </span>
                </div>
            `).join('');

            const aiSparkleSvg = (window.LogisticsBusinessAI && window.LogisticsBusinessAI.AI_SPARKLE_SVG)
                || '<svg class="lw-ai-sparkle-icon" width="13" height="13" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2L14.4 8.6L21 11L14.4 13.4L12 20L9.6 13.4L3 11L9.6 8.6L12 2Z"/></svg>';
            const docAiBtnHtml = `<button type="button" class="btn btn-xs btn-default btn-lw-ai" id="tc-btn-ai-doc-checklist" title="AI rà soát chứng từ &amp; Incoterms" aria-label="AI rà soát chứng từ &amp; Incoterms">${aiSparkleSvg}<span>AI</span></button>`;
            const $docHdr = $q('#tc-documents-card .tc-card-header');
            if ($docHdr.length) {
                let $right = $docHdr.find('> .tc-card-header-right');
                if (!$right.length) {
                    $right = $('<div class="tc-card-header-right"></div>');
                    const $siblings = $docHdr.children().not('.tc-card-title');
                    $docHdr.append($right);
                    if ($siblings.length) $right.append($siblings);
                }
                $right.find('#tc-btn-ai-doc-checklist').remove();
                $right.append(docAiBtnHtml);
                if (window.LogisticsAIModalManager && resolvedCaseId) {
                    const docState = window.LogisticsAIModalManager.getState(`doc_checklist:${resolvedCaseId}`);
                    window.LogisticsAIModalManager.applyTriggerState($right.find('#tc-btn-ai-doc-checklist'), docState);
                }
            }
            $q('#tc-doc-readiness-body, #tc-docs-body').html(`
                ${alertHtml}
                <div class="progress" style="height: 10px; margin-bottom: 12px; border-radius: 5px;">
                    <div class="progress-bar ${doc.percentage === 100 ? 'bg-success' : 'bg-warning'}" style="width: ${doc.percentage}%;"></div>
                </div>
                <div class="tc-doc-cat-grid">
                    ${catsHtml}
                </div>
                ${doc.cross_check ? `
                <div class="alert alert-${doc.cross_check.status === 'Match' ? 'success' : (doc.cross_check.status === 'Mismatch' ? 'danger' : 'secondary')}" style="margin-top: 10px; margin-bottom: 0; padding: 8px 12px; font-size: 12px;">
                    <strong>3-Way Cross-Check:</strong> ${frappe.utils.escape_html(doc.cross_check.status || 'Not Checked')}
                    ${doc.cross_check.summary ? ` — ${frappe.utils.escape_html(doc.cross_check.summary)}` : ''}
                </div>` : ''}
                <div style="margin-top: 14px; text-align: right; display: flex; justify-content: flex-end; gap: 6px; flex-wrap: wrap;">
                    <button class="btn btn-xs btn-default" id="tc-btn-view-docs"><i class="fa fa-folder-open-o"></i> Quản lý Hồ sơ Chi tiết</button>
                </div>
            `);
        }

        // 6. Customs & Compliance Summary
        if (data.customs_readiness) {
            let cr = data.customs_readiness;
            $q('#tc-customs-badge, #tc-customs-status-badge').text(`${cr.status} (${cr.readiness_pct}%)`);
            const aiSparkleSvg = (window.LogisticsBusinessAI && window.LogisticsBusinessAI.AI_SPARKLE_SVG)
                || '<svg class="lw-ai-sparkle-icon" width="13" height="13" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2L14.4 8.6L21 11L14.4 13.4L12 20L9.6 13.4L3 11L9.6 8.6L12 2Z"/></svg>';
            const custAiBtnHtml = `<button type="button" class="btn btn-xs btn-default btn-lw-ai" id="tc-btn-ai-customs-draft" title="AI chuẩn hóa mô tả hàng hóa VNACCS" aria-label="AI chuẩn hóa mô tả hàng hóa VNACCS">${aiSparkleSvg}<span>AI</span></button>`;
            const $custHdr = $q('#tc-customs-card .tc-card-header');
            if ($custHdr.length) {
                let $right = $custHdr.find('> .tc-card-header-right');
                if (!$right.length) {
                    $right = $('<div class="tc-card-header-right"></div>');
                    const $siblings = $custHdr.children().not('.tc-card-title');
                    $custHdr.append($right);
                    if ($siblings.length) $right.append($siblings);
                }
                $right.find('#tc-btn-ai-customs-draft').remove();
                $right.append(custAiBtnHtml);
                if (window.LogisticsAIModalManager && resolvedCaseId) {
                    const custState = window.LogisticsAIModalManager.getState(`customs_draft:${resolvedCaseId}`);
                    window.LogisticsAIModalManager.applyTriggerState($right.find('#tc-btn-ai-customs-draft'), custState);
                }
            }
            $q('#tc-customs-body').html(`
                <table class="tc-kv-table">
                    <tr><td class="tc-kv-key">Mã phân loại HS:</td><td class="tc-kv-val font-weight-bold">${cr.hs_classification}</td></tr>
                    <tr><td class="tc-kv-key">Trạng thái phê duyệt HS:</td><td class="tc-kv-val text-success">✓ ${cr.hs_approval_status}</td></tr>
                    <tr><td class="tc-kv-key">Xác thực Xuất xứ (Origin):</td><td class="tc-kv-val text-success">${cr.origin_verified ? '✓ Đã xác thực' : 'Chưa xác thực'}</td></tr>
                    <tr><td class="tc-kv-key">Trị giá Hải quan (Value):</td><td class="tc-kv-val text-success">${cr.customs_value_verified ? '✓ Đã xác thực' : 'Chưa xác thực'}</td></tr>
                    <tr><td class="tc-kv-key">Tờ khai Hải quan (Declaration):</td><td class="tc-kv-val text-warning font-weight-bold">${cr.declaration_status}</td></tr>
                    <tr><td class="tc-kv-key">Giấy phép chuyên ngành:</td><td class="tc-kv-val">${cr.license}</td></tr>
                    <tr><td class="tc-kv-key">Kiểm tra chuyên ngành:</td><td class="tc-kv-val">${cr.inspection}</td></tr>
                    <tr><td class="tc-kv-key">Tình trạng Thông quan:</td><td class="tc-kv-val ${cr.clearance_status === 'CLEARED' ? 'text-success font-weight-bold' : 'text-danger font-weight-bold'}">${cr.clearance_status}</td></tr>
                </table>
            `);
        }

        const alreadyClosed = ['Closed', 'Completed'].includes((data.header || {}).status);
        this._caseClosed = alreadyClosed;

        // 7. Cost Summary (Supports both Import Landed Cost & Export Cost Variance)
        if (data.cost_summary) {
            let cs = data.cost_summary;
            let isExport = data.header && String(data.header.trade_type || '').toLowerCase() === 'export';
            let orderLabel = isExport ? 'Trị giá lô xuất SO/SI' : 'Trị giá hàng mua PO';
            let costLabel = isExport ? 'Chi phí xuất khẩu thực tế' : 'Tổng chi phí logistics thực tế';
            let varianceSign = cs.variance_amount >= 0 ? '+' : '';
            let varianceClass = cs.variance_amount > 0 ? 'text-danger' : 'text-success';
            const lcvEffective = Boolean(cs.stock_cost_effective);
            const costStatusMap = {
                'DRAFT': 'Bản nháp',
                'IN PROGRESS': 'Đang đối soát',
                'ALMOST READY': isExport ? 'Chờ chốt chi phí' : 'Chờ lập LCV hợp lệ',
                'ALLOCATED': isExport ? 'Đã chốt chi phí' : (lcvEffective ? 'Đã phân bổ LCV' : 'Chờ LCV hợp lệ'),
                'FINALIZED': isExport ? 'Đã chốt chi phí' : (lcvEffective ? 'Đã ghi nhận LCV' : 'Chờ LCV hợp lệ')
            };
            let costStatusText = costStatusMap[cs.cost_finalization_status] || cs.cost_finalization_status;
            $q('#tc-cost-status-badge').text(`${costStatusText} (${varianceSign}${cs.variance_pct}%)`);

            let breakdownRows = (cs.breakdown || []).map(b => `
                <tr>
                    <td style="padding: 4px 0; color: #64748b;">${b.label}</td>
                    <td style="padding: 4px 0; text-align: right; font-weight: 600;">${frappe.utils.escape_html(cs.currency || 'USD')} ${Number(b.amount || 0).toLocaleString()}</td>
                </tr>
            `).join('');

            const curr = cs.currency || 'USD';
            const baseCurr = cs.base_currency || curr;
            const showBase = baseCurr && baseCurr !== curr;
            const thirdCellLabel = isExport
                ? 'Chênh lệch dự toán'
                : (lcvEffective ? 'Giá vốn LCV đã vốn hóa' : 'Giá vốn dự kiến (chưa LCV)');
            const thirdCellColor = (isExport || lcvEffective) ? '#0f766e' : '#475569';
            const prGoodsSub = (!isExport && cs.has_received_goods && Number(cs.received_goods_value || 0) !== Number(cs.purchase_value || 0))
                ? `<div style="font-size:11px;color:#0369a1;margin-top:2px;">Hàng đạt PR: ${frappe.utils.escape_html(curr)} ${Number(cs.received_goods_value || 0).toLocaleString()}</div>`
                : '';
            const actualBaseSub = showBase && Number(cs.base_actual_cost || 0) > 0
                ? `<div style="font-size:11px;color:#64748b;margin-top:2px;">${frappe.utils.escape_html(baseCurr)} ${Number(cs.base_actual_cost || 0).toLocaleString()}</div>`
                : '';
            const capBaseSub = (!isExport && lcvEffective && showBase && cs.base_capitalized_landed_cost)
                ? `<div style="font-size:11px;color:#0f766e;font-weight:600;margin-top:2px;">${frappe.utils.escape_html(baseCurr)} ${Number(cs.base_capitalized_landed_cost || 0).toLocaleString()}</div>`
                : '';
            const lcvRollupHtml = isExport
                ? '<span>Loại hình: <strong>Xuất khẩu</strong></span>'
                : (lcvEffective
                    ? `<span>Đã ghi nhận LCV thực tế: <strong>${cs.costs_allocated}/${cs.invoices_total}</strong>${cs.lcv_id ? ` (${frappe.utils.escape_html(cs.lcv_id)})` : ''}</span>`
                    : (cs.lcv_id
                        ? `<span>Trạng thái LCV: <strong class="text-warning">${frappe.utils.escape_html(cs.lcv_id)} (Chưa duyệt / chưa ghi nhận)</strong></span>`
                        : '<span>Trạng thái LCV: <strong class="text-muted">Chưa có LCV hợp lệ</strong></span>'));

            $q('#tc-cost-body').html(`
                <div class="m46-cost-equation">
                    <div>
                        <div class="m46-cost-cell-label">${orderLabel}</div>
                        <div class="m46-cost-cell-val">${frappe.utils.escape_html(curr)} ${Number(cs.purchase_value || 0).toLocaleString()}</div>
                        ${prGoodsSub}
                    </div>
                    <div>
                        <div class="m46-cost-cell-label">Dự toán: ${frappe.utils.escape_html(curr)} ${Number(cs.estimated_cost || 0).toLocaleString()}</div>
                        <div class="m46-cost-cell-val ${varianceClass}">
                            ${frappe.utils.escape_html(curr)} ${Number(cs.actual_cost || 0).toLocaleString()} <span style="font-size: 11px;">(${varianceSign}${cs.variance_pct}%)</span>
                        </div>
                        ${actualBaseSub}
                    </div>
                    <div>
                        <div class="m46-cost-cell-label">${thirdCellLabel}</div>
                        <div class="m46-cost-cell-val" style="color: ${thirdCellColor};">
                            ${isExport ? (varianceSign + frappe.utils.escape_html(curr) + ' ' + Number(cs.variance_amount || 0).toLocaleString()) : (frappe.utils.escape_html(curr) + ' ' + Number(cs.actual_landed_cost || 0).toLocaleString())}
                        </div>
                        ${capBaseSub}
                    </div>
                </div>
                <div style="font-size: 12px; font-weight: 700; color: #0f172a; margin-bottom: 6px;">${costLabel} theo nhóm:</div>
                <table style="width: 100%; font-size: 12px; margin-bottom: 10px;">
                    ${breakdownRows}
                </table>
                <div class="m46-cost-rollups">
                    <span>Hóa đơn nhận: <strong>${cs.invoices_received}/${cs.invoices_total}</strong></span>
                    <span>Đã thẩm định: <strong>${cs.costs_verified}/${cs.invoices_total}</strong></span>
                    ${lcvRollupHtml}
                </div>
            `);
        }

        // 8. Warehouse Readiness (M5 only: permission-checked, latest receipt)
        {
            const warehouseCaseId = this.currentCaseId || h.case_id || data.case_id;
            const selectedWarehouseCase = this.currentCaseId;
            const isExportCase = String((data.header || {}).trade_type || '').toLowerCase() === 'export';
            const warehouseTicket = this._m5WarehouseTicket = (this._m5WarehouseTicket || 0) + 1;
            const target = {
                wrapper: this.wrapper,
                $el: sel => $q(sel),
                steps: data.next_steps || [],
                closed: alreadyClosed,
                isExport: isExportCase,
                isCurrent: () => this._m5WarehouseTicket === warehouseTicket && this.currentCaseId === selectedWarehouseCase,
                render: (html, badge) => {
                    if (!target.isCurrent()) return;
                    $q('#tc-wh-badge, #tc-warehouse-status-badge').text(badge);
                    const panel = $q('#tc-wh-body, #tc-warehouse-body').html(html);
                    if (window.LogisticsWarehouseUI) window.LogisticsWarehouseUI.bindLinks(panel);
                }
            };
            if (isExportCase) {
                $q('#tc-warehouse-card .tc-card-header [data-business-ai], #tc-warehouse-card .tc-card-header .tc-quick-assign-btn').remove();
                target.render('<p class="text-muted" style="margin:4px 0;">Không áp dụng cho hồ sơ xuất khẩu (chỉ áp dụng cho lô nhập khẩu).</p>', 'Không áp dụng');
            } else {
                target.render('<p>Đang đọc phiếu kho mới nhất và xác minh PR…</p>', 'Đang đọc');
                const warehouseFailure = () => target.render('<p class="text-danger">Không đọc được trạng thái sẵn sàng kho. Hãy làm mới; không dùng dữ liệu mẫu hoặc bản lưu cũ để xác nhận nhập kho.</p>', 'Chưa xác minh');
                if (!warehouseCaseId) warehouseFailure();
                else {
                    const warehouseTimer = setTimeout(warehouseFailure, 20000);
                    frappe.require('warehouse_receiving.bundle.js').then(() => {
                        clearTimeout(warehouseTimer);
                        if (!target.isCurrent()) return;
                        if (window.LogisticsWarehouseUI) window.LogisticsWarehouseUI.loadOverview(warehouseCaseId, target);
                        else warehouseFailure();
                    }).catch(() => { clearTimeout(warehouseTimer); warehouseFailure(); });
                }
            }
        }

        // 9. Top Open Exceptions & 10. Upcoming Actions — live M6 only
        {
            const m6CaseId=data.case_id;
            const m6Ticket=this._m6Ticket=(this._m6Ticket||0)+1;
            const m6Controller=this;
            $q('#tc-exceptions-body,#tc-actions-body').text('Đang xác minh sự cố và hành động…');
            frappe.require('exception_operations.bundle.js').then(()=>window.LogisticsExceptionUI.load(m6Controller,m6CaseId,m6Ticket)).catch(()=>{
                if(m6Ticket===m6Controller._m6Ticket)$q('#tc-exceptions-body,#tc-actions-body').text('Không tải được M6; chưa xác minh dữ liệu.');
            });
        }

        // 11. Related ERP Documents
        if (data.related_erp_documents) {
            const docStatusMap = { Draft: 'Bản nháp', Submitted: 'Đã duyệt', Cancelled: 'Đã hủy', Completed: 'Hoàn thành', Linked: 'Đã liên kết', UNVERIFIED: 'Chưa xác minh' };
            let erpHtml = data.related_erp_documents.map(d => `
                <tr>
                    <td style="padding: 6px 0; font-weight: 600; color: #64748b;">${d.doctype}</td>
                    <td style="padding: 6px 0;"><a href="${d.link}" class="tc-link font-weight-bold">${d.name}</a></td>
                    <td style="padding: 6px 0; text-align: right;">
                        <span class="tc-badge-erp ${d.status === 'Submitted' || d.status === 'Completed' ? 'submitted' : 'pending'}">${docStatusMap[d.status] || d.status}</span>
                    </td>
                </tr>
            `).join('');
            $q('#tc-related-erp-body').html(`<table style="width: 100%; font-size: 12px;">${erpHtml}</table>`);
        }

        // 12. Responsibility Matrix
        if (data.responsibility_matrix) {
            let respHtml = data.responsibility_matrix.map(r => `
                <tr>
                    <td style="padding: 6px 0; font-weight: 700; color: #0284c7;">${r.role}</td>
                    <td style="padding: 6px 0; font-weight: 600; color: #0f172a;">${r.name}</td>
                    <td style="padding: 6px 0; color: #64748b; font-size: 11px;">${r.department}</td>
                </tr>
            `).join('');
            $q('#tc-responsibility-body').html(`<table style="width: 100%; font-size: 12px;">${respHtml}</table>`);
        }

        // 13. Activity Timeline
        if (data.activity_timeline) {
            let actHtml = data.activity_timeline.map(e => `
                <div class="tc-timeline-event">
                    <div class="tc-event-time">${e.time}</div>
                    <div class="tc-event-desc">
                        <strong style="color: #0284c7;">${e.actor}:</strong> ${e.event}
                    </div>
                </div>
            `).join('');
            $q('#tc-activity-body').html(actHtml || '<div class="text-muted">Chưa có nhật ký hoạt động.</div>');
        }

        // 14. Quick Actions & Stage Gate
        if (data.quick_actions) {
            let qa = data.quick_actions;
            const gateController = this;
            const escape = value => frappe.utils.escape_html(String(value == null ? '' : value));
            const labels = {PASS:'Đạt',FAIL:'Chưa đạt',NOT_APPLICABLE:'Không áp dụng',UNVERIFIED:'Chưa xác minh'};
            const colors = {PASS:['#166534','#f0fdf4'],FAIL:['#991b1b','#fef2f2'],UNVERIFIED:['#854d0e','#fefce8'],NOT_APPLICABLE:['#4b5563','#f3f4f6']};
            const alreadyClosed = ['Closed','Completed'].includes((data.header || {}).status);
            const caseIdForGate = (data.header && data.header.case_id) || data.case_id || (this && this.currentCaseId) || '';
            const evidenceHtml = value => Array.isArray(value)
                ? '<ul>'+value.map(v=>'<li>'+evidenceHtml(v)+'</li>').join('')+'</ul>'
                : value && typeof value === 'object'
                    ? '<dl>'+Object.entries(value).map(([key,v])=>'<dt>'+escape(key)+'</dt><dd>'+evidenceHtml(v)+'</dd>').join('')+'</dl>'
                    : escape(value);
            const GATE_GUIDES = {
                GATE_DOCUMENTS: { hint: 'Yêu cầu: Toàn bộ chứng từ bắt buộc (DOC-CI, DOC-PL, DOC-BL...) đã Received/Verified.', dt: 'Trade Document', dept: 'Logistics', title: 'Bổ sung & duyệt chứng từ thiếu cho ' + caseIdForGate },
                GATE_CUSTOMS: { hint: 'Yêu cầu: Có Tờ khai Hải quan (Customs Declaration) ở trạng thái Cleared.', dt: 'Customs Declaration', dept: 'Customs', title: 'Xử lý thông quan tờ khai hải quan cho ' + caseIdForGate },
                GATE_CLEARING: { hint: 'Yêu cầu: Toàn bộ công nợ/thuế hải quan và đối soát thanh toán đã khớp.', dt: 'Customs Declaration', dept: 'Accounting', title: 'Hoàn tất đối soát công nợ hải quan cho ' + caseIdForGate },
                GATE_LCV: { hint: 'Yêu cầu: Có Landed Cost Voucher đã Submit phân bổ cho lô nhập khẩu.', dt: 'Landed Cost Voucher', dept: 'Accounting', title: 'Lập & Submit Landed Cost Voucher cho ' + caseIdForGate },
                GATE_WAREHOUSE: { hint: 'Yêu cầu: Phiếu nhập kho (Trade Warehouse Receipt / PR) đã hoàn tất và Submit.', dt: 'Trade Warehouse Receipt', dept: 'Warehouse', title: 'Hoàn tất nhập kho & Submit PR cho ' + caseIdForGate },
                GATE_EXCEPTIONS: { hint: 'Yêu cầu: Không còn Shipment Exception nào đang mở (Open / Escalated).', dt: 'Shipment Exception', dept: 'Logistics', title: 'Xử lý dứt điểm sự cố đang mở của ' + caseIdForGate },
                GATE_SETTLEMENT: { hint: 'Yêu cầu: Toàn bộ dòng chi phí trên Trade Cost Sheet có số hóa đơn và ở trạng thái Verified/Allocated.', dt: 'Trade Cost Sheet', dept: 'Accounting', title: 'Đối soát hóa đơn & chốt chi phí cho ' + caseIdForGate }
            };
            let rulesHtml = qa.stage_gate_items ? qa.stage_gate_items.map(g => {
                const color=colors[g.status] || colors.UNVERIFIED;
                const guide = GATE_GUIDES[g.code] || {};
                const hintHtml = guide.hint ? '<div style="margin-top:4px;">'+escape(guide.hint)+'</div>' : '';
                const assignBtnHtml = (g.status !== 'PASS' && g.status !== 'NOT_APPLICABLE' && guide.dept && !alreadyClosed)
                    ? '<button type="button" class="btn btn-xs btn-primary tc-quick-assign-btn" data-dept="'+escape(guide.dept)+'" data-default-title="'+escape(guide.title || '')+'">Giao việc ('+escape(guide.dept)+')</button>'
                    : '';
                const viewBtnHtml = guide.dt ? '<button type="button" class="btn btn-xs btn-default tc-gate-open-dt" data-dt="'+escape(guide.dt)+'" data-case="'+escape(caseIdForGate)+'">Mở '+escape(guide.dt)+' &rarr;</button>' : '';
                const actionsRowHtml = (assignBtnHtml || viewBtnHtml) ? '<div style="margin-top:8px;display:flex;gap:6px;flex-wrap:wrap;">'+assignBtnHtml+viewBtnHtml+'</div>' : '';
                return '<div class="tc-sg-rule" style="color:'+color[0]+';background:'+color[1]+';border-left:3px solid '+color[0]+';padding:8px 12px;margin:6px 0;display:block"><div class="tc-gate-heading"><strong>'+escape(g.label)+'</strong><span>'+escape(labels[g.status] || g.status)+'</span></div><div>'+escape(g.reason)+'</div>'+actionsRowHtml+'<details class="tc-gate-evidence" style="margin-top:6px;"><summary>Chi tiết kiểm tra</summary><small>Mã kiểm tra: '+escape(g.code)+'</small>'+hintHtml+evidenceHtml(g.evidence)+'</details></div>';
            }).join('') : (qa.close_reasons || []).map(r => '<div class="tc-sg-rule">'+escape(r)+'</div>').join('');
            const isManagerUser = typeof frappe !== 'undefined' && ((frappe.session && frappe.session.user === 'Administrator') || (Array.isArray(frappe.user_roles) && (frappe.user_roles.includes('System Manager') || frappe.user_roles.includes('Logistics Manager'))));
            const overrideBtnHtml = (!qa.can_close && !alreadyClosed && isManagerUser)
                ? `<button class="btn btn-sm btn-warning" id="tc-btn-override-close-case" style="margin-right:8px;" data-case="${escape(caseIdForGate)}">Manager Override &amp; Đóng Case</button>`
                : '';
            $q('#tc-stage-gate-body').html(`
                ${alreadyClosed ? '<div class="text-muted" style="font-size:12px;margin-bottom:10px;">Hồ sơ đã đóng — chỉ hiển thị thao tác tra cứu chứng từ và xem kết quả tại từng phân hệ.</div>' : `<div class="tc-action-btn-group">
                    <button class="btn btn-default" id="btn-upload-doc"><i class="fa fa-upload"></i> Upload Document</button>
                    <button class="btn btn-default" id="btn-update-customs"><i class="fa fa-check-circle"></i> Update Customs</button>
                </div>`}
                <div class="tc-stage-gate-box" style="background:#fff;border:1px solid #e5e7eb">
                    <div class="tc-sg-title" style="color:#374151">
                        <i class="fa fa-lock"></i> ĐIỀU KIỆN CHỐT ĐÓNG CASE
                    </div>
                    ${rulesHtml}
                    <div style="margin-top: 10px; display: flex; justify-content: flex-end; align-items: center;">
                        ${overrideBtnHtml}
                        <button class="btn btn-sm ${qa.can_close ? 'btn-success' : 'btn-secondary'} font-weight-bold" id="tc-btn-close-case" ${alreadyClosed ? 'disabled' : ''}>
                            <i class="fa fa-check-square-o"></i> ${alreadyClosed ? 'Case đã đóng' : qa.can_close ? 'Đóng Trade Case' : 'Chưa thể đóng — Xem lý do'}
                        </button>
                    </div>
                </div>
            `);
            $q('#tc-stage-gate-body').off('click.gateOverride').on('click.gateOverride', '#tc-btn-override-close-case', function (e) {
                e.preventDefault();
                const cid = $(this).attr('data-case');
                if (!cid || typeof frappe === 'undefined' || !frappe.prompt) return;
                frappe.prompt([
                    { fieldname: 'override_reason', fieldtype: 'Small Text', label: __('Lý do Manager Override Stage Gate (lưu Audit Log)'), reqd: 1 }
                ], (vals) => {
                    frappe.call({
                        method: 'logistics_wizard.api.close_trade_case',
                        args: { case_id: cid, override_reason: vals.override_reason },
                        type: 'POST',
                        freeze: true,
                        callback(r) {
                            if (r && r.message && r.message.success) {
                                frappe.show_alert({ message: r.message.message, indicator: 'orange' });
                                if (gateController && gateController.load_case) gateController.load_case(cid);
                            }
                        }
                    });
                }, __('Xác nhận Manager Override Stage Gate'), __('Đóng Case (Audit)'));
            });
            $q('#tc-stage-gate-body').off('click.gateDt').on('click.gateDt', '.tc-gate-open-dt', function (e) {
                e.preventDefault();
                const dt = $(this).attr('data-dt');
                const cid = $(this).attr('data-case');
                if (!dt || typeof frappe === 'undefined' || !frappe.set_route) return;
                if (dt === 'Landed Cost Voucher') {
                    const lcvId = gateController.currentData && gateController.currentData.cost_summary && gateController.currentData.cost_summary.lcv_id;
                    if (lcvId) {
                        frappe.set_route('Form', 'Landed Cost Voucher', lcvId);
                    } else {
                        frappe.set_route('List', dt);
                    }
                } else {
                    if (cid) {
                        frappe.route_options = { trade_case: cid };
                    }
                    frappe.set_route('List', dt);
                }
            });
        }
    }
}


class ShipmentTrackingHub {
    constructor(wrapper, pageName) {
        this.wrapper = wrapper;
        this.pageName = pageName || 'trade-case-overview';
        if (wrapper && typeof frappe !== 'undefined' && frappe.ui && frappe.ui.make_app_page) {
            this.page = frappe.ui.make_app_page({
                parent: wrapper,
                title: __('Trade Case Dossier'),
                single_column: true
            });
            if (this.page && this.page.container) {
                this.page.container.removeClass('container').addClass('container-fluid');
                this.page.container.css({ 'max-width': '100%', 'padding': '0', 'margin': '0' });
            }
            make_page_full_bleed(wrapper);
        }

        this.data = null;
        this.selectedShipment = null;
        this.pendingFocusShipment = null;
        this.currentFilter = 'all';
        this.searchTerm = '';
        this.map = null;
        this.mapLayers = {
            baseLand: null,
            seaOverlay: null,
            routePolylines: [],
            markers: [],
            vehicleMarker: null,
            fleetVehicleMarkers: []
        };
        this.debounceTimer = null;

        if (wrapper) {
            this.init();
        }
    }

    $root() {
        return this.wrapper ? $(this.wrapper) : $(document);
    }

    $el(selector) {
        return this.wrapper ? $(this.wrapper).find(selector) : $(selector);
    }

    ensure_init() {
        if (!this.map) {
            this.init_map();
        }
    }

    init() {
        this.render_skeleton(this.pageName);
        this.bind_events();
    }

    render_skeleton(pageName) {
        // Append HTML template content into main page body
        let template = window.UNIFIED_LOGISTICS_HUB_HTML || '';
        if (!template && frappe.templates) {
            const possibleNames = [
                pageName,
                pageName ? pageName.replace(/-/g, '_') : null,
                'trade_case_overview',
                'managementlogistic',
                'managementLogistic',
                'shipment_tracking_hub'
            ];
            for (let name of possibleNames) {
                if (name && frappe.templates[name]) {
                    template = frappe.render_template(name, {});
                    break;
                }
            }
        }
        if (this.page && this.page.body) {
            $(this.page.body).html(template);
        } else if (this.wrapper) {
            $(this.wrapper).html(template);
        }
    }

    bind_events() {
        const self = this;
        const $root = this.$root();
        const ns = '.lwTracking';

        // 1. Refresh Button
        $root.off('click' + ns, '#hub-btn-refresh').on('click' + ns, '#hub-btn-refresh', function () {
            $(this).find('i').addClass('fa-spin');
            self.refresh(self.selectedShipment ? self.selectedShipment.name : null, () => {
                self.$el('#hub-btn-refresh').find('i').removeClass('fa-spin');
            });
        });

        // 2. Sync Now Button
        $root.off('click' + ns, '#hub-btn-sync-now').on('click' + ns, '#hub-btn-sync-now', function () {
            let target = self.selectedShipment ? self.selectedShipment.name : null;
            self.sync_now(target);
        });

        // 3. KPI Card click filters
        $root.off('click' + ns, '.hub-kpi-card').on('click' + ns, '.hub-kpi-card', function () {
            let filter = $(this).data('filter');
            self.$el('.hub-kpi-card').removeClass('active');
            $(this).addClass('active');

            self.$el('.hub-tab-btn').removeClass('active');
            self.$el(`.hub-tab-btn[data-tab="${filter}"]`).addClass('active');

            self.currentFilter = filter;
            self.filter_and_render_table();
        });

        // 4. Tab Buttons
        $root.off('click' + ns, '.hub-tab-btn').on('click' + ns, '.hub-tab-btn', function () {
            let tab = $(this).data('tab');
            self.$el('.hub-tab-btn').removeClass('active');
            $(this).addClass('active');

            self.$el('.hub-kpi-card').removeClass('active');
            self.$el(`.hub-kpi-card[data-filter="${tab}"]`).addClass('active');

            self.currentFilter = tab;
            self.filter_and_render_table();
        });

        // 5. Search Input with debounce 250ms
        $root.off('input' + ns, '#hub-search-input').on('input' + ns, '#hub-search-input', function () {
            clearTimeout(self.debounceTimer);
            self.debounceTimer = setTimeout(() => {
                self.searchTerm = ($(this).val() || '').trim().toLowerCase();
                self.filter_and_render_table();
            }, 250);
        });

        // 6. Reset Map Button
        $root.off('click' + ns, '#hub-map-reset-btn').on('click' + ns, '#hub-map-reset-btn', function () {
            self.reset_map_view();
        });
    }

    init_map() {
        const self = this;
        const L = window.L || window.leaflet;
        if (!L) {
            console.warn('[TrackingHub] Leaflet is not loaded yet');
            return;
        }

        const $mapEl = this.wrapper ? $(this.wrapper).find('#lw-hub-map') : $('#lw-hub-map');
        if (!$mapEl.length) return;
        const mapEl = $mapEl[0];

        if (mapEl._leaflet_id) {
            try {
                if (this.map) {
                    this.map.invalidateSize();
                    return;
                }
            } catch (e) {}
            try {
                mapEl._leaflet_id = null;
            } catch (e) {}
        }

        // Initialize Map
        try {
            this.map = L.map(mapEl, {
                center: [22.0, 150.0],
                zoom: 3,
                minZoom: 2,
                maxZoom: 18,
                zoomControl: true,
                attributionControl: true
            });

            // 1. OpenStreetMap Tile Layer
            L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                attribution: '&copy; OpenStreetMap contributors',
                maxZoom: 18,
                subdomains: ['a', 'b', 'c']
            }).addTo(this.map);

            // Invalidate size after DOM layout settles
            setTimeout(() => {
                if (self.map) self.map.invalidateSize();
            }, 300);
        } catch (e) {
            console.error('[TrackingHub] Error initializing map:', e);
        }
    }

    refresh(preferredShipment = null, callback = null) {
        const self = this;
        let targetShipment = preferredShipment || this.pendingFocusShipment;
        frappe.call({
            method: 'logistics_wizard.api.get_shipment_tracking_hub_data',
            args: targetShipment ? {
                shipment: targetShipment
            } : {},
            callback: (r) => {
                if (r && r.message) {
                    this.data = r.message;
                    this.render_all(targetShipment);
                    let toFocus = this.pendingFocusShipment || targetShipment;
                    this.pendingFocusShipment = null;
                    if (toFocus) {
                        this.select_shipment(toFocus);
                    }
                }
                if (callback) callback();
            },
            error: function () {
                if (callback) callback();
            }
        });
    }

    get_scoped_exceptions() {
        const allExc = (this.data && Array.isArray(this.data.active_exceptions)) ? this.data.active_exceptions : [];
        if (!this.selectedShipment) return allExc;
        const shpName = this.selectedShipment.name;
        const tcName = this.selectedShipment.trade_case;
        return allExc.filter(exc => {
            if (shpName && exc.shipment_tracking === shpName) return true;
            if (!exc.shipment_tracking && tcName && exc.trade_case === tcName) return true;
            return false;
        });
    }

    render_all(preferredShipment = null) {
        if (!this.data) return;

        // 1. Render KPIs
        this.render_kpis(this.data.kpis || {});

        // 2. Select initial or preferred shipment (Null by default for Fleet Overview)
        let allShipments = this.data.shipments || [];
        if (preferredShipment) {
            this.selectedShipment = allShipments.find(s => 
                s.name === preferredShipment || 
                s.purchase_order === preferredShipment || 
                s.tracking_number === preferredShipment ||
                s.container_id === preferredShipment
            ) || this.data.selected_shipment || null;
        } else {
            this.selectedShipment = null; // Default to overview
        }

        // 3. Render Table
        this.filter_and_render_table();

        // 4. Render Stepper
        this.render_stepper(this.selectedShipment);

        // 5. Render Exceptions Center (scoped when a shipment is selected)
        this.render_exceptions(this.get_scoped_exceptions());

        // 6. Update Map with selected route
        this.update_map_view(this.selectedShipment);
    }

    render_kpis(kpis) {
        this.$el('#kpi-val-total').text(kpis.total_shipments || 0);
        this.$el('#kpi-val-transit').text(kpis.in_transit || 0);
        this.$el('#kpi-val-delayed').text(kpis.delayed_exceptions || 0);
        this.$el('#kpi-val-stale').text(kpis.stale_tracking || 0);

        this.$el('#tab-cnt-all').text(kpis.total_shipments || 0);
        this.$el('#tab-cnt-transit').text(kpis.in_transit || 0);
        this.$el('#tab-cnt-delayed').text(kpis.delayed_exceptions || 0);
        this.$el('#tab-cnt-stale').text(kpis.stale_tracking || 0);

        // Count delivered
        let deliveredCnt = (this.data.shipments || []).filter(s => s.status === 'Delivered' || s.status === 'Completed').length;
        this.$el('#tab-cnt-delivered').text(deliveredCnt);
    }

    filter_and_render_table() {
        const self = this;
        let shipments = this.data ? (this.data.shipments || []) : [];

        // Tab Filtering
        if (this.currentFilter === 'In Transit') {
            shipments = shipments.filter(s => s.status === 'In Transit');
        } else if (this.currentFilter === 'Delayed') {
            shipments = shipments.filter(s => s.is_delayed == 1 || s.status === 'Delayed');
        } else if (this.currentFilter === 'Stale') {
            shipments = shipments.filter(s => s.is_stale == 1);
        } else if (this.currentFilter === 'Delivered') {
            shipments = shipments.filter(s => s.status === 'Delivered' || s.status === 'Completed');
        }

        // Search Term Filtering
        if (this.searchTerm) {
            let q = this.searchTerm;
            shipments = shipments.filter(s => {
                return (s.name && s.name.toLowerCase().includes(q)) ||
                       (s.tracking_number && s.tracking_number.toLowerCase().includes(q)) ||
                       (s.container_id && s.container_id.toLowerCase().includes(q)) ||
                       (s.carrier && s.carrier.toLowerCase().includes(q)) ||
                       (s.purchase_order && s.purchase_order.toLowerCase().includes(q)) ||
                       (s.origin_port && s.origin_port.toLowerCase().includes(q)) ||
                       (s.destination_port && s.destination_port.toLowerCase().includes(q));
            });
        }

        let $tbody = this.$el('#hub-shipments-tbody');
        $tbody.empty();

        if (shipments.length === 0) {
            $tbody.html(`
                <tr>
                    <td colspan="6" class="text-center text-muted" style="padding: 30px;">
                        Không tìm thấy lô hàng nào phù hợp với bộ lọc.
                    </td>
                </tr>
            `);
            return;
        }

        shipments.forEach(s => {
            let isSelected = self.selectedShipment && self.selectedShipment.name === s.name;
            let currentVehMode = s.current_vehicle || self.get_active_vehicle_mode(s, s.progress);
            let vehIconChar = (currentVehMode === 'Air' || currentVehMode === 'Plane') ? '✈️' : ((currentVehMode === 'Ocean' || currentVehMode === 'Ship') ? '🚢' : '🚚');

            // Status Badge
            let statusClass = 'badge-in-transit';
            if (s.status === 'Delayed' || s.is_delayed == 1) statusClass = 'badge-delayed';
            else if (s.status === 'Delivered' || s.status === 'Completed') statusClass = 'badge-delivered';
            else if (s.is_stale == 1) statusClass = 'badge-stale';
            else if (s.status === 'Draft') statusClass = 'badge-draft';

            // Delay Tag
            let delayTag = '<span class="delay-tag-ontime">Đúng hạn</span>';
            if (s.delay_days && s.delay_days > 0) {
                delayTag = `<span class="delay-tag-positive">+${s.delay_days} ngày</span>`;
            }

            let $row = $(`
                <tr class="hub-row-clickable ${isSelected ? 'selected' : ''}" data-name="${s.name}">
                    <td>
                        <div style="font-weight: 700; color: #0284c7;">
                            ${vehIconChar} ${s.name}
                        </div>
                        <div style="font-size: 11px; color: #64748b; font-family: monospace;">
                            ${s.container_id ? 'Cont: ' + s.container_id : (s.tracking_number ? 'Track: ' + s.tracking_number : '')}
                        </div>
                    </td>
                    <td>
                        <div style="font-weight: 600;">${s.carrier || 'Chưa chỉ định'}</div>
                        <div style="font-size: 11px; color: #64748b;">${s.vessel_name || s.flight_number || ''}</div>
                    </td>
                    <td>
                        <div style="font-weight: 500;">${s.origin_port || 'N/A'} ➔ ${s.destination_port || 'N/A'}</div>
                        <div style="margin-top: 2px;"><span class="badge-status ${statusClass}">${s.status}</span></div>
                    </td>
                    <td>
                        <div style="font-size: 11px;">ETD: ${s.atd || s.etd || '—'}</div>
                        <div style="font-size: 11px; font-weight: 600; color: ${s.is_delayed ? '#dc2626' : '#1e293b'};">
                            ETA: ${s.eta || '—'}
                        </div>
                    </td>
                    <td>${delayTag}</td>
                    <td style="text-align: center; white-space: nowrap;">
                        <button type="button" class="btn btn-xs btn-default hub-btn-select-shipment" data-name="${s.name}" title="Xem lộ trình trên bản đồ">
                            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="vertical-align:-2px;"><circle cx="12" cy="12" r="9"/><line x1="12" y1="3" x2="12" y2="7"/><line x1="12" y1="17" x2="12" y2="21"/><line x1="3" y1="12" x2="7" y2="12"/><line x1="17" y1="12" x2="21" y2="12"/></svg>
                        </button>
                        <button type="button" class="btn btn-xs btn-default btn-lw-ai hub-btn-ai-tracking-risk" data-name="${s.name}" title="AI phân tích rủi ro &amp; DEM/DET" aria-label="AI phân tích rủi ro &amp; DEM/DET">
                            <svg class="lw-ai-sparkle-icon" width="13" height="13" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2L14.4 8.6L21 11L14.4 13.4L12 20L9.6 13.4L3 11L9.6 8.6L12 2Z"/></svg><span>AI</span>
                        </button>
                    </td>
                </tr>
            `);

            $row.on('click', function (e) {
                if ($(e.target).closest('a, button, .hub-btn-ai-tracking-risk').length) return;
                if (typeof frappe !== 'undefined' && frappe.set_route) {
                    frappe.set_route('Form', 'Shipment Tracking', s.name);
                }
            });

            $row.find('.hub-btn-select-shipment').on('click', function (e) {
                e.stopPropagation();
                self.select_shipment(s.name);
                const mapEl = (self.wrapper && self.wrapper.querySelector('#lw-hub-map')) || document.getElementById('lw-hub-map');
                if (mapEl && mapEl.scrollIntoView) {
                    mapEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }
                setTimeout(() => {
                    if (self.map) {
                        self.map.invalidateSize();
                        self.update_map_view(self.selectedShipment);
                    }
                }, 180);
            });

            $row.find('.hub-btn-ai-tracking-risk').on('click', function (e) {
                e.stopPropagation();
                self.open_ai_tracking_risk_dialog(s.name, $(this));
            });

            if (window.LogisticsAIModalManager) {
                const trkState = window.LogisticsAIModalManager.getState(`tracking_risk:${s.name}`);
                window.LogisticsAIModalManager.applyTriggerState($row.find('.hub-btn-ai-tracking-risk'), trkState);
            }

            $tbody.append($row);
        });
    }

    select_shipment(shipmentName) {
        const self = this;
        let found = (this.data && this.data.shipments ? this.data.shipments : []).find(s => s.name === shipmentName);
        if (found) {
            this.selectedShipment = found;
        } else {
            this.pendingFocusShipment = shipmentName;
        }

        // Fetch detailed single shipment data
        frappe.call({
            method: 'logistics_wizard.api.get_shipment_tracking_hub_data',
            args: { shipment: shipmentName },
            callback: function (r) {
                if (r && r.message && r.message.selected_shipment) {
                    self.selectedShipment = r.message.selected_shipment;
                }
                // Update Row selection class
                self.$el('#hub-shipments-tbody tr').removeClass('selected');
                self.$el(`#hub-shipments-tbody tr[data-name="${shipmentName}"]`).addClass('selected');

                self.render_stepper(self.selectedShipment);
                self.render_exceptions(self.get_scoped_exceptions());
                self.update_map_view(self.selectedShipment);
            }
        });
    }

    render_stepper(shipment) {
        let $track = this.$el('#hub-stepper-track');
        $track.empty();

        if (!shipment) {
            this.$el('#stepper-shipment-name').text('Chưa chọn lô hàng');
            $track.html(`
                <div class="hub-stepper-empty-hint">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0071E3" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                        <circle cx="12" cy="12" r="10"/>
                        <line x1="12" y1="16" x2="12" y2="12"/>
                        <line x1="12" y1="8" x2="12.01" y2="8"/>
                    </svg>
                    Đang ở chế độ <b>Toàn cảnh</b>. Chọn một lô hàng từ danh sách bên dưới hoặc nhấp vào phương tiện trên bản đồ để theo dõi chi tiết 9 mốc DCSA.
                </div>
            `);
            return;
        }

        this.$el('#stepper-shipment-name').text(`${shipment.name} (${shipment.carrier || ''})`);

        // 9 DCSA Standard Milestones
        const DCSA_LIST = [
            { key: 'BOOKED', label: '1. Đặt chỗ' },
            { key: 'GATE_IN', label: '2. Vào bãi' },
            { key: 'LOADED', label: '3. Xếp hàng' },
            { key: 'DEPARTED', label: '4. Khởi hành' },
            { key: 'TRANSSHIPMENT', label: '5. Trung chuyển' },
            { key: 'ARRIVED', label: '6. Cập cảng' },
            { key: 'DISCHARGED', label: '7. Dỡ hàng' },
            { key: 'GATE_OUT', label: '8. Ra cổng' },
            { key: 'DELIVERED', label: '9. Giao kho' }
        ];

        let routes = shipment.transit_route || [];
        let completedMilestones = new Set();
        let milestoneDates = {};

        routes.forEach(cp => {
            if (cp.milestone) {
                completedMilestones.add(cp.milestone.toUpperCase());
                milestoneDates[cp.milestone.toUpperCase()] = cp.date || cp.timestamp || '';
            }
        });

        // Determine current active milestone (highest completed, or next)
        let currentIdx = -1;
        for (let i = DCSA_LIST.length - 1; i >= 0; i--) {
            if (completedMilestones.has(DCSA_LIST[i].key)) {
                currentIdx = i;
                break;
            }
        }
        if (currentIdx === -1) currentIdx = 0;

        DCSA_LIST.forEach((m, idx) => {
            let isCompleted = completedMilestones.has(m.key);
            let isCurrent = (idx === currentIdx);
            let isDelayed = shipment.is_delayed == 1;

            let itemClass = '';
            if (isCompleted) itemClass += ' completed';
            if (isCurrent) itemClass += ' current';
            if (isDelayed) itemClass += ' delayed';

            let dateStr = milestoneDates[m.key] ? milestoneDates[m.key].split('T')[0] : '';

            $track.append(`
                <div class="hub-step-item ${itemClass}">
                    <div class="hub-step-badge">
                        ${isCompleted ? '✔' : (idx + 1)}
                    </div>
                    <div class="hub-step-title">${m.label}</div>
                    <div class="hub-step-date">${dateStr || (isCurrent ? 'Đang thực hiện' : '—')}</div>
                </div>
            `);
        });
    }

    render_exceptions(exceptions) {
        const self = this;
        const esc = frappe.utils.escape_html;
        let $list = this.$el('#hub-exceptions-list');
        $list.empty();

        let count = exceptions ? exceptions.length : 0;
        this.$el('#hub-exception-count-badge').text(`${count} sự cố`);

        if (this.selectedShipment) {
            const shpEsc = esc(this.selectedShipment.name || '');
            $list.append(`
                <div class="hub-exc-filter-banner" style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 10px;margin-bottom:10px;border-radius:8px;background:#eff6ff;border:1px solid #bfdbfe;font-size:12px;color:#1e40af;">
                    <span><i class="fa fa-filter"></i> Đang lọc theo lô: <strong>${shpEsc}</strong></span>
                    <button type="button" class="btn btn-xs btn-default hub-btn-clear-exc-filter">Xem tất cả</button>
                </div>
            `);
            $list.off('click.hubExcFilter', '.hub-btn-clear-exc-filter').on('click.hubExcFilter', '.hub-btn-clear-exc-filter', function (e) {
                e.preventDefault();
                self.reset_map_view();
            });
        }

        if (!exceptions || exceptions.length === 0) {
            $list.append(`
                <div class="text-center text-muted" style="padding: 35px 15px;">
                    <i class="fa fa-check-circle text-success" style="font-size: 28px; margin-bottom: 8px;"></i>
                    <p style="margin: 0; font-size: 13px;">${this.selectedShipment ? 'Lô hàng này chưa có sự cố vận tải nào đang mở.' : 'Không có sự cố hoặc cảnh báo ngoại lệ đang mở.'}</p>
                </div>
            `);
            return;
        }

        exceptions.forEach(exc => {
            let isCritical = exc.severity === 'Critical';
            let badgeClass = isCritical ? 'badge-danger' : 'badge-warning';
            let icon = isCritical ? '🔴' : '🟡';

            $list.append(`
                <div class="hub-exception-card ${isCritical ? 'critical' : 'warning'}">
                    <div class="exception-card-header">
                        <span class="exception-title">${icon} ${esc(exc.exception_type || 'Ngoại lệ Vận chuyển')}</span>
                        <span class="badge ${badgeClass}">${esc(exc.severity || 'Warning')}</span>
                    </div>
                    <div class="exception-card-body">
                        ${exc.shipment_tracking ? `<div><strong>Lô hàng:</strong> ${esc(exc.shipment_tracking)}</div>` : ''}
                        ${exc.trade_case ? `<div><strong>Hồ sơ:</strong> ${esc(exc.trade_case)}</div>` : ''}
                        ${exc.purchase_order ? `<div><strong>Đơn hàng:</strong> ${esc(exc.purchase_order)}</div>` : ''}
                        ${exc.old_eta && exc.new_eta ? `
                            <div class="exception-timeline-shift">
                                <span>ETA: ${esc(exc.old_eta)} ➔ <strong>${esc(exc.new_eta)}</strong></span>
                                <span class="badge-status badge-delayed">+${exc.delay_days || 0} ngày</span>
                            </div>
                        ` : ''}
                        <div style="margin-top: 6px; color: #475569;">${esc(exc.description || '')}</div>
                    </div>
                    <div class="exception-card-footer">
                        ${exc.purchase_order ? `
                            <a href="/app/purchase-order/${encodeURIComponent(exc.purchase_order)}" class="btn btn-xs btn-default">
                                <i class="fa fa-external-link"></i> Mở PO
                            </a>
                        ` : ''}
                        <button class="btn btn-xs btn-primary hub-btn-resolve-exc" data-name="${esc(exc.name)}">
                            Đánh dấu đã xử lý
                        </button>
                    </div>
                </div>
            `);
        });

        // Bind resolve exception
        $list.off('click.hubResolve', '.hub-btn-resolve-exc').on('click.hubResolve', '.hub-btn-resolve-exc', function () {
            const $btn = $(this);
            let excName = $btn.data('name');
            frappe.db.set_value('Shipment Exception', excName, 'status', 'Resolved').then(() => {
                frappe.show_alert({ message: __('Đã giải quyết ngoại lệ!'), indicator: 'green' });
                if (self.data && Array.isArray(self.data.active_exceptions)) {
                    self.data.active_exceptions = self.data.active_exceptions.filter(item => item.name !== excName);
                }
                const remaining = self.get_scoped_exceptions().length;
                self.$el('#hub-exception-count-badge').text(`${remaining} sự cố`);
                $btn.closest('.hub-exception-card').fadeOut(300, function () { $(this).remove(); });
            });
        });
    }

    // ---------------------------------------------------------
    // HỆ THỐNG ĐỒ HỌA ĐỊNH TUYẾN & BẢN ĐỒ QUẢN TRỊ CAO CẤP
    // ---------------------------------------------------------

    update_marine_overlay(method) {
        if (!this.map) return;
        const L = window.L || window.leaflet;
        if (!L) return;

        if (method === 'Ocean') {
            if (!this.mapLayers.seaOverlay) {
                this.mapLayers.seaOverlay = L.tileLayer('https://tiles.openseamap.org/seamark/{z}/{x}/{y}.png', {
                    attribution: 'Hải đồ &copy; <a href="http://www.openseamap.org">OpenSeaMap</a>',
                    maxZoom: 18,
                    opacity: 0.95
                });
            }
            if (!this.map.hasLayer(this.mapLayers.seaOverlay)) {
                this.mapLayers.seaOverlay.addTo(this.map);
            }
        } else {
            if (this.mapLayers.seaOverlay && this.map.hasLayer(this.mapLayers.seaOverlay)) {
                this.map.removeLayer(this.mapLayers.seaOverlay);
            }
        }
    }

    get_vehicle_svg(method) {
        if (method === 'Air') {
            return `
                <svg width="24" height="24" viewBox="0 0 24 24" fill="#007AFF" xmlns="http://www.w3.org/2000/svg">
                    <path d="M12 1.5C11.2 1.5 10.6 2.3 10.6 3.2V8.8L2.4 13.5C1.8 13.8 1.5 14.5 1.5 15.1C1.5 15.9 2.2 16.5 3 16.5H10.6V20.2L8.2 21.8C7.9 22 7.7 22.3 7.7 22.7C7.7 23.4 8.3 24 9 24H15C15.7 24 16.3 23.4 16.3 22.7C16.3 22.3 16.1 22 15.8 21.8L13.4 20.2V16.5H21C21.8 16.5 22.5 15.9 22.5 15.1C22.5 14.5 22.2 13.8 21.6 13.5L13.4 8.8V3.2C13.4 2.3 12.8 1.5 12 1.5Z" stroke="#0047AB" stroke-width="0.5"/>
                </svg>
            `;
        } else if (method === 'Ocean') {
            return `
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M12 1 C14.8 3.5 18 8 18 14 V20 C18 21.7 16.7 23 15 23 H9 C7.3 23 6 21.7 6 20 V14 C6 8 9.2 3.5 12 1 Z" fill="#0055B3" stroke="#003380" stroke-width="0.8"/>
                    <rect x="8" y="6.5" width="8" height="2.2" rx="0.4" fill="#38BDF8"/>
                    <rect x="8" y="9.7" width="8" height="2.2" rx="0.4" fill="#BAE6FD"/>
                    <rect x="8" y="12.9" width="8" height="2.2" rx="0.4" fill="#38BDF8"/>
                    <rect x="8" y="16.1" width="8" height="2.2" rx="0.4" fill="#BAE6FD"/>
                    <rect x="8.5" y="19.2" width="7" height="2.6" rx="0.5" fill="#FFFFFF"/>
                    <rect x="10.5" y="20" width="3" height="1" fill="#0055B3"/>
                </svg>
            `;
        } else {
            return `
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
            `;
        }
    }

    get_hub_icon_svg(hubType) {
        if (hubType === 'Ocean' || hubType === 'seaport' || hubType === 'port') {
            return `
                <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#0055B3" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
                    <circle cx="12" cy="5" r="3"/>
                    <line x1="12" y1="22" x2="12" y2="8"/>
                    <path d="M5 12H2a10 10 0 0 0 20 0h-3"/>
                </svg>
            `;
        } else {
            return `
                <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#007AFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.2-1.1.6L2.5 8l6.4 3.3L7 15l-3.3-1.1-1.2 1.3 4.2 3.8 3.8 4.2 1.3-1.2L10.7 18.7l3.7-1.9 3.3 6.4 1.2-1.2-.4-2.6Z"/>
                </svg>
            `;
        }
    }

    get_active_vehicle_mode(shipment, currentProgress) {
        if (!shipment) return 'Ocean';
        const sMethod = shipment.shipping_method || 'Ocean';
        const status = (shipment.status || '').toLowerCase();

        // 1. Giai đoạn hoàn tất hoặc nhập kho đích -> Xe tải (Truck / Road)
        if (['delivered', 'completed', 'received', 'closed', 'giao hàng thành công', 'giao hàng', 'nhập kho', 'chuẩn bị nhập kho'].some(st => status.includes(st))) {
            return 'Road';
        }

        // 2. Giai đoạn thông quan hải quan tại cảng/sân bay đến -> Xe tải (Truck / Road)
        if (['customs clearance', 'customs', 'thông quan', 'hải quan', 'chờ nhập kho'].some(st => status.includes(st))) {
            return 'Road';
        }

        // 3. Kiểm tra DCSA milestones (nếu có mốc hiện tại)
        if (shipment.transit_route && Array.isArray(shipment.transit_route)) {
            const currMs = shipment.transit_route.find(r => r.is_current == 1 || (r.activity && r.activity.includes('(Current Position)')));
            if (currMs) {
                const ms = (currMs.milestone || '').toUpperCase();
                if (['ARRIVED', 'DISCHARGED', 'GATE_OUT', 'DELIVERED'].includes(ms)) {
                    return 'Road';
                }
                if (['BOOKED', 'GATE_IN'].includes(ms)) {
                    return 'Road';
                }
            }
        }

        // 4. Kiểm tra theo Progress Thresholds của tuyến 3 chặng
        const curP = (typeof currentProgress === 'number') ? currentProgress : ((typeof shipment.progress === 'number') ? shipment.progress : 0.55);
        const thresholds = shipment.progress_thresholds || [0.0, 0.05, 0.95, 1.0];
        const p1 = (thresholds[1] !== undefined) ? thresholds[1] : 0.05;
        const p2 = (thresholds[2] !== undefined) ? thresholds[2] : 0.95;

        // Chặng 1 (First-mile Road từ kho nguồn ra cảng/sân bay)
        if (curP <= p1) {
            return 'Road';
        }
        // Chặng 3 (Last-mile Road từ cảng/sân bay về kho Cáp Kim Khánh Đà Nẵng)
        if (curP >= p2) {
            return 'Road';
        }

        // Chặng 2 (Main-haul quốc tế vượt biển / đường bay)
        return (sMethod === 'Air') ? 'Air' : 'Ocean';
    }

    calculateBearing(lat1, lon1, lat2, lon2) {
        const toRad = Math.PI / 180;
        const toDeg = 180 / Math.PI;
        const phi1 = lat1 * toRad;
        const phi2 = lat2 * toRad;
        let deltaLambda = (lon2 - lon1) * toRad;

        while (deltaLambda > Math.PI) deltaLambda -= 2 * Math.PI;
        while (deltaLambda < -Math.PI) deltaLambda += 2 * Math.PI;

        const y = Math.sin(deltaLambda) * Math.cos(phi2);
        const x = Math.cos(phi1) * Math.sin(phi2) - Math.sin(phi1) * Math.cos(phi2) * Math.cos(deltaLambda);
        const theta = Math.atan2(y, x);
        return (theta * toDeg + 360) % 360;
    }

    computePolylineMetrics(coords) {
        const cumulative = [0];
        let total = 0;
        if (!coords || coords.length <= 1) {
            return { cumulative: [0], total: 0 };
        }
        for (let i = 0; i < coords.length - 1; i++) {
            let [y1, x1] = coords[i];
            let [y2, x2] = coords[i + 1];
            let dx = x2 - x1;
            if (dx > 180) dx -= 360;
            if (dx < -180) dx += 360;
            let dy = y2 - y1;
            let cosLat = Math.cos(((y1 + y2) / 2) * Math.PI / 180);
            let dist = Math.hypot(dy, dx * cosLat);
            total += dist;
            cumulative.push(total);
        }
        return { cumulative, total };
    }

    interpolateAtProgress(coords, metrics, progress) {
        if (!coords || coords.length === 0) return { point: [0, 0], bearing: 0 };
        if (coords.length === 1) return { point: coords[0], bearing: 0 };

        const p = Math.max(0, Math.min(1, progress));
        if (metrics.total === 0) return { point: coords[0], bearing: 0 };

        const targetDist = p * metrics.total;

        let segmentIdx = 0;
        for (let i = 0; i < metrics.cumulative.length - 1; i++) {
            if (targetDist >= metrics.cumulative[i] && targetDist <= metrics.cumulative[i + 1]) {
                segmentIdx = i;
                break;
            }
        }
        if (segmentIdx >= coords.length - 1) {
            segmentIdx = coords.length - 2;
        }

        const segStartDist = metrics.cumulative[segmentIdx];
        const segLen = metrics.cumulative[segmentIdx + 1] - segStartDist;
        const t = (segLen === 0) ? 0 : Math.max(0, Math.min(1, (targetDist - segStartDist) / segLen));

        const p1 = coords[segmentIdx];
        const p2 = coords[segmentIdx + 1] || p1;

        let lat = p1[0] + t * (p2[0] - p1[0]);
        let lon1 = p1[1];
        let lon2 = p2[1];
        let dLon = lon2 - lon1;
        if (dLon > 180) dLon -= 360;
        if (dLon < -180) dLon += 360;
        let lon = lon1 + t * dLon;

        const bearing = this.calculateBearing(p1[0], p1[1], p2[0], p2[1]);
        return { point: [lat, lon], bearing };
    }

    perpendicularDistance(p, p1, p2) {
        let [lat, lon] = p;
        let [lat1, lon1] = p1;
        let [lat2, lon2] = p2;

        let dLon = lon2 - lon1;
        let dLat = lat2 - lat1;

        if (dLon > 180) dLon -= 360;
        if (dLon < -180) dLon += 360;

        let pLon = lon - lon1;
        let pLat = lat - lat1;
        if (pLon > 180) pLon -= 360;
        if (pLon < -180) pLon += 360;

        let lenSq = dLon * dLon + dLat * dLat;
        if (lenSq === 0) {
            return Math.hypot(pLon, pLat);
        }

        let t = Math.max(0, Math.min(1, (pLon * dLon + pLat * dLat) / lenSq));
        let projLon = t * dLon;
        let projLat = t * dLat;

        return Math.hypot(pLon - projLon, pLat - projLat);
    }

    douglasPeucker(points, tolerance = 0.002) {
        if (!points || !Array.isArray(points) || points.length <= 2) return points || [];

        let maxDist = 0;
        let maxIndex = 0;
        const end = points.length - 1;

        for (let i = 1; i < end; i++) {
            let dist = this.perpendicularDistance(points[i], points[0], points[end]);
            if (dist > maxDist) {
                maxDist = dist;
                maxIndex = i;
            }
        }

        if (maxDist > tolerance) {
            let left = this.douglasPeucker(points.slice(0, maxIndex + 1), tolerance);
            let right = this.douglasPeucker(points.slice(maxIndex), tolerance);
            return left.slice(0, left.length - 1).concat(right);
        } else {
            return [points[0], points[end]];
        }
    }

    animateVehicle(marker, coords, targetProgress, durationMs = 1500, mainMethod = 'Ocean') {
        const self = this;
        if (this.currentAnimationId) {
            cancelAnimationFrame(this.currentAnimationId);
            this.currentAnimationId = null;
        }

        if (!marker || !coords || coords.length === 0) return;

        const metrics = this.computePolylineMetrics(coords);
        const startProgress = (typeof marker._currentProgress === 'number') ? marker._currentProgress : 0;
        const clampedTarget = Math.max(0, Math.min(1, targetProgress));
        const startTime = performance.now();

        function frame(now) {
            const elapsed = now - startTime;
            const rawT = durationMs <= 0 ? 1 : Math.min(1, elapsed / durationMs);
            const easeT = 1 - Math.pow(1 - rawT, 3);
            const curP = startProgress + (clampedTarget - startProgress) * easeT;

            const { point, bearing } = self.interpolateAtProgress(coords, metrics, curP);
            marker.setLatLng(point);

            const iconEl = marker.getElement ? marker.getElement() : null;
            if (iconEl) {
                if (marker._shipment) {
                    const activeMode = self.get_active_vehicle_mode(marker._shipment, curP);
                    if (marker._lastActiveMode !== activeMode) {
                        marker._lastActiveMode = activeMode;
                        const svgWrap = iconEl.querySelector('.lw-vehicle-icon-svg');
                        if (svgWrap) {
                            svgWrap.innerHTML = self.get_vehicle_svg(activeMode);
                        }
                        const boxEl = iconEl.querySelector('.lw-vehicle-box');
                        if (boxEl) {
                            boxEl.style.borderColor = activeMode === 'Air' ? '#007AFF' : (activeMode === 'Ocean' ? '#0055B3' : '#EA580C');
                        }
                    }
                }

                const rotEl = iconEl.querySelector('.lw-vehicle-icon-svg') || iconEl.querySelector('svg');
                if (rotEl) {
                    rotEl.style.transform = `rotate(${bearing}deg)`;
                    rotEl.style.transformOrigin = 'center center';
                }
            }

            marker._currentProgress = curP;

            if (rawT < 1) {
                self.currentAnimationId = requestAnimationFrame(frame);
            } else {
                self.currentAnimationId = null;
            }
        }

        this.currentAnimationId = requestAnimationFrame(frame);
    }

    update_map_view(shipment) {
        if (!this.map) return;
        if (shipment) {
            this.render_single_shipment_map(shipment);
        } else {
            this.render_fleet_overview_map(this.data ? (this.data.shipments || []) : []);
        }
    }

    align_route_coords(coords, refLon = 150.0) {
        if (!coords || !Array.isArray(coords) || coords.length === 0) return coords;

        // Step 1: Ensure continuity across antimeridian
        let unwrapped = [];
        let prevLon = null;
        let cumShift = 0;
        for (let p of coords) {
            if (!Array.isArray(p) || p.length < 2 || typeof p[1] !== 'number') continue;
            let lat = p[0];
            let lon = p[1] + cumShift;
            if (prevLon !== null) {
                let delta = lon - prevLon;
                if (delta > 180) {
                    cumShift -= 360;
                    lon -= 360;
                } else if (delta < -180) {
                    cumShift += 360;
                    lon += 360;
                }
            }
            prevLon = lon;
            unwrapped.push([lat, lon]);
        }

        if (unwrapped.length === 0) return coords;

        // Step 2: Align route to Pacific frame centered at refLon
        let validLons = unwrapped.map(p => p[1]);
        let avgLon = validLons.reduce((a, b) => a + b, 0) / validLons.length;
        let bestShift = 0;
        let minDiff = Math.abs(avgLon - refLon);
        for (let k of [-2, -1, 1, 2]) {
            let diff = Math.abs((avgLon + k * 360) - refLon);
            if (diff < minDiff) {
                minDiff = diff;
                bestShift = k * 360;
            }
        }

        if (bestShift !== 0) {
            return unwrapped.map(p => [p[0], p[1] + bestShift]);
        }
        return unwrapped;
    }

    render_fleet_overview_map(allShipments) {
        if (!this.map) return;
        const L = window.L || window.leaflet;
        if (!L) return;

        const self = this;
        this.clear_map_layers();

        // 1. Title, Badge & Reset Button State
        this.$el('#hub-map-title').text('Bản đồ Giám sát Toàn cầu (Fleet Overview)');
        this.$el('#hub-map-reset-btn').addClass('active');

        // Filter active shipments according to user's selection A1
        let activeList = (allShipments || []).filter(s => s.status === 'In Transit' || s.status === 'Customs Clearance');
        if (activeList.length === 0) {
            activeList = (allShipments || []).filter(s => s.status !== 'Draft');
        }
        if (activeList.length === 0) {
            activeList = allShipments || [];
        }

        this.$el('#hub-selected-shipment-badge')
            .text(`Toàn cảnh: ${activeList.length} lô hàng đang hành trình`)
            .show();

        // Global Ocean context
        this.update_marine_overlay('Ocean');

        let allLayersToFit = [];

        // Known port coordinate dictionary fallback
        const PORT_COORDS = {
            'san francisco': [37.619, -122.375],
            'tan son nhat': [10.8188, 106.652],
            'oakland': [37.804, -122.271],
            'hai phong': [20.865, 106.683],
            'cat lai': [10.762, 106.792],
            'long beach': [33.754, -118.216],
            'los angeles': [33.743, -118.267],
            'shanghai': [31.230, 121.473],
            'singapore': [1.290, 103.851],
            'rotterdam': [51.924, 4.477],
            'busan': [35.179, 129.075],
            'tokyo': [35.676, 139.650]
        };

        function resolve_coords(portName) {
            if (!portName) return null;
            let p = portName.toLowerCase();
            for (let k in PORT_COORDS) {
                if (p.includes(k)) return PORT_COORDS[k];
            }
            return null;
        }

        activeList.forEach((s, idx) => {
            let sMethod = s.shipping_method || 'Ocean';
            let isAir = (sMethod === 'Air');
            let isRoad = (sMethod === 'Road');

            // 1. Resolve Route Coordinates
            let coords = [];
            if (s.full_route && Array.isArray(s.full_route) && s.full_route.length >= 2) {
                coords = s.full_route;
            } else if (s.route && Array.isArray(s.route) && s.route.length >= 2) {
                coords = s.route;
            } else if (s.legs && Array.isArray(s.legs) && s.legs.length > 0) {
                s.legs.forEach(leg => {
                    let pts = leg.coordinates_latlon || leg.coordinates || [];
                    if (pts.length > 0) coords = coords.concat(pts);
                });
            }

            // Fallback between known ports if coords still empty
            if (coords.length < 2) {
                let oC = resolve_coords(s.origin_port) || [31.23, 121.47];
                let dC = resolve_coords(s.destination_port) || [10.76, 106.79];
                let oLon = oC[1];
                let dLon = dC[1];
                if (oLon < 0 && dLon > 0 && Math.abs(oLon - dLon) > 180) {
                    oLon += 360;
                } else if (dLon < 0 && oLon > 0 && Math.abs(dLon - oLon) > 180) {
                    dLon += 360;
                }
                let midLat = (oC[0] + dC[0]) / 2 + (isAir ? 6.0 : -3.0);
                let midLon = (oLon + dLon) / 2;
                coords = [[oC[0], oLon], [midLat, midLon], [dC[0], dLon]];
            }

            // Align coordinates to unified Pacific frame (refLon = 150.0)
            coords = self.align_route_coords(coords, 150.0);

            // Simplify coordinates
            let simpCoords = self.douglasPeucker(coords, 0.003);
            if (!simpCoords || simpCoords.length < 2) simpCoords = coords;

            // Determine line styling (Render Multi-Leg Polylines if available)
            let hasMultiLegs = s.legs && Array.isArray(s.legs) && s.legs.length > 0;
            if (hasMultiLegs) {
                s.legs.forEach(leg => {
                    let legRaw = leg.coordinates_latlon || leg.coordinates || [];
                    if (legRaw.length >= 2) {
                        legRaw = self.align_route_coords(legRaw, 150.0);
                        let legSimp = self.douglasPeucker(legRaw, 0.003);
                        if (!legSimp || legSimp.length < 2) legSimp = legRaw;

                        let legMode = leg.mode || (leg.vehicle_type === 'Truck' ? 'Road' : sMethod);
                        let isLegRoad = (legMode === 'Road');
                        let isLegAir = (legMode === 'Air');
                        let legColor = isLegRoad ? '#FF9500' : (isLegAir ? '#0284c7' : '#0055B3');
                        if (s.is_delayed == 1 && !isLegRoad) legColor = '#DC2626';

                        let pLeg = L.polyline(legSimp, {
                            color: legColor,
                            weight: isLegRoad ? 3.0 : 3.8,
                            opacity: 0.85,
                            dashArray: (isLegAir || isLegRoad) ? '6, 8' : ''
                        }).addTo(self.map);

                        pLeg.bindTooltip(`<b>${s.name}</b> (${s.carrier || ''})<br>${leg.name || 'Hành trình'}<br><span style="color:#0071E3; font-weight:600;">👉 Nhấp để xem đơn này</span>`, { sticky: true });
                        pLeg.on('click', () => {
                            self.select_shipment(s.name);
                        });

                        self.mapLayers.routePolylines.push(pLeg);
                        allLayersToFit.push(pLeg);
                    }
                });
            } else {
                let lineColor = isRoad ? '#FF9500' : (isAir ? '#0284c7' : '#0055B3');
                if (s.is_delayed == 1) lineColor = '#DC2626';

                let polyline = L.polyline(simpCoords, {
                    color: lineColor,
                    weight: 3.5,
                    opacity: 0.82,
                    dashArray: (isAir || isRoad) ? '6, 8' : ''
                }).addTo(self.map);

                polyline.bindTooltip(`<b>${s.name}</b> (${s.carrier || ''})<br>${s.origin_port || 'Origin'} ➔ ${s.destination_port || 'Dest'}<br><span style="color:#0071E3; font-weight:600;">👉 Nhấp để xem đơn này</span>`, { sticky: true });
                polyline.on('click', () => {
                    self.select_shipment(s.name);
                });

                self.mapLayers.routePolylines.push(polyline);
                allLayersToFit.push(polyline);
            }

            // 2. Origin & Destination Micro-Markers
            let startPt = simpCoords[0];
            let endPt = simpCoords[simpCoords.length - 1];

            let originName = (s.origin && s.origin.name) || s.origin_port || s.name;
            let originDot = L.circleMarker(startPt, {
                radius: 5,
                color: '#16A34A',
                fillColor: '#FFFFFF',
                fillOpacity: 1,
                weight: 2
            }).addTo(self.map);
            originDot.bindTooltip(`Xuất phát (Kho nguồn): ${originName}`);
            originDot.on('click', () => { self.select_shipment(s.name); });
            self.mapLayers.markers.push(originDot);

            let destName = (s.destination && s.destination.name) || 'Kho bãi Logistics Cáp Kim Khánh Đà Nẵng';
            let destDot = L.circleMarker(endPt, {
                radius: 5,
                color: '#DC2626',
                fillColor: '#FFFFFF',
                fillOpacity: 1,
                weight: 2
            }).addTo(self.map);
            destDot.bindTooltip(`Đích đến: ${destName}`);
            destDot.on('click', () => { self.select_shipment(s.name); });
            self.mapLayers.markers.push(destDot);

            // 3. Vehicle Marker along route
            let progress = (typeof s.progress === 'number') ? s.progress : 0.55;
            let activeMode = self.get_active_vehicle_mode(s, progress);
            let metrics = self.computePolylineMetrics(simpCoords);
            let posData = self.interpolateAtProgress(simpCoords, metrics, progress);

            let vehBorder = (s.is_delayed == 1) ? '#DC2626' : (activeMode === 'Air' ? '#007AFF' : (activeMode === 'Ocean' ? '#0055B3' : '#EA580C'));
            let vehIcon = L.divIcon({
                className: 'custom-fleet-vehicle-icon',
                html: `
                    <div style="background: white; border-radius: 50%; width: 36px; height: 36px; display: flex; align-items: center; justify-content: center; box-shadow: 0 3px 8px rgba(0,0,0,0.3); border: 2.5px solid ${vehBorder}; cursor: pointer; transition: transform 0.2s;" title="${s.name} - ${s.carrier || ''}">
                        <div style="display: flex; align-items: center; justify-content: center; transform: rotate(${posData.bearing}deg); transform-origin: center center;">
                            ${self.get_vehicle_svg(activeMode)}
                        </div>
                    </div>
                `,
                iconSize: [36, 36],
                iconAnchor: [18, 18]
            });

            let vehMarker = L.marker(posData.point, { icon: vehIcon, zIndexOffset: 500 + idx * 10 }).addTo(self.map);
            let modeTitleVi = activeMode === 'Air' ? 'Hàng không (Máy bay ✈️)' : (activeMode === 'Ocean' ? 'Đường biển (Tàu hàng 🚢)' : 'Đường bộ (Xe tải 🚚)');
            vehMarker.bindTooltip(`
                <div style="font-size: 11.5px; line-height: 1.4;">
                    <strong style="color: #0071E3;">${s.name}</strong> (${s.carrier || ''})<br>
                    ${s.origin ? s.origin.name : (s.origin_port || 'Origin')} ➔ ${s.destination ? s.destination.name : 'Kho bãi Logistics Cáp Kim Khánh Đà Nẵng'}<br>
                    Phương tiện hiện tại: <b>${modeTitleVi}</b><br>
                    Trạng thái: <b>${s.status}</b><br>
                    <span style="color: #0071E3; font-weight: 600;">👉 Nhấp để xem hành trình chi tiết</span>
                </div>
            `, { direction: 'top', offset: [0, -12] });

            vehMarker.on('click', () => {
                self.select_shipment(s.name);
            });

            self.mapLayers.fleetVehicleMarkers.push(vehMarker);
            allLayersToFit.push(vehMarker);
        });

        // 4. Fit bounds
        if (allLayersToFit.length > 0) {
            try {
                let group = L.featureGroup(allLayersToFit);
                let bounds = group.getBounds();
                let z = self.map.getBoundsZoom(bounds, false, [50, 50]);
                self.map.setView(bounds.getCenter(), Math.min(Math.max(z, 2), 3));
            } catch (e) {
                self.map.setView([22.0, 150.0], 3);
            }
        } else {
            self.map.setView([22.0, 150.0], 3);
        }
    }

    render_single_shipment_map(shipment) {
        if (!this.map || !shipment) return;
        const L = window.L || window.leaflet;
        if (!L) return;

        // Clear existing route and markers
        this.clear_map_layers();

        // Update Title & Badge
        this.$el('#hub-map-title').text(`Hành trình Chi tiết: ${shipment.name}`);
        this.$el('#hub-map-reset-btn').removeClass('active');
        this.$el('#hub-selected-shipment-badge')
            .text(`Lô hàng: ${shipment.name} (${shipment.carrier || ''})`)
            .show();

        // 1. OpenSeaMap Marine Overlay Toggle
        const sMethod = shipment.shipping_method || 'Ocean';
        this.update_marine_overlay(sMethod);

        // 2. Extract Route Coordinates
        let fullRoute = [];
        if (shipment.full_route && Array.isArray(shipment.full_route) && shipment.full_route.length > 0) {
            fullRoute = shipment.full_route;
        } else if (shipment.route && Array.isArray(shipment.route) && shipment.route.length > 0) {
            fullRoute = shipment.route;
        } else if (shipment.legs && Array.isArray(shipment.legs) && shipment.legs.length > 0) {
            shipment.legs.forEach(leg => {
                let legPoints = leg.coordinates_latlon || leg.coordinates || [];
                if (legPoints.length > 0) fullRoute = fullRoute.concat(legPoints);
            });
        }

        // Fallback default coordinates if empty
        if (fullRoute.length === 0) {
            let lat = parseFloat(shipment.current_lat) || 20.0;
            let lon = parseFloat(shipment.current_lon) || 120.0;
            fullRoute = [
                [31.23, 121.47], // Shanghai / Origin
                [lat, lon],
                [10.77, 106.70]  // Cat Lai / Destination
            ];
        }

        fullRoute = this.align_route_coords(fullRoute, 150.0);

        // 3. Polyline Simplification
        let simplifiedCoords = this.douglasPeucker(fullRoute, 0.002);
        if (!simplifiedCoords || simplifiedCoords.length < 2) {
            simplifiedCoords = fullRoute;
        }

        // 4. Render Multi-Leg Polylines with Specific Modes & Colors
        let polylineLayers = [];
        if (shipment.legs && Array.isArray(shipment.legs) && shipment.legs.length > 0) {
            shipment.legs.forEach(leg => {
                let legRaw = leg.coordinates_latlon || leg.coordinates || [];
                if (legRaw.length >= 2) {
                    legRaw = this.align_route_coords(legRaw, 150.0);
                    let legSimp = this.douglasPeucker(legRaw, 0.002);
                    if (!legSimp || legSimp.length < 2) legSimp = legRaw;

                    let isRoad = (leg.mode === 'Road');
                    let isAir = (leg.mode === 'Air');
                    let legColor = isRoad ? '#FF9500' : (isAir ? '#0284c7' : '#0055B3');
                    let legDash = isRoad ? '6, 8' : (isAir ? '6, 8' : '');
                    let legWeight = isRoad ? 3.5 : 4.0;

                    let pLayer = L.polyline(legSimp, {
                        color: legColor,
                        weight: legWeight,
                        opacity: 0.9,
                        dashArray: legDash
                    }).addTo(this.map);
                    polylineLayers.push(pLayer);
                    this.mapLayers.routePolylines.push(pLayer);
                }
            });
        }

        // Fallback single polyline if no legs rendered
        if (polylineLayers.length === 0) {
            let isAir = (sMethod === 'Air');
            let isRoad = (sMethod === 'Road');
            let singleLine = L.polyline(simplifiedCoords, {
                color: isRoad ? '#FF9500' : (isAir ? '#0284c7' : '#0055B3'),
                weight: 4.0,
                opacity: 0.9,
                dashArray: (isAir || isRoad) ? '6, 8' : ''
            }).addTo(this.map);
            polylineLayers.push(singleLine);
            this.mapLayers.routePolylines.push(singleLine);
        }

        // 5. Origin Marker (Kho/Nhà máy Xuất - O)
        let originCoord = simplifiedCoords[0];
        let originName = (shipment.origin && shipment.origin.name) || shipment.origin_port || 'Kho/Nhà máy xuất phát';
        let originIcon = L.divIcon({
            className: 'hub-origin-marker-icon',
            html: `<div style="background: #16a34a; color: white; border-radius: 50%; width: 26px; height: 26px; display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 800; border: 2.5px solid white; box-shadow: 0 2px 6px rgba(0,0,0,0.3); cursor: pointer;" title="Điểm xuất phát (Kho nguồn - Điểm O)">O</div>`,
            iconSize: [26, 26],
            iconAnchor: [13, 13]
        });
        let originMarker = L.marker(originCoord, { icon: originIcon }).addTo(this.map);
        let dispOriginLon = ((originCoord[1] + 180) % 360 + 360) % 360 - 180;
        originMarker.bindPopup(`<b>Điểm xuất phát (Kho nguồn):</b><br>${originName}<br><small>Toạ độ: ${originCoord[0].toFixed(4)}, ${dispOriginLon.toFixed(4)}</small>`);
        this.mapLayers.markers.push(originMarker);

        // 6. Destination Marker (Kho Đích Cáp Kim Khánh Đà Nẵng - D)
        let destCoord = simplifiedCoords[simplifiedCoords.length - 1];
        let destName = (shipment.destination && shipment.destination.name) || 'Kho bãi Logistics Cáp Kim Khánh Đà Nẵng (Gần ĐH Bách Khoa)';
        let destIcon = L.divIcon({
            className: 'hub-dest-marker-icon',
            html: `<div style="background: #dc2626; color: white; border-radius: 50%; width: 26px; height: 26px; display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 800; border: 2.5px solid white; box-shadow: 0 2px 6px rgba(0,0,0,0.3); cursor: pointer;" title="Điểm đích đến (Kho Cáp Kim Khánh Đà Nẵng - Điểm D)">D</div>`,
            iconSize: [26, 26],
            iconAnchor: [13, 13]
        });
        let destMarker = L.marker(destCoord, { icon: destIcon }).addTo(this.map);
        let dispDestLon = ((destCoord[1] + 180) % 360 + 360) % 360 - 180;
        destMarker.bindPopup(`<b>Điểm đích đến (Kho nhận hàng):</b><br>${destName}<br><small>Toạ độ: ${destCoord[0].toFixed(4)}, ${dispDestLon.toFixed(4)}</small>`);
        this.mapLayers.markers.push(destMarker);

        // 7. Departure Hub & Arrival Hub Markers (⚓ / 🛫)
        if (shipment.legs && shipment.legs.length >= 2) {
            let leg1 = shipment.legs[0];
            let leg2 = shipment.legs[1];
            let dhCoords = (leg1.coordinates_latlon && leg1.coordinates_latlon.length > 0) ? leg1.coordinates_latlon[leg1.coordinates_latlon.length - 1] : null;
            let ahCoords = (leg2.coordinates_latlon && leg2.coordinates_latlon.length > 0) ? leg2.coordinates_latlon[leg2.coordinates_latlon.length - 1] : null;

            if (dhCoords) {
                let dhIcon = L.divIcon({
                    className: 'hub-dep-port-icon',
                    html: `<div style="background: white; border-radius: 50%; width: 28px; height: 28px; display: flex; align-items: center; justify-content: center; border: 2.5px solid #0055B3; box-shadow: 0 2px 5px rgba(0,0,0,0.25); cursor: pointer;" title="Cảng/Sân bay xuất phát">
                        ${this.get_hub_icon_svg(sMethod)}
                    </div>`,
                    iconSize: [28, 28],
                    iconAnchor: [14, 14]
                });
                let dhMarker = L.marker(dhCoords, { icon: dhIcon }).addTo(this.map);
                dhMarker.bindPopup(`<b>Trạm trung chuyển xuất:</b><br>${shipment.origin_port || 'Cảng/Sân bay xuất'}`);
                this.mapLayers.markers.push(dhMarker);
            }

            if (ahCoords) {
                let ahIcon = L.divIcon({
                    className: 'hub-arr-port-icon',
                    html: `<div style="background: white; border-radius: 50%; width: 28px; height: 28px; display: flex; align-items: center; justify-content: center; border: 2.5px solid #0055B3; box-shadow: 0 2px 5px rgba(0,0,0,0.25); cursor: pointer;" title="Cảng/Sân bay đến">
                        ${this.get_hub_icon_svg(sMethod)}
                    </div>`,
                    iconSize: [28, 28],
                    iconAnchor: [14, 14]
                });
                let ahMarker = L.marker(ahCoords, { icon: ahIcon }).addTo(this.map);
                ahMarker.bindPopup(`<b>Trạm trung chuyển đến:</b><br>${shipment.destination_port || 'Cảng/Sân bay đến'}`);
                this.mapLayers.markers.push(ahMarker);
            }
        }

        // 8. Vehicle Marker with SVG AIS Silhouettes & Bearing Tangent
        let targetProgress = (typeof shipment.progress === 'number') ? shipment.progress : 0.55;
        let activeMode = this.get_active_vehicle_mode(shipment, targetProgress);
        let routeMetrics = this.computePolylineMetrics(simplifiedCoords);
        let startPosData = this.interpolateAtProgress(simplifiedCoords, routeMetrics, 0);

        let vehicleBorderColor = activeMode === 'Air' ? '#007AFF' : (activeMode === 'Ocean' ? '#0055B3' : '#EA580C');
        let vehicleIcon = L.divIcon({
            className: 'custom-vehicle-icon-hub',
            html: `
                <div class="lw-vehicle-box" style="background: white; border-radius: 50%; width: 40px; height: 40px; display: flex; align-items: center; justify-content: center; box-shadow: 0 3px 10px rgba(0,0,0,0.3); border: 2.8px solid ${vehicleBorderColor};">
                    <div class="lw-vehicle-icon-svg" style="display: flex; align-items: center; justify-content: center; transform: rotate(${startPosData.bearing}deg); transform-origin: center center;">
                        ${this.get_vehicle_svg(activeMode)}
                    </div>
                </div>
            `,
            iconSize: [40, 40],
            iconAnchor: [20, 20]
        });

        this.mapLayers.vehicleMarker = L.marker(startPosData.point, { icon: vehicleIcon, zIndexOffset: 1000 }).addTo(this.map);
        this.mapLayers.vehicleMarker._currentProgress = 0;
        this.mapLayers.vehicleMarker._shipment = shipment;
        this.mapLayers.vehicleMarker._lastActiveMode = activeMode;

        let delayBadge = (shipment.delay_days > 0)
            ? `<div style="color: #dc2626; font-weight: 700; margin-top: 4px;">⚠️ Lệch ETA: +${shipment.delay_days} ngày</div>`
            : `<div style="color: #16a34a; font-weight: 600; margin-top: 4px;">✅ Hành trình đúng tiến độ</div>`;

        let modeTitleVi = activeMode === 'Air' ? 'Hàng không (Máy bay ✈️)' : (activeMode === 'Ocean' ? 'Đường biển (Tàu hàng 🚢)' : 'Đường bộ (Xe tải 🚚)');
        this.mapLayers.vehicleMarker.bindPopup(`
            <div style="font-size: 12px; min-width: 190px; line-height: 1.5;">
                <div style="font-weight: 700; color: #0284c7; font-size: 13px; border-bottom: 1px solid #e2e8f0; padding-bottom: 3px; margin-bottom: 4px;">
                    ${shipment.name}
                </div>
                <div><b>Phương tiện hiện tại:</b> ${modeTitleVi}</div>
                <div><b>Đơn vị vận chuyển:</b> ${shipment.carrier || ''} (${shipment.vessel_name || shipment.flight_number || 'Vận tải đa phương thức'})</div>
                <div><b>Mã Container:</b> ${shipment.container_id || 'N/A'}</div>
                <div><b>Trạng thái:</b> ${shipment.status}</div>
                <div><b>Lộ trình:</b> ${shipment.origin ? shipment.origin.name : (shipment.origin_port || 'Origin')} ➔ ${shipment.destination ? shipment.destination.name : 'Kho bãi Logistics Cáp Kim Khánh Đà Nẵng'}</div>
                ${delayBadge}
            </div>
        `);

        // Trigger Smooth Animation to current progress
        this.animateVehicle(this.mapLayers.vehicleMarker, simplifiedCoords, targetProgress, 1600);

        // 9. Fit Map Bounds
        try {
            let group = L.featureGroup(polylineLayers);
            let bounds = group.getBounds();
            let z = this.map.getBoundsZoom(bounds, false, [45, 45]);
            this.map.setView(bounds.getCenter(), Math.min(Math.max(z, 2), 7));
        } catch (e) {
            this.map.setView(startPosData.point, 4);
        }
    }

    clear_map_layers() {
        if (!this.map) return;
        if (this.currentAnimationId) {
            cancelAnimationFrame(this.currentAnimationId);
            this.currentAnimationId = null;
        }

        this.mapLayers.routePolylines.forEach(p => {
            try { this.map.removeLayer(p); } catch (e) { }
        });
        this.mapLayers.routePolylines = [];

        this.mapLayers.markers.forEach(m => {
            try { this.map.removeLayer(m); } catch (e) { }
        });
        this.mapLayers.markers = [];

        if (this.mapLayers.vehicleMarker) {
            try { this.map.removeLayer(this.mapLayers.vehicleMarker); } catch (e) { }
            this.mapLayers.vehicleMarker = null;
        }

        if (this.mapLayers.fleetVehicleMarkers) {
            this.mapLayers.fleetVehicleMarkers.forEach(m => {
                try { this.map.removeLayer(m); } catch (e) { }
            });
            this.mapLayers.fleetVehicleMarkers = [];
        }
    }

    reset_map_view() {
        this.selectedShipment = null;
        this.$el('#hub-shipments-tbody tr').removeClass('selected');
        this.render_stepper(null);
        this.render_exceptions(this.get_scoped_exceptions());
        this.render_fleet_overview_map(this.data ? (this.data.shipments || []) : []);
    }

    sync_now(shipmentName) {
        const self = this;
        let $btn = this.$el('#hub-btn-sync-now');
        $btn.prop('disabled', true).html('<i class="fa fa-spinner fa-spin"></i> Đang đồng bộ...');

        frappe.call({
            method: 'logistics_wizard.api.sync_shipment_now',
            args: { shipment: shipmentName },
            callback: function (r) {
                $btn.prop('disabled', false).html('<i class="fa fa-cloud-download"></i> Đồng bộ tức thì (Sync Now)');
                if (r && r.message && r.message.success !== false) {
                    frappe.show_alert({
                        message: __('Đồng bộ hành trình thành công!'),
                        indicator: 'green'
                    });
                    self.refresh(shipmentName);
                } else {
                    frappe.msgprint({
                        title: __('Đồng bộ hoàn tất'),
                        message: r.message ? r.message.message : __('Đã kiểm tra dữ liệu hành trình mới nhất.'),
                        indicator: 'blue'
                    });
                    self.refresh(shipmentName);
                }
            },
            error: function () {
                $btn.prop('disabled', false).html('<i class="fa fa-cloud-download"></i> Đồng bộ tức thì (Sync Now)');
                frappe.show_alert({
                    message: __('Lỗi kết nối khi đồng bộ!'),
                    indicator: 'red'
                });
            }
        });
    }

    async open_ai_tracking_risk_dialog(shipmentName, triggerEl) {
        const self = this;
        const esc = frappe.utils.escape_html;
        if (!window.LogisticsAIModalManager && typeof frappe !== 'undefined' && frappe.require) {
            await frappe.require('business_ai.bundle.js');
        }
        return window.LogisticsAIModalManager.runOrReopen({
            key: `tracking_risk:${shipmentName}`,
            title: __('AI Control Tower — Phân tích Rủi ro & DEM/DET ({0})', [shipmentName]),
            shortTitle: `Tracking ${shipmentName}`,
            size: 'large',
            headerBadge: 'Vận tải & DEM/DET',
            subtitle: shipmentName,
            loadingMessage: __('Đang phân tích rủi ro vận đơn & DEM/DET...'),
            triggerEl,
            triggerResolver: () => self.$el(`.hub-btn-ai-tracking-risk[data-name="${shipmentName}"]`),
            fields: [
                { fieldname: 'ai_body', fieldtype: 'HTML' },
                {
                    fieldname: 'partner_message_draft',
                    fieldtype: 'Small Text',
                    label: __('Tin nhắn nháp gửi hãng tàu / Forwarder (kiểm tra trước khi gửi)')
                }
            ],
            primaryActionLabel: __('Sao chép tin nhắn nháp'),
            primaryAction(values) {
                const draft = ((values && values.partner_message_draft) || '').trim();
                if (!draft) {
                    frappe.msgprint(__('Chưa có nội dung tin nhắn nháp để sao chép.'));
                    return;
                }
                if (frappe.utils && frappe.utils.copy_to_clipboard) {
                    frappe.utils.copy_to_clipboard(draft);
                } else if (navigator.clipboard) {
                    navigator.clipboard.writeText(draft);
                }
                frappe.show_alert({ message: __('Đã sao chép tin nhắn nháp.'), indicator: 'green' });
            },
            onBeforeFetch(dialog) {
                if (dialog && typeof dialog.set_value === 'function') {
                    dialog.set_value('partner_message_draft', '');
                }
            },
            fetchFn: async () => {
                const r = await frappe.call({
                    method: 'logistics_wizard.predictive_guardian.analyze_shipment_risk_ai',
                    args: { shipment_name: shipmentName }
                });
                const res = r && r.message;
                if (!res || res.ok === false) {
                    throw new Error((res && res.error) || 'Không thể phân tích rủi ro cho vận đơn này.');
                }
                return res;
            },
            renderFn: (dialog, $wrap, res) => {
                const pred = res.predictive_delay || {};
                const guard = res.free_time_guardian || {};
                const actions = res.recommended_actions || [];
                if (typeof dialog.set_value === 'function') {
                    dialog.set_value('partner_message_draft', res.partner_message_draft || '');
                }
                const mapRoleDept = (role) => {
                    const r = String(role || '').toLowerCase();
                    if (r.includes('kho') || r.includes('warehouse')) return 'Warehouse';
                    if (r.includes('hải quan') || r.includes('customs')) return 'Customs';
                    if (r.includes('kế toán') || r.includes('accounting')) return 'Accounting';
                    if (r.includes('mua') || r.includes('procurement') || r.includes('purchasing')) return 'Procurement';
                    if (r.includes('quản lý') || r.includes('management')) return 'Management';
                    return 'Logistics';
                };
                const actionsHtml = actions.length
                    ? `<div style="margin-top:10px;">
                        <strong>Đầu việc phối hợp đề xuất (chưa tự động tạo):</strong>
                        <ul style="margin:6px 0 0 0;padding:0;list-style:none;">${actions.map((a, idx) =>
                            `<li style="margin-bottom:6px;display:flex;justify-content:space-between;align-items:flex-start;gap:8px;padding:6px 8px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:6px;">
                                <div><b>[${esc(a.urgency || 'Medium')}] ${esc(a.owner_role || '')}:</b> ${esc(a.title || '')}` +
                                (a.rationale ? ` — <span style="color:#475569;">${esc(a.rationale)}</span>` : '') +
                                `</div>
                                <button type="button" class="btn btn-xs btn-default lw-trk-create-action" data-idx="${idx}" style="white-space:nowrap;"><i class="fa fa-plus-square-o"></i> Soạn việc</button>
                            </li>`
                        ).join('')}</ul>
                       </div>`
                    : '';
                const toolbarHtml = `<div style="margin-top:10px;display:flex;justify-content:flex-end;gap:8px;flex-wrap:wrap;">
                    <button type="button" class="btn btn-xs btn-default lw-trk-create-exc"><i class="fa fa-exclamation-triangle"></i> Tạo cảnh báo DEM/DET (Nháp)</button>
                    ${res.partner_message_draft ? '<button type="button" class="btn btn-xs btn-default lw-trk-mailto"><i class="fa fa-envelope-o"></i> Mở Email nháp</button>' : ''}
                </div>`;
                const bannerColor = guard.at_risk ? '#991b1b' : (pred.risk_level === 'High' ? '#92400e' : '#0f766e');
                const bannerBg = guard.at_risk ? '#fef2f2' : (pred.risk_level === 'High' ? '#fffbeb' : '#f0fdfa');
                $wrap.html(`
                    <div class="m46-ai-modal-head">
                        <div><span class="m46-ai-badge">Vận tải &amp; DEM/DET</span> <strong style="margin-left:6px;">${esc(shipmentName)}</strong></div>
                        <span class="tc-badge-soft">Control Tower AI</span>
                    </div>
                    <div style="padding:10px 12px;border-radius:6px;background:${bannerBg};border:1px solid #cbd5e1;color:${bannerColor};margin-bottom:10px;">
                        <div><b>Dự báo trễ:</b> ${pred.predicted_delay_days ?? 0} ngày (${esc(pred.risk_level || 'Low')}) &bull; <b>DEM/DET:</b> ${esc(guard.message || '')}</div>
                    </div>
                    <div style="font-size:13px;line-height:1.55;color:#1e293b;">${res.analysis_html || ''}</div>
                    ${actionsHtml}${toolbarHtml}
                `);
                const caseId = res.trade_case || '';
                $wrap.find('.lw-trk-create-action').off('click').on('click', async function () {
                    const act = actions[Number($(this).attr('data-idx'))];
                    if (!act) return;
                    await frappe.require('exception_operations.bundle.js');
                    window.LogisticsExceptionUI.newAction(caseId, null, {
                        action_title: act.title || '',
                        department: mapRoleDept(act.owner_role),
                        priority: ['Low', 'Medium', 'High', 'Urgent'].includes(act.urgency) ? act.urgency : 'Medium',
                        notes: act.rationale || ''
                    });
                });
                $wrap.find('.lw-trk-create-exc').off('click').on('click', function () {
                    frappe.new_doc('Shipment Exception', {
                        trade_case: caseId || undefined,
                        shipment_tracking: shipmentName,
                        exception_type: 'Delay',
                        severity: (guard.at_risk || pred.risk_level === 'High') ? 'High' : 'Warning',
                        title: `Cảnh báo rủi ro hành trình / DEM-DET (${shipmentName})`.slice(0, 140),
                        description: `${pred.predicted_delay_days ?? 0} ngày (${pred.risk_level || 'Low'}) — ${guard.message || ''}`
                    });
                });
                $wrap.find('.lw-trk-mailto').off('click').on('click', function () {
                    const draft = (dialog.get_value('partner_message_draft') || res.partner_message_draft || '').trim();
                    const subj = encodeURIComponent(`[DEM/DET & Schedule Follow-up] ${shipmentName}`);
                    const body = encodeURIComponent(draft);
                    window.open(`mailto:?subject=${subj}&body=${body}`, '_blank');
                });
            }
        });
    }
}

class EmbeddedTradeCostDashboardController {
    constructor(wrapper) {
        this.wrapper = wrapper;
        this.currentCaseId = '';
        this.currentRule = null;
        this.currentCaseType = 'all';
        this.caseData = this.get_mock_cases_data();
    }

    ensure_init() {
        if (this._initialized) return;
        this._initialized = true;
        this.bind_events();
    }

    init() {
        this.ensure_init();
        if (!this.unifiedHub) {
            this.load_data('');
        }
    }

    get_mock_cases_data() {
        return {
            'IMP-2026-001': {
                case_id: 'IMP-2026-001',
                party: 'ABC Electronics Co., Ltd',
                case_type: 'import',
                po_value: 125000,
                estimated_cost: 16800,
                actual_cost: 18350,
                variance_amount: 1550,
                variance_pct: 9.2,
                status: 'Đang Đối Soát',
                status_class: 'badge-in-transit',
                lcv_id: 'LCV-2026-0004',
                cost_items: [
                    { type: 'Cước vận chuyển biển (Ocean Freight)', supplier: 'Maersk Line Vietnam', inv_no: 'INV-MAE-8821', est: 8500, act: 9200, status: 'Đã Đối Soát' },
                    { type: 'Bảo hiểm hàng hóa (Cargo Insurance)', supplier: 'Bao Viet Insurance', inv_no: 'BV-2026-091', est: 600, act: 650, status: 'Đã Đối Soát' },
                    { type: 'Thuế nhập khẩu (Customs Import Duty)', supplier: 'Chi cục Hải Quan Cảng SG KV4', inv_no: 'HQ-77218-TK', est: 3200, act: 3200, status: 'Đã Đối Soát' },
                    { type: 'Thuế GTGT hàng nhập khẩu (Import VAT)', supplier: 'Chi cục Hải Quan Cảng SG KV4', inv_no: 'HQ-77218-VAT', est: 1500, act: 1500, status: 'Đã Đối Soát' },
                    { type: 'Phí THC & phụ phí cảng (Port Surcharges)', supplier: 'Tân Cảng Sài Gòn (SNP)', inv_no: 'SNP-2026-112', est: 850, act: 950, status: 'Đang Đối Soát' },
                    { type: 'Nâng hạ & lưu kho (Handling & Storage)', supplier: 'Cảng Cát Lái ICD', inv_no: 'ICD-44120', est: 400, act: 580, status: 'Đang Đối Soát' },
                    { type: 'Lưu bãi container (Demurrage/Detention)', supplier: 'Maersk Line Vietnam', inv_no: 'DEM-8821-02', est: 0, act: 320, status: 'Cần Rà Soát' },
                    { type: 'Vận chuyển nội địa (Trucking)', supplier: 'Huu Toan Logistics', inv_no: 'HT-9901-TRK', est: 950, act: 1100, status: 'Đang Đối Soát' },
                    { type: 'Phí dịch vụ hải quan (Customs Brokerage)', supplier: 'Schenker Vietnam', inv_no: 'DB-8812-FEE', est: 500, act: 500, status: 'Đã Đối Soát' },
                    { type: 'Kiểm tra chất lượng (Inspection)', supplier: 'Quatest 3', inv_no: 'QT3-11029', est: 300, act: 350, status: 'Đã Đối Soát' },
                    { type: 'Chi phí phụ khác (Other Contingency)', supplier: 'Nội bộ công ty', inv_no: 'INT-EXP-01', est: 0, act: 0, status: 'Chờ Hóa Đơn' }
                ],
                items_to_allocate: [
                    { item_code: 'CPU-INTEL-I9', name: 'Intel Core i9-14900K Processor', qty: 200, unit_price: 350, weight: 0.15, volume: 0.0004 },
                    { item_code: 'RAM-DDR5-32G', name: 'Corsair Vengeance 32GB DDR5 RAM', qty: 500, unit_price: 70, weight: 0.08, volume: 0.0002 },
                    { item_code: 'SSD-NVME-2TB', name: 'Samsung 990 Pro 2TB NVMe SSD', qty: 200, unit_price: 100, weight: 0.06, volume: 0.00015 }
                ],
                audit_checks: [
                    { title: 'Trùng Lặp Hóa Đơn (Duplicate Check)', status: 'Hợp lệ', status_class: 'delay-tag-ontime', border: '#10b981', desc: 'Không phát hiện hóa đơn trùng lặp số chứng từ hoặc nhà cung cấp.' },
                    { title: 'Chi Phí Trọng Yếu (Missing Cost Check)', status: 'Cần rà soát', status_class: 'delay-tag-positive', border: '#d97706', desc: 'Chưa nhận hóa đơn nâng hạ cảng đích (Port Handling D/O). Cần liên hệ đại lý hãng tàu trước ngày 14/10.' },
                    { title: 'Gán Đúng Vụ Việc (Association Check)', status: 'Khớp 100%', status_class: 'delay-tag-ontime', border: '#10b981', desc: 'Tất cả 6 hóa đơn dịch vụ đều tham chiếu chính xác số PO-2026-0042 và Trade Case IMP-2026-001.' }
                ]
            },
            'EXP-2026-002': {
                case_id: 'EXP-2026-002',
                party: 'Global Coffee Exporter JSC',
                case_type: 'export',
                po_value: 65000,
                estimated_cost: 3800,
                actual_cost: 4200,
                variance_amount: 400,
                variance_pct: 10.5,
                status: 'Sẵn Sàng Xuất Khẩu',
                status_class: 'badge-delivered',
                lcv_id: 'LCV-2026-EXP-01',
                export_revenue: 65000,
                export_cogs: 45000,
                export_logistics: 4200,
                cost_items: [
                    { type: 'Cước vận chuyển biển xuất (Ocean Freight Export)', supplier: 'ONE Ocean Network Express', inv_no: 'ONE-EX-3312', est: 2200, act: 2450, status: 'Đã Đối Soát' },
                    { type: 'Bảo hiểm hàng hóa (Marine Cargo Insurance)', supplier: 'Bao Minh Insurance', inv_no: 'BM-2026-339', est: 250, act: 270, status: 'Đã Đối Soát' },
                    { type: 'Thuế xuất khẩu (Export Duty)', supplier: 'Hải Quan Cảng Quy Nhơn', inv_no: 'HQ-EXP-0081', est: 0, act: 0, status: 'Miễn Thuế' },
                    { type: 'Phí THC cảng bốc (Port Handling Surcharge)', supplier: 'Cảng Quốc Tế Quy Nhơn', inv_no: 'QN-THC-881', est: 350, act: 380, status: 'Đã Đối Soát' },
                    { type: 'Hun trùng & Kiểm dịch (Fumigation & Phytosanitary)', supplier: 'VFC Fumigation Co.', inv_no: 'VFC-2026-77', est: 180, act: 180, status: 'Đã Đối Soát' },
                    { type: 'Làm thủ tục C/O Form ICO (Certificate of Origin)', supplier: 'VCCI Chi nhánh Đà Nẵng', inv_no: 'VCCI-CO-102', est: 70, act: 70, status: 'Đã Đối Soát' },
                    { type: 'Kéo vỏ & vận chuyển nội địa (Trucking)', supplier: 'Binh Dinh Express Logistics', inv_no: 'BD-TRK-551', est: 500, act: 580, status: 'Đã Đối Soát' },
                    { type: 'Phí môi giới hải quan (Brokerage Fee)', supplier: 'Transimex Logistics', inv_no: 'TMX-2026-44', est: 150, act: 170, status: 'Đã Đối Soát' },
                    { type: 'Chi phí phụ khác (Contingency)', supplier: 'Nội bộ', inv_no: 'INT-EXP-02', est: 100, act: 100, status: 'Đã Đối Soát' }
                ],
                items_to_allocate: [
                    { item_code: 'COFFEE-ROBUSTA-G1', name: 'Robusta Green Coffee Beans Grade 1', qty: 20000, unit_price: 2.25, weight: 1.0, volume: 0.0015 },
                    { item_code: 'COFFEE-ARABICA-S18', name: 'Arabica Roasted Coffee Screen 18', qty: 5000, unit_price: 4.00, weight: 1.0, volume: 0.0018 }
                ],
                audit_checks: [
                    { title: 'Trùng Lặp Hóa Đơn (Duplicate Check)', status: 'Hợp lệ', status_class: 'delay-tag-ontime', border: '#10b981', desc: 'Không có chứng từ trùng lặp đối tác xuất khẩu.' },
                    { title: 'Chi Phí Trọng Yếu (Missing Cost Check)', status: 'Đầy đủ', status_class: 'delay-tag-ontime', border: '#10b981', desc: 'Đã nhận đủ chứng từ hun trùng, C/O và bill of lading.' },
                    { title: 'Gán Đúng Vụ Việc (Association Check)', status: 'Khớp 100%', status_class: 'delay-tag-ontime', border: '#10b981', desc: 'Hóa đơn ONE và VFC tham chiếu chính xác Sales Order SO-2026-009.' }
                ]
            },
            'IMP-2026-003': {
                case_id: 'IMP-2026-003',
                party: 'Pacific Seafood Import Co.',
                case_type: 'import',
                po_value: 84000,
                estimated_cost: 11200,
                actual_cost: 11050,
                variance_amount: -150,
                variance_pct: -1.3,
                status: 'Đã Hoàn Tất',
                status_class: 'badge-delivered',
                lcv_id: 'LCV-2026-0002',
                cost_items: [
                    { type: 'Cước vận chuyển hàng đông lạnh (Reefer Freight)', supplier: 'Hapag-Lloyd Vietnam', inv_no: 'HL-RF-9021', est: 6800, act: 6700, status: 'Đã Đối Soát' },
                    { type: 'Bảo hiểm hàng hóa (Reefer Cargo Insurance)', supplier: 'PVI Insurance', inv_no: 'PVI-RF-122', est: 450, act: 450, status: 'Đã Đối Soát' },
                    { type: 'Thuế nhập khẩu (Customs Import Duty)', supplier: 'Chi cục Hải Quan Cảng Hải Phòng', inv_no: 'HQ-HP-3312', est: 1800, act: 1800, status: 'Đã Đối Soát' },
                    { type: 'Kiểm dịch thủy sản (Fisheries Quarantine)', supplier: 'Chi cục Thú Y Vùng 2', inv_no: 'KD-HP-0091', est: 350, act: 350, status: 'Đã Đối Soát' },
                    { type: 'Cắm điện container lạnh (Reefer Monitoring)', supplier: 'Cảng Quốc Tế Lạch Huyện', inv_no: 'LH-REEFER-11', est: 500, act: 450, status: 'Đã Đối Soát' },
                    { type: 'Vận chuyển xe lạnh nội địa (Reefer Trucking)', supplier: 'Vinalines Cold Chain', inv_no: 'VNL-COLD-88', est: 1300, act: 1300, status: 'Đã Đối Soát' }
                ],
                items_to_allocate: [
                    { item_code: 'SEAFOOD-SALMON-NOR', name: 'Fresh Norwegian Salmon Fillet', qty: 4000, unit_price: 15.00, weight: 1.0, volume: 0.0016 },
                    { item_code: 'SEAFOOD-COD-ATL', name: 'Atlantic Cod Fillet Frozen', qty: 2000, unit_price: 12.00, weight: 1.0, volume: 0.0015 }
                ],
                audit_checks: [
                    { title: 'Trùng Lặp Hóa Đơn (Duplicate Check)', status: 'Hợp lệ', status_class: 'delay-tag-ontime', border: '#10b981', desc: 'Không phát hiện trùng số hóa đơn.' },
                    { title: 'Chi Phí Trọng Yếu (Missing Cost Check)', status: 'Đầy đủ', status_class: 'delay-tag-ontime', border: '#10b981', desc: 'Đầy đủ phí cắm điện kho lạnh và kiểm dịch thú y.' },
                    { title: 'Gán Đúng Vụ Việc (Association Check)', status: 'Khớp 100%', status_class: 'delay-tag-ontime', border: '#10b981', desc: 'Chứng từ Lạch Huyện khớp 100% hồ sơ hải quan.' }
                ]
            }
        };
    }

    $root() {
        return this.wrapper ? $(this.wrapper) : $(document);
    }

    $el(selector) {
        return this.wrapper ? $(this.wrapper).find(selector) : $(selector);
    }

    load_data(caseId, tradeTypeFilter) {
        const self = this;
        const loadTicket = self._m4LoadTicket = (self._m4LoadTicket || 0) + 1;
        self.liveData = null;
        self._m4Preview = null;
        self._m4Ticket = (self._m4Ticket || 0) + 1;
        (self.$el ? self.$el('#tcd-btn-apply-lcv') : $('#tcd-btn-apply-lcv')).prop('disabled', true);
        frappe.require('cost_operations.bundle.js').then(() => {
            if (loadTicket === self._m4LoadTicket && !self.liveData) window.LogisticsCostUI.empty(self, 'Đang tải hồ sơ…');
        });
        const requestedCase = caseId !== undefined ? caseId : (this.currentCaseId || '');
        if (requestedCase) {
            this.currentCaseType = 'all';
            this.$el('.tcd-type-btn').removeClass('active').filter('[data-type="all"]').addClass('active');
        }
        const filterType = tradeTypeFilter !== undefined ? tradeTypeFilter : (this.currentCaseType === 'all' ? '' : this.currentCaseType);

        if (typeof frappe !== 'undefined' && frappe.call) {
            frappe.call({
                method: 'logistics_wizard.costing_engine.api.get_cost_dashboard_data',
                args: {
                    case_id: requestedCase || undefined,
                    trade_type_filter: filterType || undefined
                },
                callback: function (r) {
                    if (loadTicket !== self._m4LoadTicket) return;
                    const live = r && r.message;
                    if (live && live.success) {
                        self.liveData = live;
                        self.currentCaseId = live.case_id || requestedCase;
                        if (self.unifiedHub && self.currentCaseId) self.unifiedHub.currentCaseId = self.currentCaseId;
                        try { if (typeof sessionStorage !== 'undefined' && self.currentCaseId) sessionStorage.setItem('lw_active_case_id', self.currentCaseId); } catch (_) {}
                        self.populate_case_selector(live.available_cases || [], self.currentCaseId);
                        self.render_dashboard();
                    } else {
                        self.liveData = null;
                        self.currentCaseId = requestedCase || '';
                        self.$el('#tcd-case-selector').val(self.currentCaseId);
                        self.render_dashboard();
                    }
                },
                error: function () {
                    if (loadTicket !== self._m4LoadTicket) return;
                    self.liveData = null;
                    self.currentCaseId = requestedCase || '';
                    self.$el('#tcd-case-selector').val(self.currentCaseId);
                    self.render_dashboard();
                }
            });
        } else {
            this.currentCaseId = requestedCase || Object.keys(this.caseData)[0] || '';
            this.$el('#tcd-case-selector').val(this.currentCaseId);
            this.render_dashboard();
        }
    }

    populate_case_selector(cases, selectedId) {
        if (!cases || !cases.length) return;
        const $sel = this.$el('#tcd-case-selector');
        if (!$sel.length) return;
        let opts = '';
        cases.forEach(c => {
            const selAttr = c.case_id === selectedId ? ' selected' : '';
            opts += `<option value="${c.case_id}"${selAttr}>${c.label || c.case_id}</option>`;
        });
        $sel.html(opts);
        if (selectedId) $sel.val(selectedId);
    }

    bind_events() {
        const self = this;
        const $root = this.$root();
        const ns = '.lwCost';

        $root.off('change' + ns, '#tcd-case-selector').on('change' + ns, '#tcd-case-selector', function () {
            self.load_data($(this).val());
        });

        $root.off('click' + ns, '.tcd-type-btn').on('click' + ns, '.tcd-type-btn', function () {
            self.$el('.tcd-type-btn').removeClass('active');
            $(this).addClass('active');
            self.currentCaseType = $(this).data('type');
            self.apply_type_filter();
        });

        $root.off('click' + ns, '.tcd-alloc-btn').on('click' + ns, '.tcd-alloc-btn', function () {
            self.$el('.tcd-alloc-btn').removeClass('active');
            $(this).addClass('active');
            self.currentRule = $(this).data('rule');
            self.render_allocation_table();
        });

        $root.off('click' + ns, '#tcd-btn-refresh').on('click' + ns, '#tcd-btn-refresh', function () {
            const $icon = $(this).find('i');
            $icon.addClass('fa-spin');
            self.load_data(self.currentCaseId);
            setTimeout(() => {
                $icon.removeClass('fa-spin');
                frappe.show_alert({ message: __('Đã làm mới dữ liệu Trade Cost từ hệ thống!'), indicator: 'green' });
            }, 400);
        });

        $root.off('click' + ns, '#tcd-btn-new-sheet').on('click' + ns, '#tcd-btn-new-sheet', function () {
            if (typeof frappe !== 'undefined' && frappe.new_doc) {
                frappe.new_doc('Trade Cost Sheet', {
                    trade_case: self.currentCaseId
                });
            }
        });

        $root.off('click' + ns, '#tcd-btn-apply-lcv').on('click' + ns, '#tcd-btn-sync-lcv, #tcd-btn-apply-lcv', function () {
            frappe.require('cost_operations.bundle.js').then(() => window.LogisticsCostUI.apply(self));
        });
    }
    get_active_case_data() {
        if (this.liveData && this.liveData.success) {
            return this.liveData;
        }
        if (typeof frappe !== 'undefined' && frappe.call) return null;
        return this.caseData[this.currentCaseId] || null;
    }

    apply_type_filter() {
        const filterVal = this.currentCaseType === 'all' ? '' : this.currentCaseType;
        this.load_data('', filterVal);
    }

    render_dashboard() {
        const c = this.get_active_case_data();
        if (!c) { frappe.require('cost_operations.bundle.js').then(() => window.LogisticsCostUI.empty(this)); return; }

        const poVal = Number(c.po_value || 0);
        const estVal = Number(c.estimated_cost || 0);
        const actVal = Number(c.actual_cost || 0);
        const varAmt = Number(c.variance_amount || 0);
        const varPct = Number(c.variance_pct || 0);

        this.$el('#tcd-kpi-po-val').text('$' + poVal.toLocaleString('en-US', { minimumFractionDigits: 2 }));
        this.$el('#tcd-kpi-est-val').text('$' + estVal.toLocaleString('en-US', { minimumFractionDigits: 2 }));
        this.$el('#tcd-kpi-act-val').text('$' + actVal.toLocaleString('en-US', { minimumFractionDigits: 2 }));

        const varSign = varAmt > 0 ? '+' : '';
        const varPctSign = varPct > 0 ? '+' : '';
        const varText = `${varSign}${frappe.utils.escape_html(this.liveData ? this.liveData.currency : 'USD')} ${varAmt.toLocaleString('en-US', { minimumFractionDigits: 2 })} (${varPctSign}${varPct}%)`;
        this.$el('#tcd-kpi-var-val').text(varText);

        if (varAmt > 0) {
            this.$el('#tcd-kpi-var-val').css('color', '#dc2626');
        } else if (varAmt < 0) {
            this.$el('#tcd-kpi-var-val').css('color', '#059669');
        } else {
            this.$el('#tcd-kpi-var-val').css('color', '#64748b');
        }

        const isExport = c.trade_type === 'Export';
        const lcvEffective = Boolean(c.stock_cost_effective);
        const tcdStatusMap = {
            'DRAFT': 'Bản nháp', 'Draft': 'Bản nháp',
            'IN PROGRESS': 'Đang đối soát',
            'ALMOST READY': isExport ? 'Chờ chốt chi phí' : 'Chờ lập LCV hợp lệ',
            'ALLOCATED': isExport ? 'Đã chốt chi phí' : (lcvEffective ? 'Đã phân bổ LCV' : 'Chờ LCV hợp lệ'),
            'FINALIZED': isExport ? 'Đã chốt chi phí' : (lcvEffective ? 'Đã ghi nhận LCV' : 'Chờ LCV hợp lệ')
        };
        this.$el('#tcd-status-badge').attr('class', 'badge-status ' + (c.status_class || 'badge-in-transit')).text(tcdStatusMap[c.status] || c.status || 'Bản nháp');
        this.$el('#tcd-lcv-badge').text(c.lcv_id || 'Chưa liên kết');

        this.render_cost_items(c.cost_items || []);
        this.render_allocation_table();
        this.render_audit_checks(c.audit_checks || []);
    }

    render_cost_items(items) {
        if (!items || !items.length) {
            this.$el('#tcd-cost-items-tbody').html('<tr><td colspan="7" class="text-center" style="color:#64748b; padding:16px;">Chưa có dòng chi phí nào được ghi nhận cho hồ sơ này.</td></tr>');
            return;
        }
        const isImport = !this.liveData || this.liveData.trade_type !== 'Export';
        const lcvEffective = Boolean(this.liveData && this.liveData.stock_cost_effective);
        const itemStatusMap = {
            'Draft': 'Bản nháp',
            'Verified': 'Đã xác minh',
            'Allocated': (isImport && !lcvEffective) ? 'Chờ LCV hợp lệ' : 'Đã phân bổ',
            'Cancelled': 'Đã hủy'
        };
        let html = '';
        items.forEach(it => {
            const est = Number(it.est || 0);
            const act = Number(it.act || 0);
            const diff = act - est;
            const diffSign = diff > 0 ? '+' : '';
            const diffCls = diff > 0 ? 'tcd-var-positive' : (diff < 0 ? 'tcd-var-negative' : 'tcd-var-zero');
            html += `
                <tr>
                    <td style="font-weight: 600; color: #0f172a;">${frappe.utils.escape_html(it.type)}</td>
                    <td style="color: #475569;">${frappe.utils.escape_html(it.supplier)}</td>
                    <td><span style="font-family: monospace; font-size: 12px; color: #0369a1; background: #f0f9ff; padding: 2px 6px; border-radius: 4px; display: inline-block;">${frappe.utils.escape_html(it.inv_no)}</span></td>
                    <td class="text-right" style="color: #64748b;">${frappe.utils.escape_html(this.liveData ? this.liveData.currency : 'USD')} ${est.toLocaleString('en-US', { minimumFractionDigits: 2 })}</td>
                    <td class="text-right" style="font-weight: 600; color: #0f172a;">${frappe.utils.escape_html(this.liveData ? this.liveData.currency : 'USD')} ${act.toLocaleString('en-US', { minimumFractionDigits: 2 })}</td>
                    <td class="text-right ${diffCls}">${diffSign}${frappe.utils.escape_html(this.liveData ? this.liveData.currency : 'USD')} ${diff.toLocaleString('en-US', { minimumFractionDigits: 2 })}</td>
                    <td class="text-center">
                        <span class="delay-tag-ontime" style="font-size: 11px;">${frappe.utils.escape_html(itemStatusMap[it.status] || it.status)}</span>
                    </td>
                </tr>
            `;
        });
        this.$el('#tcd-cost-items-tbody').html(html);
    }

    render_allocation_table() {
        frappe.require('cost_operations.bundle.js').then(() => {
            window.LogisticsCostUI.decorate(this);
            window.LogisticsCostUI.allocation(this);
        });
    }
    render_audit_checks(checks) {
        const auditTitleMap = {
            'Trùng Lặp Hóa Đơn (Duplicate Check)': 'Kiểm tra trùng lặp hóa đơn',
            'Chi Phí Trọng Yếu (Missing Cost Check)': 'Kiểm tra thiếu chi phí trọng yếu',
            'Gán Đúng Vụ Việc (Association Check)': 'Kiểm tra gắn đúng Trade Case'
        };
        const mapAuditDesc = d => String(d || '')
            .replace(/FOB Import is missing destination Port\/THC cost item/g, 'Lô FOB nhập khẩu chưa có khoản phí cảng đích/THC')
            .replace(/FOB Export is missing origin Port\/THC cost item/g, 'Lô FOB xuất khẩu chưa có khoản phí cảng xuất/THC')
            .replace(/CIF\/DDP shipment may require insurance or local charges check/g, 'Lô CIF/DDP cần rà soát phí bảo hiểm hoặc phụ phí nội địa')
            .replace(/No active cost items found for audit/g, 'Chưa có khoản chi phí đang hiệu lực để kiểm toán');
        let html = '';
        checks.forEach(chk => {
            const title = auditTitleMap[chk.title] || chk.title;
            const desc = mapAuditDesc(chk.desc);
            html += `
                <div class="hub-exception-card" style="border-left: 4px solid ${chk.border || '#10b981'};">
                    <div class="exception-card-header">
                        <span class="exception-title" style="color: #0f172a; font-weight: 600;">${frappe.utils.escape_html(title)}</span>
                        <span class="${chk.status_class || 'delay-tag-ontime'}">${chk.status}</span>
                    </div>
                    <div class="exception-card-body">${frappe.utils.escape_html(desc)}</div>
                </div>
            `;
        });
        this.$el('#tcd-audit-list').html(html);
        const issues = checks.filter(chk => chk.status_class === 'delay-tag-positive').length;
        this.$el('#tcd-audit-badge').text(checks.length ? (issues ? issues + ' Lưu ý' : 'Hợp lệ') : 'Chưa xác minh');
    }
}

class EmbeddedLogisticsAICopilot {
    constructor(wrapper, options = {}) {
        this.wrapper = wrapper;
        this.mode = options.mode || 'full';
        this.isPopup = this.mode === 'popup';
        this.ns = '.lwCopilot_' + (this.isPopup ? 'popup' : 'full');
        this.onSessionLoaded = typeof options.onSessionLoaded === 'function' ? options.onSessionLoaded : null;
        this.onSessionSelected = typeof options.onSessionSelected === 'function' ? options.onSessionSelected : null;
        this.currentCaseId = '';
        this.sessionId = null;
        this.activeRequestId = null;
        this.activeMsgId = null;
        this.activePollTimer = null;
        this.activeElapsedTimer = null;
        this.forceNextNewQuestion = false;
        this.realtimeBound = false;
        this.sessionsCache = [];
        this.attachments = [];
        this.attachmentOptions = { cases: [], shipments: [], scopes: [] };
        this.attachTab = 'cases';
        this.attachSearch = '';
        this.pendingQuestions = [];
        this.activeQuestion = '';
        this.clarifyState = [];
        this.clarifyStep = 0;
    }

    $root() {
        return this.wrapper ? $(this.wrapper) : $(document);
    }

    $el(selector) {
        return this.wrapper ? $(this.wrapper).find(selector) : $(selector);
    }

    get_user_initial() {
        try {
            const name = (typeof frappe !== 'undefined' && frappe.session && (frappe.session.user_fullname || frappe.session.user)) || 'U';
            return String(name).trim().charAt(0).toUpperCase() || 'U';
        } catch (e) {
            return 'U';
        }
    }

    init() {
        this.enhance_layout_dom();
        this.bind_events();
        this.bind_realtime_progress();
        this.load_copilot_context();
    }

    enhance_layout_dom() {
        if (!this.isPopup) {
            // 1. Add sidebar collapse toggle button in chat header if missing
            const $titleGroup = this.$el('.lw-copilot-title-group');
            if ($titleGroup.length && !this.$el('#copilot-btn-toggle-sidebar').length) {
                $titleGroup.prepend(`
                    <button type="button" id="copilot-btn-toggle-sidebar" class="lw-btn-sidebar-toggle" title="Ẩn / Hiện danh sách hội thoại">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
                            <line x1="9" y1="3" x2="9" y2="21"></line>
                        </svg>
                    </button>
                `);
            }

            // 2. Clean minimalist header: remove v2.4 badge, fixed "Hồ sơ:" select, memory pill & redundant "Làm mới" button
            this.$el('.lw-model-tag').remove();
            const $actions = this.$el('.lw-copilot-actions');
            if ($actions.length) {
                $actions.empty().hide();
            }

            // 3. Fix RAG Knowledge Base link route to Frappe v16 /desk/ path
            this.$el('.lw-kb-status-link').attr('href', '/desk/logistics-wizard/rag-knowledge-base#knowledge');
        }

        // Remove bottom disclaimer line across full page and popup
        this.$el('.lw-copilot-disclaimer').remove();

        // 4. Inject minimalist Clarification Dock + Attachments Chip Bar
        const $inputArea = this.$el('.lw-copilot-input-area');
        if ($inputArea.length) {
            $inputArea.find('#copilot-followup-banner').remove();
            if (!this.$el('.lw-clarify-dock, #copilot-clarify-dock').length) {
                const dockIdAttr = this.isPopup ? '' : ' id="copilot-clarify-dock"';
                const closeIdAttr = this.isPopup ? '' : ' id="copilot-btn-force-new-q"';
                const qIdAttr = this.isPopup ? '' : ' id="copilot-clarify-questions"';
                const barIdAttr = this.isPopup ? '' : ' id="copilot-attachments-bar"';
                $inputArea.prepend(`
                    <div${dockIdAttr} class="lw-clarify-dock" style="display:none;">
                        <button type="button"${closeIdAttr} class="lw-clarify-close-x" title="Đóng câu hỏi bổ sung">&times;</button>
                        <div${qIdAttr} class="lw-clarify-dock-body"></div>
                    </div>
                    <div${barIdAttr} class="lw-attachments-bar" style="display:none;"></div>
                `);
            }
        }

        // 5. Inject "+" Attachment button & floating popover inside .lw-copilot-input-box
        const $inputBox = this.$el('.lw-copilot-input-box');
        if ($inputBox.length && !this.$el('.lw-btn-attach, #copilot-btn-attach').length) {
            const btnIdAttr = this.isPopup ? '' : ' id="copilot-btn-attach"';
            const popIdAttr = this.isPopup ? '' : ' id="copilot-attach-popover"';
            const searchIdAttr = this.isPopup ? '' : ' id="copilot-attach-search"';
            const listIdAttr = this.isPopup ? '' : ' id="copilot-attach-list"';
            $inputBox.prepend(`
                <div class="lw-attach-wrap">
                    <button type="button"${btnIdAttr} class="lw-btn-attach" title="Đính kèm Hồ sơ, Vận đơn (Shipment), Chi phí cho AI Agent">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
                            <line x1="12" y1="5" x2="12" y2="19"></line>
                            <line x1="5" y1="12" x2="19" y2="12"></line>
                        </svg>
                    </button>
                    <div${popIdAttr} class="lw-attach-popover" style="display:none;">
                        <div class="lw-attach-pop-head">
                            <div class="lw-attach-pop-title">Đính kèm dữ liệu cho AI Agent</div>
                            <input type="text"${searchIdAttr} class="lw-attach-search" placeholder="Tìm mã hồ sơ, số vận đơn, hãng tàu...">
                        </div>
                        <div class="lw-attach-tabs">
                            <button type="button" class="lw-attach-tab active" data-tab="cases">Hồ sơ</button>
                            <button type="button" class="lw-attach-tab" data-tab="shipments">Vận đơn</button>
                            <button type="button" class="lw-attach-tab" data-tab="scopes">Phạm vi</button>
                        </div>
                        <div${listIdAttr} class="lw-attach-list">
                            <div class="lw-attach-empty">Đang tải dữ liệu...</div>
                        </div>
                    </div>
                </div>
            `);
        }

        // 6. Update starter prompt cards with live-friendly realistic examples
        const $cardsGrid = this.$el('.lw-starter-cards-grid');
        if ($cardsGrid.length) {
            $cardsGrid.html(`
                <div class="lw-starter-card" data-prompt="ô tô Vinfast VF9 có mã HS bao nhiêu?">
                    <div class="lw-card-icon icon-blue">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>
                    </div>
                    <div class="lw-card-title">Tra cứu Mã HS & Đối chiếu Top 3</div>
                    <div class="lw-card-desc">Phân loại ô tô điện VinFast VF9 theo Thông tư 31/2022/TT-BTC, bổ sung thông số và so sánh Khớp / Chưa khớp.</div>
                </div>
                <div class="lw-starter-card" data-prompt="Phân tích sai lệch chi phí thực tế của hồ sơ hiện tại">
                    <div class="lw-card-icon icon-emerald">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="1" x2="12" y2="23"></line><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path></svg>
                    </div>
                    <div class="lw-card-title">Phân tích sai lệch Landed Cost</div>
                    <div class="lw-card-desc">Bấm nút + để đính kèm Hồ sơ hoặc Vận đơn, đối chiếu chi phí dự toán và thực tế trực tiếp từ MariaDB.</div>
                </div>
                <div class="lw-starter-card" data-prompt="Theo Thông tư 85/2026/TT-BTC, máy móc thiết bị tháo rời hoặc chưa lắp ráp được phân loại theo quy tắc nào?">
                    <div class="lw-card-icon icon-cyan">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"></polygon></svg>
                    </div>
                    <div class="lw-card-title">Thông tư 85/2026/TT-BTC & GIR 2(a)</div>
                    <div class="lw-card-desc">Quy tắc phân loại máy móc tháo rời (CKD/SKD) và quy trình trừ lùi hải quan.</div>
                </div>
                <div class="lw-starter-card" data-prompt="Giải thích Chú giải 4 và 5 Phần XVI về phân loại tổ hợp thiết bị máy móc liên kết chức năng">
                    <div class="lw-card-icon icon-amber">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"></path><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"></path></svg>
                    </div>
                    <div class="lw-card-title">Chú giải Phần XVI & Biểu thuế</div>
                    <div class="lw-card-desc">Chú giải 4 & 5 Phần XVI về tổ hợp thiết bị liên kết chức năng và căn cứ pháp lý.</div>
                </div>
            `);
        }
    }

    update_session_badge() {
        const $badge = this.$el('#copilot-session-mem-badge .lw-mem-text');
        if (!$badge.length) return;
        const shortId = this.sessionId ? String(this.sessionId).slice(-5) : 'Mới';
        const attCnt = this.attachments.length;
        $badge.text(attCnt > 0 ? `Phiên #${shortId} · ${attCnt} ngữ cảnh` : `Bộ nhớ riêng · #${shortId}`);
    }

    load_attachment_options(cb) {
        const self = this;
        if (typeof frappe === 'undefined' || !frappe.call) return;
        frappe.call({
            method: 'logistics_wizard.api.get_copilot_attachment_options',
            silent: true,
            callback: function (r) {
                if (r && r.message && r.message.success) {
                    self.attachmentOptions = {
                        cases: Array.isArray(r.message.cases) ? r.message.cases : [],
                        shipments: Array.isArray(r.message.shipments) ? r.message.shipments : [],
                        scopes: Array.isArray(r.message.scopes) ? r.message.scopes : [],
                    };
                    self.render_attach_popover();
                    if (typeof cb === 'function') cb(self.attachmentOptions);
                }
            }
        });
    }

    is_attached(type, id) {
        return this.attachments.some(a => a.type === type && a.id === id);
    }

    toggle_attachment(item) {
        if (!item || !item.type || !item.id) return;
        const idx = this.attachments.findIndex(a => a.type === item.type && a.id === item.id);
        if (idx >= 0) {
            this.attachments.splice(idx, 1);
        } else {
            // Only keep one active Trade Case chip at a time so ERP context stays unambiguous
            if (item.type === 'case') {
                this.attachments = this.attachments.filter(a => a.type !== 'case');
            }
            this.attachments.push({
                type: item.type,
                id: item.id,
                label: item.label || item.id,
                case_id: item.case_id || (item.type === 'case' ? item.id : ''),
            });
        }
        const caseAtt = this.attachments.find(a => a.type === 'case') || this.attachments.find(a => a.case_id);
        this.currentCaseId = caseAtt ? (caseAtt.case_id || caseAtt.id) : '';
        this.render_attachments_bar();
        this.render_attach_popover();
        this.update_session_badge();
    }

    render_attachments_bar() {
        const $bar = this.$el('.lw-attachments-bar, #copilot-attachments-bar');
        if (!$bar.length) return;
        if (!this.attachments.length) {
            $bar.hide().empty();
            return;
        }
        const typeMeta = {
            case: { tag: 'Hồ sơ', cls: 'chip-case' },
            shipment: { tag: 'Vận đơn', cls: 'chip-shipment' },
            scope: { tag: 'Phạm vi', cls: 'chip-scope' },
        };
        const chipsHtml = this.attachments.map(a => {
            const tm = typeMeta[a.type] || { tag: 'Ngữ cảnh', cls: 'chip-scope' };
            return `
                <span class="lw-attach-chip ${tm.cls}">
                    <span class="lw-attach-chip-tag">${tm.tag}</span>
                    <span class="lw-attach-chip-lbl" title="${frappe.utils.escape_html(a.label)}">${frappe.utils.escape_html(a.label)}</span>
                    <button type="button" class="lw-attach-chip-rm" data-type="${frappe.utils.escape_html(a.type)}" data-id="${frappe.utils.escape_html(a.id)}" title="Gỡ đính kèm">&times;</button>
                </span>
            `;
        }).join('');
        const clearAll = this.attachments.length > 1
            ? `<button type="button" class="lw-attach-clear-all" id="${this.isPopup ? '' : 'copilot-btn-clear-attachments'}">Gỡ tất cả</button>`
            : '';
        $bar.html(`<span class="lw-attach-bar-prefix">Đính kèm gửi Agent:</span>${chipsHtml}${clearAll}`).show();
    }

    render_attach_popover() {
        const $list = this.$el('.lw-attach-list, #copilot-attach-list');
        if (!$list.length) return;
        const tab = this.attachTab || 'cases';
        const q = (this.attachSearch || '').toLowerCase().trim();
        const items = (this.attachmentOptions && this.attachmentOptions[tab]) || [];
        const filtered = q
            ? items.filter(it => `${it.id || ''} ${it.label || ''} ${it.sublabel || it.meta || ''}`.toLowerCase().includes(q))
            : items;

        if (!filtered.length) {
            $list.html(`<div class="lw-attach-empty">Không tìm thấy mục phù hợp.</div>`);
            return;
        }

        const html = filtered.map(it => {
            const selected = this.is_attached(it.type, it.id);
            const sub = it.sublabel || it.meta || '';
            const payload = frappe.utils.escape_html(JSON.stringify({
                type: it.type,
                id: it.id,
                label: it.label || it.id,
                case_id: it.case_id || (it.type === 'case' ? it.id : ''),
            }));
            return `
                <button type="button" class="lw-attach-option${selected ? ' is-selected' : ''}" data-item="${payload}">
                    <div class="lw-attach-opt-main">
                        <span class="lw-attach-opt-title">${frappe.utils.escape_html(it.label || it.id)}</span>
                        ${sub ? `<span class="lw-attach-opt-sub">${frappe.utils.escape_html(sub)}</span>` : ''}
                    </div>
                    <span class="lw-attach-opt-check">${selected ? '✓' : '+'}</span>
                </button>
            `;
        }).join('');
        $list.html(html);
    }

    suggest_chips_for_question(qText) {
        const lower = String(qText || '').toLowerCase();
        const chips = [];
        if (lower.includes('nguyên chiếc') || lower.includes('khung gầm') || lower.includes('rời') || lower.includes('lắp ráp') || lower.includes('trạng thái') || lower.includes('ckd')) {
            chips.push('Xe nguyên chiếc hoàn chỉnh (CBU)', 'Bộ linh kiện tháo rời (CKD)', 'Khung gầm lắp động cơ');
        }
        if (lower.includes('chỗ') || lower.includes('người') || lower.includes('hành khách')) {
            chips.push('7 chỗ ngồi (kể cả lái xe)', '5 chỗ ngồi (kể cả lái xe)', 'Từ 10 chỗ ngồi trở lên');
        }
        if (lower.includes('khoang chở hành lý') || lower.includes('sedan') || lower.includes('van') || lower.includes('kiểu dáng') || lower.includes('thể thao')) {
            chips.push('SUV / Station wagon (có khoang chở hành lý chung, không phải Sedan/Van)', 'Ô tô kiểu Sedan', 'Ô tô van / chở hàng');
        }
        if (lower.includes('động cơ') || lower.includes('điện') || lower.includes('nhiên liệu') || lower.includes('hybrid') || lower.includes('xăng')) {
            chips.push('Chạy thuần điện (BEV)', 'Hybrid xăng-điện (PHEV/HEV)', 'Động cơ đốt trong (xăng/diesel)');
        }
        if (lower.includes('mới') || lower.includes('qua sử dụng') || lower.includes('tình trạng')) {
            chips.push('Mới 100%', 'Đã qua sử dụng');
        }
        if (lower.includes('công suất') || lower.includes('dung tích') || lower.includes('xi lanh')) {
            chips.push('Động cơ điện thuần (không có dung tích xi-lanh)', 'Dung tích dưới 1.500 cc', 'Dung tích trên 2.000 cc');
        }
        return Array.from(new Set(chips)).slice(0, 3);
    }

    render_user_message_html(rawText) {
        const txt = String(rawText || '').trim();
        if (txt.startsWith('[Bổ sung thông tin]')) {
            const lines = txt.split('\n').slice(1);
            const pairs = [];
            let curQ = '';
            const extraLines = [];
            lines.forEach(line => {
                const l = line.trim();
                if (!l) return;
                if (l.startsWith('• Câu hỏi:')) {
                    curQ = l.replace(/^•\s*Câu hỏi:\s*/, '').trim();
                } else if (l.startsWith('↳ Trả lời:')) {
                    const ans = l.replace(/^↳\s*Trả lời:\s*/, '').trim();
                    pairs.push({ q: curQ, ans });
                    curQ = '';
                } else {
                    extraLines.push(l);
                }
            });
            if (pairs.length > 0) {
                const rowsHtml = pairs.map((p, idx) => `
                    <div class="lw-qa-row">
                        ${p.q ? `<div class="lw-qa-q">${pairs.length > 1 ? `<span class="lw-qa-idx">${idx + 1}</span>` : ''}${frappe.utils.escape_html(p.q)}</div>` : ''}
                        <div class="lw-qa-a"><span class="lw-qa-arrow">↳</span><span>${frappe.utils.escape_html(p.ans)}</span></div>
                    </div>
                `).join('');
                const extraHtml = extraLines.length
                    ? `<div class="lw-qa-extra">${frappe.utils.escape_html(extraLines.join('\n')).replace(/\n/g, '<br>')}</div>`
                    : '';
                return `
                    <div class="lw-qa-summary-card">
                        <div class="lw-qa-head">
                            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#0284c7" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>
                            <span>Thông tin đã bổ sung</span>
                        </div>
                        <div class="lw-qa-list">${rowsHtml}</div>
                        ${extraHtml}
                    </div>
                `;
            }
        }
        return `<div class="lw-chat-text">${frappe.utils.escape_html(txt).replace(/\n/g, '<br>')}</div>`;
    }

    update_followup_banner(workingState) {
        this.update_clarification_dock(workingState);
    }

    sync_send_button_state() {
        const mainTxt = (this.$el('.lw-copilot-textarea, #copilot-input-textarea').val() || '').trim();
        const hasClarify = Array.isArray(this.clarifyState) && this.clarifyState.some(it => String(it.value || '').trim().length > 0);
        const disabled = Boolean(this.activeRequestId) || !(mainTxt.length > 0 || hasClarify);
        this.$el('.lw-copilot-send-btn, #copilot-btn-send').prop('disabled', disabled);
    }

    render_clarification_dock() {
        const $container = this.$el('.lw-clarify-dock-body, #copilot-clarify-questions');
        if (!$container.length || !Array.isArray(this.clarifyState) || !this.clarifyState.length) return;

        const total = this.clarifyState.length;
        const step = Math.max(0, Math.min(this.clarifyStep || 0, total - 1));
        this.clarifyStep = step;
        const item = this.clarifyState[step];

        let stepperHtml = '';
        if (total > 1) {
            const pills = this.clarifyState.map((st, idx) => {
                const answered = String(st.value || '').trim().length > 0;
                const activeCls = idx === step ? ' is-active' : '';
                const doneCls = answered ? ' is-done' : '';
                return `<button type="button" class="lw-ag-step-pill${activeCls}${doneCls}" data-step="${idx}">${idx + 1}${answered ? ' ✓' : ''}</button>`;
            }).join('');
            stepperHtml = `
                <div class="lw-ag-stepper-bar">
                    <div class="lw-ag-step-pills">${pills}</div>
                    <div class="lw-ag-step-nav">
                        <span class="lw-ag-step-counter">Câu ${step + 1} / ${total}</span>
                        <button type="button" class="lw-ag-nav-btn" data-dir="-1" ${step === 0 ? 'disabled' : ''} title="Câu trước">‹</button>
                        <button type="button" class="lw-ag-nav-btn" data-dir="1" ${step === total - 1 ? 'disabled' : ''} title="Câu sau">›</button>
                    </div>
                </div>
            `;
        }

        const optionsHtml = item.options.map((opt, oIdx) => {
            const selected = item.mode === 'preset' && item.value === opt;
            return `
                <button type="button" class="lw-ag-opt-row${selected ? ' is-selected' : ''}" data-step="${step}" data-val="${frappe.utils.escape_html(opt)}">
                    <span class="lw-ag-opt-num">${oIdx + 1}</span>
                    <span class="lw-ag-radio" aria-hidden="true"></span>
                    <span class="lw-ag-opt-text">${frappe.utils.escape_html(opt)}</span>
                </button>
            `;
        }).join('');

        const otherNum = item.options.length + 1;
        const otherSelected = item.mode === 'other' && String(item.value || '').trim().length > 0;
        const otherVal = item.mode === 'other' ? item.value : '';
        const otherPlaceholder = item.options.length > 0
            ? 'Khác — nhập câu trả lời của bạn...'
            : 'Nhập câu trả lời của bạn...';

        $container.html(`
            ${stepperHtml}
            <div class="lw-ag-question-text">${frappe.utils.escape_html(item.question)}</div>
            <div class="lw-ag-options">
                ${optionsHtml}
                <div class="lw-ag-opt-row lw-ag-opt-other${otherSelected ? ' is-selected' : ''}" data-step="${step}">
                    <span class="lw-ag-opt-num">${otherNum}</span>
                    <span class="lw-ag-radio" aria-hidden="true"></span>
                    <input
                        type="text"
                        class="lw-ag-other-input"
                        data-step="${step}"
                        value="${frappe.utils.escape_html(otherVal)}"
                        placeholder="${otherPlaceholder}"
                        autocomplete="off"
                    />
                </div>
            </div>
        `);
        this.sync_send_button_state();
    }

    update_clarification_dock(workingState) {
        const $dock = this.$el('.lw-clarify-dock, #copilot-clarify-dock');
        if (!$dock.length) return;
        const activeQ = (workingState && workingState.active_question) || '';
        const pending = (workingState && Array.isArray(workingState.pending_questions))
            ? workingState.pending_questions.filter(Boolean)
            : [];

        this.activeQuestion = activeQ;
        this.pendingQuestions = pending;

        if (pending.length > 0 && !this.forceNextNewQuestion) {
            this.clarifyState = pending.map(qText => ({
                question: String(qText).trim(),
                options: this.suggest_chips_for_question(qText),
                mode: '',
                value: '',
            }));
            this.clarifyStep = 0;
            this.render_clarification_dock();
            $dock.slideDown(150, () => {
                if (!this.clarifyState[0].options.length) {
                    this.$el('.lw-ag-other-input[data-step="0"]').focus();
                }
                this.scroll_to_bottom();
            });
            this.$el('.lw-copilot-textarea, #copilot-input-textarea').attr('placeholder', 'Nhập thêm ghi chú (tuỳ chọn) hoặc bấm nút gửi bên phải...');
        } else {
            this.clarifyState = [];
            this.clarifyStep = 0;
            $dock.slideUp(120);
            this.$el('.lw-clarify-dock-body, #copilot-clarify-questions').empty();
            this.$el('.lw-copilot-textarea, #copilot-input-textarea').attr('placeholder', 'Hỏi AI Copilot về mã HS, Thông tư 85, Landed Cost... Bấm + để đính kèm Hồ sơ / Vận đơn');
        }
        this.sync_send_button_state();
    }

    submit_active_input() {
        if (this.activeRequestId) return;
        const pairs = (Array.isArray(this.clarifyState) ? this.clarifyState : [])
            .filter(it => String(it.value || '').trim().length > 0)
            .map(it => ({ q: it.question, ans: String(it.value).trim() }));
        const extraTxt = (this.$el('.lw-copilot-textarea, #copilot-input-textarea').val() || '').trim();
        let combined = '';
        if (pairs.length > 0) {
            const lines = ['[Bổ sung thông tin]'];
            pairs.forEach(p => {
                lines.push(`• Câu hỏi: ${p.q}`);
                lines.push(`↳ Trả lời: ${p.ans}`);
            });
            if (extraTxt) {
                lines.push(extraTxt);
            }
            combined = lines.join('\n');
            this.clarifyState = [];
            this.clarifyStep = 0;
            this.$el('.lw-clarify-dock, #copilot-clarify-dock').slideUp(120);
            this.$el('.lw-clarify-dock-body, #copilot-clarify-questions').empty();
        } else {
            combined = extraTxt;
        }
        if (combined) {
            this.send_message(combined);
        }
    }

    update_live_stepper($msg, stepText, stage, route) {
        if (!$msg || !$msg.length) return;
        const $stepper = $msg.find('.lw-live-stepper');
        if (!$stepper.length) return;

        const STEPPER_CONFIGS = {
            PENDING: ['Định tuyến', 'Xử lý', 'Tổng hợp'],
            DIRECT_CHAT: ['Định tuyến', 'Phản hồi'],
            ERP_DATA: ['Định tuyến', 'Truy vấn ERP / Chuyên gia', 'Tổng hợp'],
            DEEP_RAG: ['Định tuyến', 'Truy xuất', 'Rerank 2 tầng', 'Tổng hợp'],
            HYBRID_ERP_RAG: ['Định tuyến', 'ERP & Truy xuất', 'Rerank 2 tầng', 'Tổng hợp'],
        };

        const currentRoute = (route && STEPPER_CONFIGS[route])
            ? route
            : ($stepper.attr('data-route') || 'PENDING');

        if (route && STEPPER_CONFIGS[route] && $stepper.attr('data-route') !== route) {
            const labels = STEPPER_CONFIGS[route];
            const nodesHtml = labels.map((lbl, idx) => {
                const node = `<div class="lw-step-node"><span class="lw-step-dot">${idx + 1}</span><span>${frappe.utils.escape_html(lbl)}</span></div>`;
                return idx < labels.length - 1 ? `${node}<div class="lw-step-line"></div>` : node;
            }).join('');
            $stepper.attr('data-route', route).html(nodesHtml);
        }

        const st = String(stage || '').toLowerCase();
        const lower = String(stepText || '').toLowerCase();
        let activeIdx = 0;

        if (st === 'memory' || st === 'routing') {
            activeIdx = 0;
        } else if (currentRoute === 'DIRECT_CHAT') {
            if (st === 'done') activeIdx = 2;
            else if (st === 'direct_chat' || st === 'synthesis') activeIdx = 1;
        } else if (currentRoute === 'ERP_DATA' || currentRoute === 'PENDING') {
            if (st === 'done') activeIdx = 3;
            else if (st === 'synthesis') activeIdx = 2;
            else if (st === 'erp_analytics' || st === 'specialist' || st === 'erp_data') activeIdx = 1;
        } else {
            // DEEP_RAG / HYBRID_ERP_RAG
            if (st === 'done') activeIdx = 4;
            else if (st === 'synthesis') activeIdx = 3;
            else if (st === 'rag_rerank') activeIdx = 2;
            else if (st === 'erp_data' || st === 'rag_retrieve') activeIdx = 1;
            else if (st === 'deep_rag') {
                if (lower.includes('proof contract') || lower.includes('tổng hợp')) activeIdx = 3;
                else if (lower.includes('cascade') || lower.includes('rerank') || lower.includes('đóng gói') || lower.includes('đồ thị')) activeIdx = 2;
                else activeIdx = 1;
            }
        }

        $stepper.find('.lw-step-node').each(function (idx) {
            $(this).toggleClass('done', idx < activeIdx).toggleClass('active', idx === activeIdx);
        });
    }

    bind_realtime_progress() {
        if (this.realtimeBound || typeof frappe === 'undefined' || !frappe.realtime || !frappe.realtime.on) {
            return;
        }
        const self = this;
        frappe.realtime.on('copilot_progress', function (data) {
            if (!data || !self.activeRequestId || data.request_id !== self.activeRequestId || !self.activeMsgId) {
                return;
            }
            const $msg = self.$el(`#${self.activeMsgId}`);
            if (!$msg.length) return;
            const rawStep = data.step || '';
            const stepText = frappe.utils.escape_html(rawStep);
            if (stepText) {
                $msg.find('.lw-thinking-header span.lw-thinking-title-txt').text(rawStep);
                self.update_live_stepper($msg, rawStep, data.stage || '', data.route || '');
                const $log = $msg.find('.lw-live-progress-log');
                if ($log.length && !$log.text().includes(rawStep)) {
                    $log.append(`<div>• ${stepText}</div>`);
                    self.scroll_to_bottom();
                }
            }
        });
        this.realtimeBound = true;
    }

    format_relative_time(isoStr) {
        if (!isoStr) return '';
        try {
            const dt = new Date(String(isoStr).replace(' ', 'T'));
            if (isNaN(dt.getTime())) return '';
            const diffMin = Math.floor((Date.now() - dt.getTime()) / 60000);
            if (diffMin < 1) return 'Vừa xong';
            if (diffMin < 60) return `${diffMin}p trước`;
            const diffHr = Math.floor(diffMin / 60);
            if (diffHr < 24) return `${diffHr}g trước`;
            return dt.toLocaleDateString('vi-VN', { day: '2-digit', month: '2-digit' });
        } catch (e) {
            return '';
        }
    }

    load_sessions_list(searchQuery, onLoaded) {
        const self = this;
        if (typeof frappe === 'undefined' || !frappe.call) return;
        frappe.call({
            method: 'logistics_wizard.api.list_copilot_sessions',
            args: { limit: 25, search: searchQuery || undefined },
            silent: true,
            callback: function (r) {
                const $list = self.$el('.lw-copilot-sessions-list, #copilot-sessions-list');
                const sessions = (r && r.message && Array.isArray(r.message.sessions)) ? r.message.sessions : [];
                self.sessionsCache = sessions;
                if ($list.length) {
                    if (!sessions.length) {
                        $list.html(`
                            <div class="lw-session-group-title">Lịch sử hội thoại</div>
                            <div class="lw-session-empty">Chưa có phiên hội thoại nào.<br/>Bắt đầu câu hỏi đầu tiên ${self.isPopup ? 'bên dưới.' : 'ở khung bên phải.'}</div>
                        `);
                    } else {
                        const routeIcons = {
                            DEEP_RAG: '<span class="lw-sess-tag tag-rag">RAG</span>',
                            ERP_DATA: '<span class="lw-sess-tag tag-erp">ERP</span>',
                            HYBRID_ERP_RAG: '<span class="lw-sess-tag tag-hybrid">Hybrid</span>',
                            DIRECT_CHAT: '<span class="lw-sess-tag tag-chat">Chat</span>',
                        };
                        const rowsHtml = sessions.map(s => {
                            const isActive = self.sessionId && s.session_id === self.sessionId;
                            const title = frappe.utils.escape_html(s.session_title || s.session_id);
                            const timeStr = frappe.utils.escape_html(self.format_relative_time(s.last_active_at));
                            const tagHtml = routeIcons[s.last_route] || '';
                            const cnt = Number(s.message_count || 0);
                            return `
                                <div class="lw-session-item${isActive ? ' active' : ''}" data-session-id="${frappe.utils.escape_html(s.session_id)}" data-case-id="${frappe.utils.escape_html(s.case_id || '')}">
                                    <div class="lw-session-info">
                                        <span class="lw-session-title" title="${title}">${title}</span>
                                        <div class="lw-session-meta">
                                            ${tagHtml}
                                            <span class="lw-session-time">${timeStr}${cnt ? ' · ' + cnt + ' tin' : ''}</span>
                                        </div>
                                    </div>
                                    <button type="button" class="lw-session-del-btn" data-session-id="${frappe.utils.escape_html(s.session_id)}" title="Xóa phiên này">&times;</button>
                                </div>
                            `;
                        }).join('');
                        $list.html(`<div class="lw-session-group-title">Hội thoại gần đây (${sessions.length})</div>${rowsHtml}`);
                    }
                }
                if (typeof onLoaded === 'function') onLoaded(sessions);
            }
        });
    }

    load_session_history(caseId, sessionId) {
        const self = this;
        if (typeof frappe === 'undefined' || !frappe.call) return;
        frappe.call({
            method: 'logistics_wizard.api.get_copilot_session',
            args: {
                case_id: sessionId ? undefined : (caseId || undefined),
                session_id: sessionId || undefined
            },
            callback: function (r) {
                if (r && r.message && r.message.success) {
                    self.sessionId = r.message.session_id || null;
                    self.forceNextNewQuestion = false;

                    // Restore ONLY this session's isolated attachments & working state
                    const ws = r.message.working_state || {};
                    const lastFacts = (ws && ws.last_facts) || {};
                    if (Array.isArray(lastFacts.attachments)) {
                        self.attachments = lastFacts.attachments.map(a => ({
                            type: a.type,
                            id: a.id,
                            label: a.label || a.id,
                            case_id: a.case_id || '',
                        }));
                    } else if (r.message.case_id) {
                        self.attachments = [{
                            type: 'case',
                            id: r.message.case_id,
                            label: r.message.case_id,
                            case_id: r.message.case_id,
                        }];
                    } else {
                        self.attachments = [];
                    }
                    const caseAtt = self.attachments.find(a => a.type === 'case') || self.attachments.find(a => a.case_id);
                    self.currentCaseId = caseAtt ? (caseAtt.case_id || caseAtt.id) : (r.message.case_id || '');
                    self.render_attachments_bar();
                    self.render_attach_popover();
                    self.update_session_badge();
                    self.update_clarification_dock(ws);

                    const msgs = Array.isArray(r.message.messages) ? r.message.messages : [];
                    const $history = self.$el('.lw-copilot-chat-history, #copilot-chat-history');
                    $history.empty();
                    const userInit = frappe.utils.escape_html(self.get_user_initial());
                    if (msgs.length > 0) {
                        self.$el('.lw-copilot-welcome-box').hide();
                        msgs.forEach((m, idx) => {
                            if (m.role === 'user') {
                                $history.append(`
                                    <div class="lw-chat-message lw-chat-user">
                                        <div class="lw-chat-avatar" title="Người dùng">${userInit}</div>
                                        <div class="lw-chat-bubble">
                                            ${self.render_user_message_html(m.content || '')}
                                        </div>
                                    </div>
                                `);
                            } else {
                                const msgId = `${self.isPopup ? 'pop' : 'ai'}-hist-${idx}-${Date.now()}-${Math.random().toString(36).slice(2, 5)}`;
                                $history.append(`
                                    <div class="lw-chat-message lw-chat-assistant" id="${msgId}">
                                        <div class="lw-chat-avatar">
                                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                                                <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
                                            </svg>
                                        </div>
                                        <div class="lw-chat-bubble"></div>
                                    </div>
                                `);
                                self.render_assistant_response(msgId, {
                                    answer: m.content,
                                    thinking: m.thinking,
                                    sources: m.sources,
                                    route: m.route,
                                    route_confidence: m.confidence,
                                    turn_action: m.turn_action,
                                    cache_hit: m.cache_hit,
                                    elapsed_ms: m.elapsed_ms,
                                    case_id: self.currentCaseId || r.message.case_id || '',
                                });
                            }
                        });
                        self.scroll_to_bottom();
                    } else {
                        self.$el('.lw-copilot-welcome-box').show();
                    }
                    self.$el('.lw-session-item').removeClass('active');
                    if (self.sessionId) {
                        self.$el(`.lw-session-item[data-session-id="${self.sessionId}"]`).addClass('active');
                    }
                    if (typeof self.onSessionLoaded === 'function') {
                        self.onSessionLoaded({
                            session_id: self.sessionId,
                            session_title: r.message.session_title || '',
                            case_id: self.currentCaseId || '',
                        });
                    }
                }
            }
        });
    }

    start_fresh_draft() {
        this.clear_active_timers();
        this.activeRequestId = null;
        this.activeMsgId = null;
        this.sessionId = null;
        this.forceNextNewQuestion = false;
        this.currentCaseId = '';
        this.attachments = [];
        this.clarifyState = [];
        this.clarifyStep = 0;
        this.render_attachments_bar();
        this.render_attach_popover();
        this.update_clarification_dock(null);
        this.$el('.lw-copilot-chat-history, #copilot-chat-history').empty();
        this.$el('.lw-copilot-welcome-box').show();
        this.$el('.lw-copilot-textarea, #copilot-input-textarea').val('').css('height', 'auto').focus();
        this.$el('.lw-session-item').removeClass('active');
        this.sync_send_button_state();
        this.update_session_badge();
        if (typeof this.onSessionLoaded === 'function') {
            this.onSessionLoaded(null);
        }
    }

    load_copilot_context() {
        const self = this;
        if (typeof frappe === 'undefined' || !frappe.call) return;

        self.load_attachment_options();
        self.update_session_badge();

        let handoffSid = null;
        if (!self.isPopup && typeof window !== 'undefined' && window.sessionStorage) {
            handoffSid = window.sessionStorage.getItem('lw_copilot_handoff_session');
            if (handoffSid !== null) {
                window.sessionStorage.removeItem('lw_copilot_handoff_session');
            }
        }

        // Load isolated sessions list; restore latest session if exists on full page, NEVER force a default Trade Case
        self.load_sessions_list(null, function (sessions) {
            if (handoffSid === '__new__') {
                self.start_fresh_draft();
            } else if (handoffSid) {
                self.sessionId = handoffSid;
                self.load_session_history(null, handoffSid);
            } else if (self.sessionId) {
                self.load_session_history(null, self.sessionId);
            } else if (!self.isPopup && Array.isArray(sessions) && sessions.length > 0 && Number(sessions[0].message_count || 0) > 0) {
                self.sessionId = sessions[0].session_id;
                self.load_session_history(null, self.sessionId);
            } else {
                self.sessionId = null;
                self.currentCaseId = '';
                self.attachments = [];
                self.render_attachments_bar();
                self.update_session_badge();
                self.update_clarification_dock(null);
            }
        });

        if (!self.isPopup) {
            frappe.call({
                method: 'logistics_wizard.api.get_rag_dashboard_metrics',
                args: { time_range: '7d', domain: 'all' },
                callback: function (r) {
                    if (r && r.message && r.message.success && r.message.data) {
                        const d = r.message.data;
                        const chunks = Number(d.active_chunks_count || d.live_chunks_count || 0).toLocaleString('vi-VN');
                        const docs = Number(d.corpus_docs_count || d.committed_docs_count || 0).toLocaleString('vi-VN');
                        self.$el('#copilot-rag-status-text, .lw-kb-status-link .lw-status-text').html(`<strong>RAG Corpus:</strong> ${chunks} Chunks (${docs} văn bản)`);
                    }
                }
            });
        }
    }

    on_tab_shown(options) {
        if (options && options.case_id && !this.is_attached('case', options.case_id)) {
            this.toggle_attachment({
                type: 'case',
                id: options.case_id,
                label: options.case_id,
                case_id: options.case_id,
            });
        }
        this.load_sessions_list();
        this.$el('.lw-copilot-textarea, #copilot-input-textarea').focus();
    }

    clear_active_timers() {
        if (this.activePollTimer) {
            clearInterval(this.activePollTimer);
            this.activePollTimer = null;
        }
        if (this.activeElapsedTimer) {
            clearInterval(this.activeElapsedTimer);
            this.activeElapsedTimer = null;
        }
    }

    /** Resolve Trade Case ID referenced by an assistant message before falling back to active session case. */
    resolve_case_for_message(msgId) {
        const payload = (msgId && this._msgPayloads && this._msgPayloads[msgId]) || {};
        if (payload.case_id) return String(payload.case_id);
        if (this.currentCaseId) return String(this.currentCaseId);
        const sources = Array.isArray(payload.sources) ? payload.sources : [];
        for (const s of sources) {
            const text = `${(s && s.title) || ''} ${(s && s.id) || ''}`;
            const m = text.match(/(?:^|[^A-Z-])((?:IMP|EXP|TC)-\d{4}-\d+)\b/i) || text.match(/\b((?:IMP|EXP|TC)-\d{4}-\d+)\b/i);
            if (m && m[1]) return m[1].toUpperCase();
        }
        const actions = Array.isArray(payload.suggested_actions) ? payload.suggested_actions : [];
        const withCase = actions.find(a => a && a.case_id);
        return withCase ? String(withCase.case_id) : '';
    }

    /** Resolve Shipment Tracking ID referenced by an assistant message for direct drill-down. */
    resolve_shipment_for_message(msgId) {
        const payload = (msgId && this._msgPayloads && this._msgPayloads[msgId]) || {};
        const sources = Array.isArray(payload.sources) ? payload.sources : [];
        for (const s of sources) {
            const sid = String((s && s.id) || '');
            if (sid.startsWith('trk-') && sid.length > 4) return sid.slice(4);
            const m = `${(s && s.title) || ''} ${sid}`.match(/\b(SHP-[A-Z0-9-]+)\b/i);
            if (m && m[1]) return m[1].toUpperCase();
        }
        const actions = Array.isArray(payload.suggested_actions) ? payload.suggested_actions : [];
        const shpAct = actions.find(a => a && a.doctype === 'Shipment Tracking' && a.name);
        return shpAct ? String(shpAct.name) : '';
    }

    bind_events() {
        const self = this;
        const $root = this.$root();
        const ns = this.ns;

        // Sidebar collapse toggle
        $root.off('click' + ns, '#copilot-btn-toggle-sidebar').on('click' + ns, '#copilot-btn-toggle-sidebar', function () {
            self.$el('.lw-copilot-container').toggleClass('sidebar-collapsed');
        });

        // "+" Attachment Popover Toggle
        $root.off('click' + ns, '.lw-btn-attach, #copilot-btn-attach').on('click' + ns, '.lw-btn-attach, #copilot-btn-attach', function (e) {
            e.stopPropagation();
            const $pop = self.$el('.lw-attach-popover, #copilot-attach-popover');
            const willOpen = !$pop.is(':visible');
            if (willOpen) {
                if (!self.attachmentOptions || (!self.attachmentOptions.cases.length && !self.attachmentOptions.shipments.length)) {
                    self.load_attachment_options();
                } else {
                    self.render_attach_popover();
                }
                $pop.fadeIn(120, () => self.$el('.lw-attach-search, #copilot-attach-search').focus());
                $(this).addClass('active');
            } else {
                $pop.fadeOut(100);
                $(this).removeClass('active');
            }
        });

        // Prevent clicks inside popover from closing it
        $root.off('click' + ns, '.lw-attach-popover, #copilot-attach-popover').on('click' + ns, '.lw-attach-popover, #copilot-attach-popover', function (e) {
            e.stopPropagation();
        });

        // Close attachment popover on outside click
        $(document).off('click' + ns).on('click' + ns, function () {
            self.$el('.lw-attach-popover, #copilot-attach-popover').fadeOut(100);
            self.$el('.lw-btn-attach, #copilot-btn-attach').removeClass('active');
        });

        // Attachment Popover Tab Switch
        $root.off('click' + ns, '.lw-attach-tab').on('click' + ns, '.lw-attach-tab', function () {
            self.attachTab = $(this).data('tab') || 'cases';
            self.$el('.lw-attach-tab').removeClass('active');
            $(this).addClass('active');
            self.render_attach_popover();
        });

        // Attachment Popover Search
        $root.off('input' + ns, '.lw-attach-search, #copilot-attach-search').on('input' + ns, '.lw-attach-search, #copilot-attach-search', function () {
            self.attachSearch = $(this).val() || '';
            self.render_attach_popover();
        });

        // Attachment Option Toggle
        $root.off('click' + ns, '.lw-attach-option').on('click' + ns, '.lw-attach-option', function () {
            try {
                const raw = $(this).attr('data-item');
                const item = JSON.parse(raw);
                self.toggle_attachment(item);
            } catch (e) {}
        });

        // Remove individual attachment chip
        $root.off('click' + ns, '.lw-attach-chip-rm').on('click' + ns, '.lw-attach-chip-rm', function () {
            const type = String($(this).data('type') || '');
            const id = String($(this).data('id') || '');
            self.toggle_attachment({ type, id });
        });

        // Clear all attachments
        $root.off('click' + ns, '.lw-attach-clear-all, #copilot-btn-clear-attachments').on('click' + ns, '.lw-attach-clear-all, #copilot-btn-clear-attachments', function () {
            self.attachments = [];
            self.currentCaseId = '';
            self.render_attachments_bar();
            self.render_attach_popover();
            self.update_session_badge();
        });

        // Antigravity Clarification Stepper: Switch question tabs & prev/next arrows
        $root.off('click' + ns, '.lw-ag-step-pill').on('click' + ns, '.lw-ag-step-pill', function () {
            self.clarifyStep = Number($(this).data('step') || 0);
            self.render_clarification_dock();
        });

        $root.off('click' + ns, '.lw-ag-nav-btn').on('click' + ns, '.lw-ag-nav-btn', function () {
            const dir = Number($(this).data('dir') || 0);
            if (!dir || !Array.isArray(self.clarifyState)) return;
            self.clarifyStep = Math.max(0, Math.min(self.clarifyStep + dir, self.clarifyState.length - 1));
            self.render_clarification_dock();
        });

        // Antigravity Clarification Stepper: Select numbered preset radio option
        $root.off('click' + ns, '.lw-ag-opt-row:not(.lw-ag-opt-other)').on('click' + ns, '.lw-ag-opt-row:not(.lw-ag-opt-other)', function () {
            const step = Number($(this).data('step') || 0);
            const val = String($(this).data('val') || '').trim();
            if (!Array.isArray(self.clarifyState) || !self.clarifyState[step] || !val) return;
            self.clarifyState[step].mode = 'preset';
            self.clarifyState[step].value = val;
            self.render_clarification_dock();

            // Auto-advance to next unanswered question if multi-question
            if (self.clarifyState.length > 1) {
                const nextUnanswered = self.clarifyState.findIndex((st, i) => i > step && !String(st.value || '').trim());
                if (nextUnanswered >= 0) {
                    setTimeout(() => {
                        self.clarifyStep = nextUnanswered;
                        self.render_clarification_dock();
                    }, 180);
                }
            }
        });

        // Clicking anywhere on "Khác" row focuses its inline input
        $root.off('click' + ns, '.lw-ag-opt-other').on('click' + ns, '.lw-ag-opt-other', function () {
            $(this).find('.lw-ag-other-input').focus();
        });

        // Typing into "Khác" inline input selects custom mode & activates unified bottom Send button
        $root.off('input' + ns, '.lw-ag-other-input').on('input' + ns, '.lw-ag-other-input', function () {
            const step = Number($(this).data('step') || 0);
            const val = String($(this).val() || '');
            if (!Array.isArray(self.clarifyState) || !self.clarifyState[step]) return;
            self.clarifyState[step].mode = 'other';
            self.clarifyState[step].value = val;
            self.$el('.lw-ag-opt-row').removeClass('is-selected');
            if (val.trim()) {
                $(this).closest('.lw-ag-opt-other').addClass('is-selected');
            }
            self.sync_send_button_state();
        });

        // Enter inside "Khác" input advances to next unanswered question or submits via unified Send flow
        $root.off('keydown' + ns, '.lw-ag-other-input').on('keydown' + ns, '.lw-ag-other-input', function (e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                const step = Number($(this).data('step') || 0);
                if (Array.isArray(self.clarifyState) && self.clarifyState.length > 1) {
                    const nextUnanswered = self.clarifyState.findIndex((st, i) => i !== step && !String(st.value || '').trim());
                    if (nextUnanswered >= 0) {
                        self.clarifyStep = nextUnanswered;
                        self.render_clarification_dock();
                        return;
                    }
                }
                self.submit_active_input();
            }
        });

        // Dismiss Clarification Dock via subtle close X
        $root.off('click' + ns, '.lw-clarify-close-x, #copilot-btn-force-new-q').on('click' + ns, '.lw-clarify-close-x, #copilot-btn-force-new-q', function () {
            self.forceNextNewQuestion = true;
            self.update_clarification_dock(null);
            self.$el('.lw-copilot-textarea, #copilot-input-textarea').focus();
        });

        // Cancel in-flight request UI unlock
        $root.off('click' + ns, '.lw-btn-cancel-req').on('click' + ns, '.lw-btn-cancel-req', function () {
            const $msg = $(this).closest('.lw-chat-message');
            self.clear_active_timers();
            self.activeRequestId = null;
            self.activeMsgId = null;
            $msg.find('.lw-chat-bubble').html(
                '<div class="lw-cancelled-note">Đã hủy chờ phản hồi trên giao diện. Bạn có thể gửi câu hỏi khác ngay bây giờ.</div>'
            );
            self.sync_send_button_state();
            self.$el('.lw-copilot-textarea, #copilot-input-textarea').focus();
        });

        // Expand/collapse source excerpts drawer inside a message
        $root.off('click' + ns, '.lw-btn-toggle-excerpts, .lw-inline-cite-more').on('click' + ns, '.lw-btn-toggle-excerpts, .lw-inline-cite-more', function () {
            const $bubble = $(this).closest('.lw-chat-bubble');
            const $drawer = $bubble.find('.lw-sources-excerpts-panel');
            if ($drawer.length) {
                $drawer.slideToggle(180);
                const $btn = $bubble.find('.lw-btn-toggle-excerpts');
                const expanded = $btn.attr('data-expanded') === '1';
                $btn.attr('data-expanded', expanded ? '0' : '1');
                $btn.toggleClass('is-open', !expanded);
            }
        });

        // Open Knowledge Graph from HS candidate card or toolbar
        $root.off('click' + ns, '.lw-btn-open-graph, .btn-copilot-view-graph').on('click' + ns, '.lw-btn-open-graph, .btn-copilot-view-graph', function () {
            if (self.isPopup) $('#logistics-ai-drawer').fadeOut(150);
            window.location.href = '/desk/logistics-wizard/rag-knowledge-base#graph';
        });

        // Open RAG Knowledge Base from toolbar
        $root.off('click' + ns, '.btn-copilot-view-kb').on('click' + ns, '.btn-copilot-view-kb', function () {
            if (self.isPopup) $('#logistics-ai-drawer').fadeOut(150);
            window.location.href = '/desk/logistics-wizard/rag-knowledge-base#knowledge';
        });

        // Starter Cards Click
        $root.off('click' + ns, '.lw-starter-card').on('click' + ns, '.lw-starter-card', function () {
            let prompt = String($(this).data('prompt') || $(this).find('.lw-card-title').text().trim());
            const cid = self.currentCaseId;
            if (cid && prompt.includes('hồ sơ hiện tại')) {
                prompt = `Phân tích sai lệch chi phí thực tế của ${cid}`;
            }
            self.$el('.lw-copilot-textarea, #copilot-input-textarea').val(prompt);
            self.send_message(prompt);
        });

        // Unified Send Button Click (sends clarification answers and/or main textarea)
        $root.off('click' + ns, '.lw-copilot-send-btn, #copilot-btn-send').on('click' + ns, '.lw-copilot-send-btn, #copilot-btn-send', function () {
            self.submit_active_input();
        });

        // Auto-expanding textarea & Enter key to send (Shift+Enter newline)
        $root.off('input' + ns, '.lw-copilot-textarea, #copilot-input-textarea').on('input' + ns, '.lw-copilot-textarea, #copilot-input-textarea', function () {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 160) + 'px';
            self.sync_send_button_state();
        });

        $root.off('keydown' + ns, '.lw-copilot-textarea, #copilot-input-textarea').on('keydown' + ns, '.lw-copilot-textarea, #copilot-input-textarea', function (e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                self.submit_active_input();
            }
        });

        // New Chat / Isolated Fresh Draft (lazy DB creation on first sent message so repeated clicks never create duplicate empty sessions)
        $root.off('click' + ns, '.lw-btn-new-chat, .lw-btn-new-chat-icon, #copilot-btn-new-chat, #copilot-btn-clear').on('click' + ns, '.lw-btn-new-chat, .lw-btn-new-chat-icon, #copilot-btn-new-chat, #copilot-btn-clear', function () {
            self.start_fresh_draft();
            if (self.isPopup && typeof self.onSessionSelected === 'function') {
                self.onSessionSelected(null);
            }
        });

        // Real Session Selection (loads persisted isolated session from MariaDB)
        $root.off('click' + ns, '.lw-session-item').on('click' + ns, '.lw-session-item', function (e) {
            if ($(e.target).closest('.lw-session-del-btn').length) return;
            const sid = $(this).data('session-id');
            self.clear_active_timers();
            self.activeRequestId = null;
            self.activeMsgId = null;
            self.$el('.lw-session-item').removeClass('active');
            $(this).addClass('active');
            if (sid) {
                self.sessionId = sid;
                self.load_session_history(null, sid);
            } else {
                const prompt = $(this).data('prompt') || $(this).find('.lw-session-title').text().trim();
                self.load_session_sample(prompt);
            }
            if (self.isPopup && typeof self.onSessionSelected === 'function') {
                self.onSessionSelected(sid || null);
            }
        });

        // Delete persisted session
        $root.off('click' + ns, '.lw-session-del-btn').on('click' + ns, '.lw-session-del-btn', function (e) {
            e.stopPropagation();
            const sid = $(this).data('session-id');
            if (!sid) return;
            frappe.call({
                method: 'logistics_wizard.api.delete_copilot_session',
                args: { session_id: sid },
                callback: function (r) {
                    if (r && r.message && r.message.success) {
                        if (self.sessionId === sid) {
                            self.start_fresh_draft();
                        }
                        self.load_sessions_list();
                    }
                }
            });
        });

        // Session Search Filter (debounced server/local search)
        let searchTimer = null;
        $root.off('input' + ns, '.lw-copilot-search-input, #copilot-session-search').on('input' + ns, '.lw-copilot-search-input, #copilot-session-search', function () {
            const q = $(this).val().trim();
            clearTimeout(searchTimer);
            searchTimer = setTimeout(() => self.load_sessions_list(q), 240);
        });

        // Toggle Thinking Block Accordion
        $root.off('click' + ns, '.lw-thinking-header').on('click' + ns, '.lw-thinking-header', function () {
            $(this).next('.lw-thinking-content').slideToggle(180);
            $(this).toggleClass('is-open');
        });

        // Copy Message
        $root.off('click' + ns, '.btn-copilot-copy').on('click' + ns, '.btn-copilot-copy', function () {
            const text = $(this).closest('.lw-chat-bubble').find('.lw-chat-text').text();
            if (navigator.clipboard) {
                navigator.clipboard.writeText(text);
                frappe.show_alert({ message: __('Đã sao chép câu trả lời vào clipboard!'), indicator: 'green' });
            }
        });

        // Navigate to Cost Dashboard
        $root.off('click' + ns, '.btn-copilot-view-cost').on('click' + ns, '.btn-copilot-view-cost', function () {
            const targetCase = self.resolve_case_for_message($(this).attr('data-msg-id'));
            if (targetCase) {
                try { if (typeof sessionStorage !== 'undefined') sessionStorage.setItem('lw_active_case_id', targetCase); } catch (_) {}
            }
            if (self.isPopup) $('#logistics-ai-drawer').fadeOut(150);
            if (typeof frappe !== 'undefined' && frappe.set_route) {
                if (targetCase) frappe.route_options = { case_id: targetCase, tab: 'cost' };
                frappe.set_route('trade-cost-dashboard');
            } else if (self.wrapper && self.wrapper.unifiedHub) {
                self.wrapper.unifiedHub.switch_tab('cost', { case_id: targetCase });
            }
        });

        // Navigate to Tracking Hub
        $root.off('click' + ns, '.btn-copilot-view-tracking').on('click' + ns, '.btn-copilot-view-tracking', function () {
            const targetShipment = self.resolve_shipment_for_message($(this).attr('data-msg-id'));
            if (self.isPopup) $('#logistics-ai-drawer').fadeOut(150);
            if (typeof frappe !== 'undefined' && frappe.set_route) {
                if (targetShipment) frappe.route_options = { shipment: targetShipment, tab: 'tracking' };
                frappe.set_route('shipment-tracking-hub');
            } else if (self.wrapper && self.wrapper.unifiedHub) {
                self.wrapper.unifiedHub.switch_tab('tracking', targetShipment ? { shipment_id: targetShipment } : undefined);
            }
        });

        // Analytics NLQ Export CSV
        $root.off('click' + ns, '.btn-copilot-export-csv').on('click' + ns, '.btn-copilot-export-csv', function () {
            const mId = $(this).attr('data-msg-id');
            const payload = (self._msgPayloads && self._msgPayloads[mId] && self._msgPayloads[mId].nlq_payload) || {};
            const dataRows = (payload.groups && payload.groups.length) ? payload.groups : (payload.rows || []);
            if (!dataRows.length) {
                frappe.show_alert({ message: __('Không có dữ liệu bảng để xuất CSV.'), indicator: 'orange' });
                return;
            }
            const cols = Object.keys(dataRows[0]);
            const csvCell = v => '"' + String(v == null ? '' : v).replace(/"/g, '""') + '"';
            const lines = [cols.map(csvCell).join(',')];
            dataRows.forEach(r => lines.push(cols.map(c => csvCell(r[c])).join(',')));
            const blob = new Blob(['\uFEFF' + lines.join('\n')], { type: 'text/csv;charset=utf-8;' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `${String(payload.doctype || 'analytics').toLowerCase().replace(/\s+/g, '_')}_export.csv`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
            frappe.show_alert({ message: __('Đã xuất file CSV thành công!'), indicator: 'green' });
        });

        // Analytics NLQ Open Filtered List
        $root.off('click' + ns, '.btn-copilot-open-nlq-list').on('click' + ns, '.btn-copilot-open-nlq-list', function () {
            const mId = $(this).attr('data-msg-id');
            const payload = (self._msgPayloads && self._msgPayloads[mId] && self._msgPayloads[mId].nlq_payload) || {};
            if (!payload.doctype || typeof frappe === 'undefined' || !frappe.set_route) return;
            const routeFilters = {};
            const rawFilters = (payload.query_plan && payload.query_plan.filters) || [];
            rawFilters.forEach(f => {
                if (!f || !f.field) return;
                if (f.op === '=' || !f.op) {
                    routeFilters[f.field] = f.value;
                } else {
                    routeFilters[f.field] = [f.op, f.value];
                }
            });
            frappe.route_options = routeFilters;
            if (self.isPopup) $('#logistics-ai-drawer').fadeOut(150);
            frappe.set_route('List', payload.doctype);
        });

        // Verified Business AI Apply-Action inside Copilot Chat
        $root.off('click' + ns, '.btn-copilot-apply-ba').on('click' + ns, '.btn-copilot-apply-ba', async function () {
            const $btn = $(this);
            const mId = $btn.attr('data-msg-id');
            const actId = $btn.attr('data-action-id');
            const ba = (self._msgPayloads && self._msgPayloads[mId] && self._msgPayloads[mId].business_analysis) || {};
            const analysisId = $btn.attr('data-analysis-id') || ba.analysis_id;
            if (!analysisId || !actId) return;
            $btn.prop('disabled', true);
            try {
                const res = await new Promise((resolve, reject) => {
                    frappe.call({
                        method: 'logistics_wizard.copilot_engine.business_tasks.prepare_action',
                        args: { analysis_id: analysisId, action_id: actId },
                        type: 'POST',
                        callback: r => (r && r.message && !r.exc) ? resolve(r.message) : reject(new Error('Không xác minh được điều kiện áp dụng.')),
                        error: err => reject(new Error((err && err.responseJSON && err.responseJSON.exception) || 'Đề xuất hết hạn hoặc dữ liệu đã thay đổi.'))
                    });
                });
                if (self.isPopup) $('#logistics-ai-drawer').fadeOut(150);
                await frappe.require('business_ai.bundle.js');
                await window.LogisticsBusinessAI.execute(res);
            } catch (err) {
                frappe.msgprint(frappe.utils.escape_html(err.message || 'Không thể thực thi đề xuất.'));
            } finally {
                $btn.prop('disabled', false);
            }
        });

        // Specialist Suggested Action inside Copilot Chat (Draft-First)
        $root.off('click' + ns, '.btn-copilot-suggested-action').on('click' + ns, '.btn-copilot-suggested-action', async function () {
            const $btn = $(this);
            const mId = $btn.attr('data-msg-id');
            const idx = Number($btn.attr('data-idx'));
            const list = (self._msgPayloads && self._msgPayloads[mId] && self._msgPayloads[mId].suggested_actions) || [];
            const act = list[idx];
            if (!act) return;
            if (act.kind === 'new_action') {
                await frappe.require('exception_operations.bundle.js');
                if (self.isPopup) $('#logistics-ai-drawer').fadeOut(150);
                window.LogisticsExceptionUI.newAction(act.case_id || self.currentCaseId || '', null, {
                    action_title: act.action_title || '',
                    department: act.department || 'Logistics',
                    priority: act.priority || 'Medium',
                    notes: act.notes || ''
                });
            } else if (act.kind === 'open_form' && act.doctype && act.name) {
                if (self.isPopup) $('#logistics-ai-drawer').fadeOut(150);
                frappe.set_route('Form', act.doctype, act.name);
            } else if (act.kind === 'open_doc_checklist' && act.case_id) {
                TradeCaseOverviewController.prototype.open_ai_document_checklist_dialog.call({ load_case: null }, act.case_id);
            } else if (act.kind === 'open_customs_draft' && act.case_id) {
                TradeCaseOverviewController.prototype.open_ai_customs_draft_dialog.call({ load_case: null }, act.case_id);
            }
        });
    }

    send_message(prompt) {
        if (!prompt || this.activeRequestId) return;

        this.$el('.lw-copilot-welcome-box').hide();
        this.$el('.lw-attach-popover, #copilot-attach-popover').hide();
        this.$el('.lw-btn-attach, #copilot-btn-attach').removeClass('active');
        this.$el('.lw-copilot-textarea, #copilot-input-textarea').val('').css('height', 'auto');
        this.$el('.lw-copilot-send-btn, #copilot-btn-send').prop('disabled', true);

        const forcedAction = this.forceNextNewQuestion ? 'NEW_QUESTION' : undefined;
        this.forceNextNewQuestion = false;

        // 1. Render User Message with crisp user initial avatar + attached context badges
        const userInit = frappe.utils.escape_html(this.get_user_initial());
        const attPillsHtml = this.attachments.length
            ? `<div class="lw-user-attach-row">${this.attachments.map(a => `<span class="lw-user-attach-pill">${frappe.utils.escape_html(a.label)}</span>`).join('')}</div>`
            : '';
        const userHtml = `
            <div class="lw-chat-message lw-chat-user">
                <div class="lw-chat-avatar" title="Người dùng">${userInit}</div>
                <div class="lw-chat-bubble">
                    ${attPillsHtml}
                    ${this.render_user_message_html(prompt)}
                </div>
            </div>
        `;
        const $history = this.$el('.lw-copilot-chat-history, #copilot-chat-history');
        $history.append(userHtml);
        this.scroll_to_bottom();

        // 2. Render Assistant Placeholder with 4-Step Progress Stepper + Elapsed Timer + Cancel Button
        const self = this;
        const msgId = `${self.isPopup ? 'pop' : 'ai'}-msg-${Date.now()}-${Math.random().toString(36).slice(2, 5)}`;
        const requestId = `${self.isPopup ? 'preq' : 'req'}-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`;
        self.activeRequestId = requestId;
        self.activeMsgId = msgId;
        const startedAt = Date.now();

        const placeholderHtml = `
            <div class="lw-chat-message lw-chat-assistant" id="${msgId}">
                <div class="lw-chat-avatar">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                        <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
                    </svg>
                </div>
                <div class="lw-chat-bubble">
                    <div class="lw-live-stepper" data-route="PENDING">
                        <div class="lw-step-node active"><span class="lw-step-dot">1</span><span>Định tuyến</span></div>
                        <div class="lw-step-line"></div>
                        <div class="lw-step-node"><span class="lw-step-dot">2</span><span>Xử lý</span></div>
                        <div class="lw-step-line"></div>
                        <div class="lw-step-node"><span class="lw-step-dot">3</span><span>Tổng hợp</span></div>
                    </div>
                    <div class="lw-thinking-block">
                        <div class="lw-thinking-header">
                            <span class="lw-spin-dot"></span>
                            <span class="lw-thinking-title-txt">Đang phân tích ý định & định tuyến...</span>
                            <span class="lw-elapsed-badge" style="margin-left:auto;">00:00</span>
                            <button type="button" class="lw-btn-cancel-req" title="Hủy chờ">Hủy</button>
                        </div>
                        <div class="lw-live-progress-log" style="font-size: 11.5px; color: #475569; padding: 6px 12px 8px; line-height: 1.55;"></div>
                    </div>
                </div>
            </div>
        `;
        $history.append(placeholderHtml);
        self.scroll_to_bottom();

        self.clear_active_timers();
        self.activeElapsedTimer = setInterval(function () {
            if (self.activeRequestId !== requestId) return;
            const sec = Math.floor((Date.now() - startedAt) / 1000);
            const mm = String(Math.floor(sec / 60)).padStart(2, '0');
            const ss = String(sec % 60).padStart(2, '0');
            self.$el(`#${msgId} .lw-elapsed-badge`).text(`${mm}:${ss}`);
        }, 1000);

        // 3. Call backend API with Redis progress polling fallback
        let renderedSteps = 0;
        if (typeof frappe !== 'undefined' && frappe.call) {
            self.activePollTimer = setInterval(function () {
                if (self.activeRequestId !== requestId) {
                    self.clear_active_timers();
                    return;
                }
                frappe.call({
                    method: 'logistics_wizard.api.get_copilot_progress',
                    args: { request_id: requestId },
                    silent: true,
                    callback: function (pr) {
                        if (self.activeRequestId !== requestId) return;
                        const steps = (pr && pr.message && Array.isArray(pr.message.steps)) ? pr.message.steps : [];
                        if (steps.length > renderedSteps) {
                            const $msg = self.$el(`#${msgId}`);
                            const $log = $msg.find('.lw-live-progress-log');
                            for (let i = renderedSteps; i < steps.length; i++) {
                                const st = steps[i].step || '';
                                if (st) {
                                    $msg.find('.lw-thinking-header span.lw-thinking-title-txt').text(st);
                                    self.update_live_stepper($msg, st, steps[i].stage || '', steps[i].route || '');
                                    if ($log.length && !$log.text().includes(st)) {
                                        $log.append(`<div>• ${frappe.utils.escape_html(st)}</div>`);
                                    }
                                }
                            }
                            renderedSteps = steps.length;
                            self.scroll_to_bottom();
                        }
                    }
                });
            }, 1200);

            frappe.call({
                method: 'logistics_wizard.api.ask_ai_copilot',
                args: {
                    query: prompt,
                    case_id: self.currentCaseId || undefined,
                    session_id: self.sessionId || undefined,
                    request_id: requestId,
                    forced_action: forcedAction,
                    attachments: self.attachments.length ? JSON.stringify(self.attachments) : undefined
                },
                callback: function (r) {
                    if (self.activeRequestId !== requestId) return;
                    self.clear_active_timers();
                    self.activeRequestId = null;
                    self.activeMsgId = null;
                    if (r && r.message && r.message.success) {
                        if (r.message.session_id) {
                            self.sessionId = r.message.session_id;
                        }
                        if (r.message.case_id) {
                            self.currentCaseId = r.message.case_id;
                        }
                        self.update_session_badge();
                        self.render_assistant_response(msgId, r.message);
                        self.update_clarification_dock({
                            active_question: r.message.active_question || prompt,
                            pending_questions: r.message.pending_questions || []
                        });
                        self.load_sessions_list();
                        if (typeof self.onSessionLoaded === 'function') {
                            self.onSessionLoaded({
                                session_id: self.sessionId,
                                session_title: prompt,
                                case_id: self.currentCaseId || '',
                            });
                        }
                    } else {
                        const err = (r && r.message && r.message.error) || 'Lỗi xử lý câu hỏi từ hệ thống';
                        self.$el(`#${msgId} .lw-chat-bubble`).html(`<span style="color:#ef4444;">Lỗi: ${frappe.utils.escape_html(err)}</span>`);
                    }
                    self.sync_send_button_state();
                    self.scroll_to_bottom();
                },
                error: function () {
                    if (self.activeRequestId !== requestId) return;
                    self.clear_active_timers();
                    self.activeRequestId = null;
                    self.activeMsgId = null;
                    self.$el(`#${msgId} .lw-chat-bubble`).html(`<span style="color:#ef4444;">Lỗi kết nối API</span>`);
                    self.sync_send_button_state();
                    self.scroll_to_bottom();
                }
            });
        } else {
            self.clear_active_timers();
            self.activeRequestId = null;
            self.activeMsgId = null;
            setTimeout(() => {
                self.generate_fallback_response(msgId, prompt);
                self.sync_send_button_state();
            }, 500);
        }
    }

    normalize_sources_for_ui(rawSources) {
        if (!Array.isArray(rawSources) || !rawSources.length) return [];
        const grouped = {};
        const order = [];
        rawSources.forEach((s, idx) => {
            if (!s || typeof s !== 'object') return;
            const title = String(s.title || '').trim();
            let docName = String(s.document || '').trim();
            if (!docName && title) {
                const mDoc = title.match(/([A-Za-z0-9._\-\s]+\.pdf)/i);
                if (mDoc) docName = mDoc[1].trim();
            }
            let page = s.page !== undefined && s.page !== null ? Number(s.page) : null;
            if (!page && title) {
                const mPg = title.match(/trang\s*(?:PDF)?\s*(\d+)/i);
                if (mPg) page = Number(mPg[1]);
            }
            const pdfUrl = s.pdf_url || (docName && docName.toLowerCase().endsWith('.pdf')
                ? `/api/method/logistics_wizard.api.get_rag_source_pdf?doc=${encodeURIComponent(docName)}${page ? '#page=' + page : ''}`
                : '');
            const key = docName ? `${docName}::p${page || 0}` : (title || `src-${idx}`);
            const labels = Array.isArray(s.labels) ? [...s.labels] : (s.label ? [String(s.label)] : []);
            const excerpts = Array.isArray(s.excerpts) && s.excerpts.length
                ? s.excerpts
                : (s.snippet ? [{ label: s.label || '', code: s.code || '', snippet: s.snippet }] : []);

            if (!grouped[key]) {
                order.push(key);
                grouped[key] = {
                    title: docName && page ? `${docName} · Tr. ${page}` : (docName || title || 'Nguồn tham chiếu'),
                    document: docName,
                    page: page,
                    pdf_url: pdfUrl,
                    labels: labels,
                    excerpts: [...excerpts],
                    snippet: s.snippet || (excerpts[0] && excerpts[0].snippet) || ''
                };
            } else {
                const cur = grouped[key];
                labels.forEach(lb => { if (lb && !cur.labels.includes(lb)) cur.labels.push(lb); });
                excerpts.forEach(ex => {
                    if (!cur.excerpts.some(e => e.label === ex.label && e.snippet === ex.snippet)) {
                        cur.excerpts.push(ex);
                    }
                });
                if (!cur.pdf_url && pdfUrl) cur.pdf_url = pdfUrl;
            }
        });
        return order.map(k => grouped[k]);
    }

    format_model_label(llmObj) {
        if (!llmObj || !llmObj.model) return '';
        const m = String(llmObj.model);
        if (m.includes('gemini-4-hydrogen')) return 'Gemini 4 Hydrogen';
        if (m.includes('gemini-4-neon')) return 'Gemini 4 Neon';
        if (m.includes('gemini-3.5-flash-lite')) return 'Gemini 3.5 Flash Lite';
        if (m.includes('gemini-3.8')) return 'Gemini 3.8 Flash';
        return m;
    }

    render_assistant_response(msgId, data) {
        const routeStyles = {
            DIRECT_CHAT: { bg: '#e0f2fe', color: '#0369a1', label: 'Direct Chat' },
            ERP_DATA: { bg: '#d1fae5', color: '#047857', label: 'ERPNext MariaDB' },
            DEEP_RAG: { bg: '#fef3c7', color: '#b45309', label: 'DeepRAG + Apache AGE' },
            HYBRID_ERP_RAG: { bg: '#dbeafe', color: '#1d4ed8', label: 'Hybrid ERP + DeepRAG' },
        };
        const groupedSources = this.normalize_sources_for_ui(data.sources || []);
        const totalChunks = groupedSources.reduce((acc, s) => acc + Math.max(1, (s.excerpts || []).length), 0);
        const pdfSourcesCount = groupedSources.filter(s => !!s.pdf_url).length;
        const erpSourcesCount = groupedSources.length - pdfSourcesCount;

        const icoPdf = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>';
        const icoDb = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"></ellipse><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"></path><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"></path></svg>';
        const icoChev = '<svg class="lw-chev-svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 12 15 18 9"></polyline></svg>';

        const agentLabelsVi = {
            tracking_agent: 'Vận tải',
            costing_agent: 'Chi phí',
            warehouse_agent: 'Kho',
            exception_agent: 'Sự cố',
            document_agent: 'Chứng từ',
            customs_drafter: 'VNACCS',
            case_agent: 'Hồ sơ',
            analytics_agent: 'Phân tích NLQ',
            deep_rag: 'DeepRAG',
        };
        const rawAgents = Array.isArray(data.agents_used) && data.agents_used.length
            ? data.agents_used
            : (data.agent_used && data.agent_used !== 'orchestrator' ? [data.agent_used] : []);
        const agentNames = rawAgents.map(a => agentLabelsVi[a] || a);
        const agentPillHtml = agentNames.length
            ? agentNames.map(name =>
                `<span class="lw-agent-pill" style="background:#f1f5f9;color:#0f172a;border:1px solid #cbd5e1;padding:2px 8px;border-radius:999px;font-weight:600;font-size:11px;">${frappe.utils.escape_html(name)}</span>`
            ).join('')
            : '';

        let metaBarHtml = '';
        if (data.route) {
            const st = routeStyles[data.route] || { bg: '#f1f5f9', color: '#334155', label: data.route };
            const confTxt = data.route_confidence ? ` • ${Math.round(Number(data.route_confidence) * 100)}%` : '';
            const metaParts = [];
            if (data.turn_action === 'FOLLOW_UP') metaParts.push('Nối tiếp ngữ cảnh');
            if (data.route === 'DEEP_RAG' || data.route === 'HYBRID_ERP_RAG') {
                if (data.cache_hit) {
                    metaParts.push(pdfSourcesCount > 0 ? `Đã truy xuất RAG (${pdfSourcesCount} trang PDF · Cache)` : 'Đã truy xuất RAG (Cache)');
                } else if (pdfSourcesCount > 0) {
                    metaParts.push(`Đã truy xuất RAG (${pdfSourcesCount} trang PDF)`);
                }
            } else if (data.cache_hit) {
                metaParts.push('Redis Cache');
            }
            const modelLbl = this.format_model_label(data.llm);
            if (modelLbl) metaParts.push(modelLbl);
            if (data.elapsed_ms) {
                metaParts.push(data.elapsed_ms < 1000 ? `${Math.round(data.elapsed_ms)}ms` : `${(data.elapsed_ms / 1000).toFixed(1)}s`);
            }
            metaBarHtml = `
                <div class="lw-meta-bar">
                    <span class="lw-route-pill" style="background:${st.bg};color:${st.color};">
                        ${frappe.utils.escape_html(st.label)}${frappe.utils.escape_html(confTxt)}
                    </span>
                    ${agentPillHtml}
                    <span class="lw-meta-details">${frappe.utils.escape_html(metaParts.join(' · '))}</span>
                </div>
            `;
        }

        let thinkingHtml = '';
        if (data.thinking) {
            thinkingHtml = `
                <div class="lw-thinking-block">
                    <div class="lw-thinking-header">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#0284c7" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline></svg>
                        <span>Quá trình suy luận & định tuyến (Hoàn tất)</span>
                        <span style="margin-left:auto;display:inline-flex;">${icoChev}</span>
                    </div>
                    <div class="lw-thinking-content" style="display: none;">
                        <pre style="margin: 0; background: transparent; border: none; font-size: 11.5px; color: #475569; padding: 0; white-space: pre-wrap; font-family: monospace;">${frappe.utils.escape_html(data.thinking)}</pre>
                    </div>
                </div>
            `;
        }

        let sourcesHtml = '';
        if (groupedSources.length) {
            const topPills = groupedSources.slice(0, 4).map(s => {
                const countBadge = s.excerpts.length > 1 ? ` <span class="lw-src-cnt">${s.excerpts.length}</span>` : '';
                const tip = frappe.utils.escape_html(s.snippet || s.title);
                if (s.pdf_url) {
                    return `<a class="lw-source-pill lw-source-pill-pdf" href="${frappe.utils.escape_html(s.pdf_url)}" target="_blank" rel="noopener" title="Mở PDF gốc đúng trang · ${tip}">${icoPdf} ${frappe.utils.escape_html(s.title)}${countBadge} <span class="lw-src-ext">↗</span></a>`;
                }
                return `<span class="lw-source-pill" title="${tip}">${icoDb} ${frappe.utils.escape_html(s.title)}${countBadge}</span>`;
            }).join('');

            const moreCount = groupedSources.length - 4;
            const unitText = (pdfSourcesCount > 0 && erpSourcesCount === 0) ? 'trang' : 'nguồn';
            const sourcesLabel = (pdfSourcesCount > 0 && erpSourcesCount === 0)
                ? `Căn cứ (${groupedSources.length} trang PDF):`
                : (pdfSourcesCount === 0
                    ? `Căn cứ (${groupedSources.length} nguồn ERP):`
                    : `Căn cứ (${groupedSources.length} nguồn):`);
            const toggleLabel = moreCount > 0
                ? `+${moreCount} ${unitText} khác & trích đoạn`
                : `Xem trích đoạn (${totalChunks})`;

            const excerptRows = groupedSources.map(s => {
                const pdfBtn = s.pdf_url
                    ? `<a class="lw-excerpt-pdf-btn" href="${frappe.utils.escape_html(s.pdf_url)}" target="_blank" rel="noopener">${icoPdf} Mở PDF${s.page ? ' trang ' + s.page : ''} ↗</a>`
                    : '';
                const fallbackSnippet = s.pdf_url ? 'Trích dẫn từ tài liệu pháp lý gốc.' : 'Dữ liệu truy xuất từ ERPNext.';
                const quotesHtml = (s.excerpts && s.excerpts.length ? s.excerpts : [{ label: '', snippet: s.snippet }]).map(ex => `
                    <div class="lw-excerpt-quote">
                        ${ex.label ? `<span class="lw-excerpt-lbl">[${frappe.utils.escape_html(ex.label)}]</span>` : ''}
                        ${ex.code ? `<code class="lw-excerpt-code">${frappe.utils.escape_html(ex.code)}</code>` : ''}
                        <span>${frappe.utils.escape_html(ex.snippet || fallbackSnippet)}</span>
                    </div>
                `).join('');
                return `
                    <div class="lw-excerpt-item">
                        <div class="lw-excerpt-head">
                            <span class="lw-excerpt-title">${frappe.utils.escape_html(s.title)}</span>
                            ${pdfBtn}
                        </div>
                        ${quotesHtml}
                    </div>
                `;
            }).join('');

            sourcesHtml = `
                <div class="lw-chat-sources-wrap">
                    <div class="lw-chat-sources">
                        <span class="lw-sources-label">${frappe.utils.escape_html(sourcesLabel)}</span>
                        ${topPills}
                        <button type="button" class="lw-btn-toggle-excerpts" data-expanded="0">
                            <span>${frappe.utils.escape_html(toggleLabel)}</span> ${icoChev}
                        </button>
                    </div>
                    <div class="lw-sources-excerpts-panel" style="display:none;">
                        ${excerptRows}
                    </div>
                </div>
            `;
        }

        // Only keep relevant ERP navigation shortcuts for ERP_DATA/HYBRID_ERP_RAG (no redundant Copy / Graph / KB buttons)
        const icoCost = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="1" x2="12" y2="23"></line><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path></svg>';
        const icoShip = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 21c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1 .6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1"></path><path d="M19.38 20A11.6 11.6 0 0 0 21 14l-9-4-9 4c0 2.9.94 5.34 2.81 7.76"></path></svg>';

        this._msgPayloads = this._msgPayloads || {};
        this._msgPayloads[msgId] = data;

        const actionBtns = [];
        if (data.nlq_payload && ((data.nlq_payload.groups && data.nlq_payload.groups.length) || (data.nlq_payload.rows && data.nlq_payload.rows.length))) {
            actionBtns.push(`<button type="button" class="lw-chat-action-btn btn-copilot-export-csv" data-msg-id="${msgId}"><i class="fa fa-download"></i> Xuất CSV</button>`);
            if (data.nlq_payload.doctype) {
                actionBtns.push(`<button type="button" class="lw-chat-action-btn btn-copilot-open-nlq-list" data-msg-id="${msgId}"><i class="fa fa-list"></i> Mở danh sách ${frappe.utils.escape_html(data.nlq_payload.doctype)}</button>`);
            }
        }
        if (data.route === 'ERP_DATA' || data.route === 'HYBRID_ERP_RAG') {
            actionBtns.push(`<button type="button" class="lw-chat-action-btn btn-copilot-view-cost" data-msg-id="${msgId}">${icoCost} Bảng chi phí</button>`);
            actionBtns.push(`<button type="button" class="lw-chat-action-btn btn-copilot-view-tracking" data-msg-id="${msgId}">${icoShip} Tra cứu hành trình</button>`);
        }

        const actionsHtml = actionBtns.length ? `<div class="lw-chat-actions">${actionBtns.join('')}</div>` : '';

        let applyCardHtml = '';
        const baList = (Array.isArray(data.business_analyses) && data.business_analyses.length)
            ? data.business_analyses
            : (data.business_analysis && data.business_analysis.analysis_id ? [data.business_analysis] : []);
        const baRows = [];
        baList.forEach(baItem => {
            if (!baItem || !baItem.analysis_id) return;
            const list = Array.isArray(baItem.actions)
                ? baItem.actions.filter(a => a && !String(a.id || '').startsWith('nav:'))
                : [];
            const domainBadge = (baList.length > 1 && baItem.label_vi)
                ? `<span style="display:inline-block;margin-right:6px;padding:1px 6px;border-radius:4px;background:#e2e8f0;color:#334155;font-size:11px;font-weight:600;">${frappe.utils.escape_html(baItem.label_vi)}</span>`
                : '';
            list.forEach(a => {
                baRows.push(`
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;padding:7px 10px;background:#ffffff;border:1px solid #cbd5e1;border-radius:6px;margin-top:6px;">
                        <div style="font-size:12.5px;color:#0f172a;">${domainBadge}<strong>${frappe.utils.escape_html(a.label || '')}</strong>${a.reason ? `<div style="font-size:11.5px;color:#475569;margin-top:2px;">${frappe.utils.escape_html(a.reason)}</div>` : ''}</div>
                        <button type="button" class="btn btn-xs btn-primary btn-copilot-apply-ba" data-msg-id="${msgId}" data-analysis-id="${frappe.utils.escape_html(baItem.analysis_id)}" data-action-id="${frappe.utils.escape_html(a.id)}" ${a.blocked ? 'disabled' : ''} style="white-space:nowrap;">Áp dụng đề xuất</button>
                    </div>
                `);
            });
        });
        if (baRows.length) {
            applyCardHtml = `
                <div class="lw-chat-apply-panel" style="margin-top:10px;padding:10px 12px;background:#f0fdfa;border:1px solid #99f6e4;border-radius:8px;">
                    <div style="font-size:12px;font-weight:700;color:#0f766e;"><i class="fa fa-check-circle-o"></i> Đề xuất xử lý có thể áp dụng (Xác minh máy chủ)</div>
                    ${baRows.join('')}
                </div>
            `;
        }

        let quickActionsHtml = '';
        if (Array.isArray(data.suggested_actions) && data.suggested_actions.length) {
            const btns = data.suggested_actions.map((sa, idx) =>
                `<button type="button" class="btn btn-xs btn-default btn-copilot-suggested-action" data-msg-id="${msgId}" data-idx="${idx}" style="background:#ffffff;border-color:#94a3b8;color:#0f172a;"><i class="fa fa-magic"></i> ${frappe.utils.escape_html(sa.label || 'Áp dụng')}</button>`
            ).join('');
            quickActionsHtml = `
                <div class="lw-chat-apply-panel" style="margin-top:10px;padding:10px 12px;background:#f0fdfa;border:1px solid #99f6e4;border-radius:8px;">
                    <div style="font-size:12px;font-weight:700;color:#0f766e;margin-bottom:6px;"><i class="fa fa-hand-pointer-o"></i> Thao tác nhanh từ đề xuất AI (Chưa tự lưu DB)</div>
                    <div style="display:flex;gap:6px;flex-wrap:wrap;">${btns}</div>
                </div>
            `;
        }

        const finalBubbleHtml = `
            ${metaBarHtml}
            ${thinkingHtml}
            <div class="lw-chat-text">${data.answer || ''}</div>
            ${applyCardHtml}
            ${quickActionsHtml}
            ${sourcesHtml}
            ${actionsHtml}
        `;

        this.$el(`#${msgId} .lw-chat-bubble`).html(finalBubbleHtml);
        this.scroll_to_bottom();
    }

    generate_fallback_response(msgId, prompt) {
        const caseId = this.currentCaseId || 'TC-2026-00010';
        const finalHtml = `
            <div class="lw-chat-text">
                <p>Hệ thống Logistics Wizard đã kết nối với hồ sơ <strong>${frappe.utils.escape_html(caseId)}</strong> và cơ sở tri thức RAG.</p>
            </div>
        `;
        this.$el(`#${msgId} .lw-chat-bubble`).html(finalHtml);
        this.scroll_to_bottom();
    }

    scroll_to_bottom() {
        const $thread = this.$el('.lw-copilot-messages-thread, #copilot-messages-thread');
        if ($thread.length) {
            $thread.stop().animate({ scrollTop: $thread[0].scrollHeight }, 150);
        }
    }

    load_session_sample(title) {
        this.$el('.lw-copilot-chat-history, #copilot-chat-history').empty();
        this.$el('.lw-copilot-welcome-box').hide();
        this.send_message(title);
    }
}

if (typeof window !== 'undefined') {
    window.ShipmentTrackingHub = ShipmentTrackingHub;
    window.TradeCaseOverviewController = TradeCaseOverviewController;
    window.UnifiedLogisticsHub = UnifiedLogisticsHub;
    window.EmbeddedTradeCostDashboardController = EmbeddedTradeCostDashboardController;
    window.EmbeddedLogisticsAICopilot = EmbeddedLogisticsAICopilot;
    window.init_logistics_hub_page = init_logistics_hub_page;
    window.show_logistics_hub_page = show_logistics_hub_page;
    window.register_logistics_hub_page = register_logistics_hub_page;
}
if (typeof global !== 'undefined') {
    global.ShipmentTrackingHub = ShipmentTrackingHub;
    global.TradeCaseOverviewController = TradeCaseOverviewController;
    global.UnifiedLogisticsHub = UnifiedLogisticsHub;
    global.EmbeddedTradeCostDashboardController = EmbeddedTradeCostDashboardController;
    global.EmbeddedLogisticsAICopilot = EmbeddedLogisticsAICopilot;
    global.init_logistics_hub_page = init_logistics_hub_page;
    global.show_logistics_hub_page = show_logistics_hub_page;
    global.register_logistics_hub_page = register_logistics_hub_page;
}


// ==========================================
// EMBEDDED POPUP CHATBOT FAB WIDGET
// ==========================================
// Copyright (c) 2026, Logistics Wizard and contributors
// For license information, please see license.txt

/**
 * Global Logistics AI Copilot - Floating Action Widget (FAB) & Popup Drawer
 * Automatically mounts on all Desk pages via app_include_js
 */

(function () {
    'use strict';

    if (typeof window === 'undefined') return;

    function initLogisticsAIWidget() {
        // Prevent mounting multiple times
        if ($('#logistics-ai-fab-container').length) return;

        // Skip if unauthenticated
        if (typeof frappe !== 'undefined' && frappe.session && frappe.session.user === 'Guest') {
            return;
        }

        const widgetHtml = `
            <!-- FLOATING ACTION BUTTON (FAB) -->
            <div id="logistics-ai-fab-container">
                <span class="fab-tooltip-pill">Trợ lý Logistics AI</span>
                <button id="btn-logistics-fab" class="logistics-fab-btn" title="Mở Trợ lý AI Logistics">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                    </svg>
                    <span class="fab-badge-dot"></span>
                </button>
            </div>

            <!-- POPUP CHAT DRAWER (Expanded & Feature-Complete Copilot Mini) -->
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
                            <span class="drawer-sub" id="drawer-session-subtitle">● Trực tuyến & Sẵn sàng</span>
                        </div>
                    </div>
                    <div class="drawer-header-actions">
                        <button type="button" id="btn-drawer-history" class="drawer-action-btn" title="Đoạn chat gần đây">
                            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">
                                <path d="M3 12a9 9 0 1 0 3-6.7L3 8"></path>
                                <path d="M3 3v5h5"></path>
                                <polyline points="12 7 12 12 15.5 14"></polyline>
                            </svg>
                        </button>
                        <button type="button" id="btn-drawer-new-chat" class="drawer-action-btn lw-btn-new-chat-icon" title="Cuộc hội thoại mới">
                            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
                                <line x1="12" y1="5" x2="12" y2="19"></line>
                                <line x1="5" y1="12" x2="19" y2="12"></line>
                            </svg>
                        </button>
                        <button type="button" id="btn-drawer-fullscreen" class="drawer-action-btn" title="Mở trang đầy đủ">
                            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <polyline points="15 3 21 3 21 9"></polyline>
                                <polyline points="9 21 3 21 3 15"></polyline>
                                <line x1="21" y1="3" x2="14" y2="10"></line>
                                <line x1="3" y1="21" x2="10" y2="14"></line>
                            </svg>
                        </button>
                        <button type="button" id="btn-drawer-close" class="drawer-action-btn" title="Thu nhỏ về chấm tròn">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                                <line x1="18" y1="6" x2="6" y2="18"></line>
                                <line x1="6" y1="6" x2="18" y2="18"></line>
                            </svg>
                        </button>
                    </div>
                </div>

                <div class="drawer-main-stage">
                    <!-- Slide-over Recent Chats Overlay -->
                    <div id="drawer-sessions-overlay" class="drawer-sessions-overlay" style="display: none;">
                        <div class="drawer-sessions-drawer">
                            <div class="drawer-sessions-head">
                                <span class="drawer-sessions-heading">Đoạn chat gần đây</span>
                                <button type="button" id="btn-drawer-close-history" class="drawer-action-btn" title="Đóng danh sách">&times;</button>
                            </div>
                            <div class="drawer-sessions-controls">
                                <button type="button" class="lw-btn-new-chat drawer-new-chat-pill" title="Tạo cuộc hội thoại mới">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                                        <line x1="12" y1="5" x2="12" y2="19"></line>
                                        <line x1="5" y1="12" x2="19" y2="12"></line>
                                    </svg>
                                    <span>Cuộc hội thoại mới</span>
                                </button>
                                <div class="lw-copilot-search-wrap drawer-search-wrap">
                                    <svg class="lw-copilot-search-icon" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2">
                                        <circle cx="11" cy="11" r="8"></circle>
                                        <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
                                    </svg>
                                    <input type="text" class="form-control lw-copilot-search-input" placeholder="Tìm kiếm hội thoại...">
                                </div>
                            </div>
                            <div class="lw-copilot-sessions-list drawer-sessions-list"></div>
                        </div>
                    </div>

                    <!-- Full-featured Chat Stream (same cards & rich rendering as Copilot Page) -->
                    <div class="lw-copilot-messages-thread drawer-messages-thread">
                        <div class="lw-copilot-welcome-box drawer-welcome-box">
                            <div class="lw-welcome-hero-badge">
                                <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#0284c7" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                                    <path d="M12 2L2 7l10 5 10-5-10-5z"></path>
                                    <path d="M2 17l10 5 10-5"></path>
                                    <path d="M2 12l10 5 10-5"></path>
                                </svg>
                            </div>
                            <h3 class="lw-welcome-title">Trợ Lý AI Logistics & Hải Quan</h3>
                            <p class="lw-welcome-sub">Tra cứu mã HS, Thông tư 85, Landed Cost & vận đơn DCSA trực tiếp.</p>
                            <div class="lw-starter-cards-grid"></div>
                        </div>
                        <div class="lw-copilot-chat-history"></div>
                    </div>

                    <!-- Unified Input Area (Clarify Dock + Attachments + Input Box) -->
                    <div class="lw-copilot-input-area drawer-input-area">
                        <div class="lw-copilot-input-box">
                            <textarea class="lw-copilot-textarea" placeholder="Hỏi AI Copilot về mã HS, Thông tư 85, Landed Cost... Bấm + để đính kèm Hồ sơ / Vận đơn" rows="1"></textarea>
                            <button type="button" class="lw-copilot-send-btn" title="Gửi câu hỏi" disabled>
                                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                                    <line x1="12" y1="19" x2="12" y2="5"></line>
                                    <polyline points="5 12 12 5 19 12"></polyline>
                                </svg>
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;

        $('body').append(widgetHtml);
        bindWidgetEvents();

        function syncFabVisibility() {
            const path = (window.location.pathname || '').toLowerCase();
            let route = '';
            try {
                const rawRoute = (typeof frappe !== 'undefined' && frappe.get_route) ? frappe.get_route() : null;
                if (Array.isArray(rawRoute)) route = rawRoute.join('/').toLowerCase();
            } catch (_) {}
            const onCopilot = path.includes('logistics-ai-copilot') || route.includes('logistics-ai-copilot');
            $('#logistics-ai-fab-container').toggle(!onCopilot);
            if (onCopilot) $('#logistics-ai-drawer').hide();
        }
        syncFabVisibility();
        if (typeof frappe !== 'undefined' && frappe.router && frappe.router.on) {
            frappe.router.on('change', syncFabVisibility);
        }
    }

    function bindWidgetEvents() {
        const $fab = $('#btn-logistics-fab');
        const $drawer = $('#logistics-ai-drawer');
        const $historyOverlay = $('#drawer-sessions-overlay');
        const $btnHistory = $('#btn-drawer-history');
        const $subtitle = $('#drawer-session-subtitle');

        function closeHistoryOverlay() {
            $historyOverlay.fadeOut(140);
            $btnHistory.removeClass('is-active');
        }

        function openHistoryOverlay() {
            popupCopilot.load_sessions_list();
            $historyOverlay.fadeIn(160);
            $btnHistory.addClass('is-active');
        }

        const popupCopilot = new EmbeddedLogisticsAICopilot($drawer[0], {
            mode: 'popup',
            onSessionLoaded: function (info) {
                if (info && info.session_id) {
                    const shortTitle = String(info.session_title || info.session_id).slice(0, 38);
                    $subtitle.text(`● ${shortTitle}${String(info.session_title || '').length > 38 ? '…' : ''}`);
                } else {
                    $subtitle.text('● Trực tuyến & Sẵn sàng');
                }
            },
            onSessionSelected: function () {
                closeHistoryOverlay();
            },
        });
        popupCopilot.init();
        window.__lwPopupCopilot = popupCopilot;

        // Toggle Drawer
        $fab.on('click', function (e) {
            e.stopPropagation();
            if ($drawer.is(':visible')) {
                $drawer.fadeOut(150);
            } else {
                popupCopilot.load_sessions_list();
                popupCopilot.load_attachment_options();
                $drawer.fadeIn(180);
                $drawer.find('.lw-copilot-textarea').focus();
            }
        });

        // Toggle Recent Chats Panel
        $btnHistory.on('click', function (e) {
            e.stopPropagation();
            if ($historyOverlay.is(':visible')) {
                closeHistoryOverlay();
            } else {
                openHistoryOverlay();
            }
        });

        $('#btn-drawer-close-history').on('click', function () {
            closeHistoryOverlay();
        });

        $historyOverlay.on('click', function (e) {
            if (e.target === this) {
                closeHistoryOverlay();
            }
        });

        // Close Drawer (shrink back to small circle)
        $('#btn-drawer-close').on('click', function () {
            closeHistoryOverlay();
            $drawer.fadeOut(150);
        });

        // Fullscreen action -> Navigate to Logistics AI Copilot Page preserving active session
        $('#btn-drawer-fullscreen').on('click', function () {
            if (typeof window !== 'undefined' && window.sessionStorage) {
                window.sessionStorage.setItem('lw_copilot_handoff_session', popupCopilot.sessionId || '__new__');
            }
            closeHistoryOverlay();
            $drawer.fadeOut(150);
            if (typeof frappe !== 'undefined' && frappe.set_route) {
                frappe.set_route('logistics-ai-copilot');
            } else {
                window.location.href = '/desk/logistics-wizard/logistics-ai-copilot';
            }
        });
    }

    // Mount on boot
    if (typeof frappe !== 'undefined' && frappe.ready) {
        frappe.ready(initLogisticsAIWidget);
    } else {
        $(document).ready(initLogisticsAIWidget);
    }

    // Export to window
    if (typeof window !== 'undefined') {
        window.initLogisticsAIWidget = initLogisticsAIWidget;
    }
})();
