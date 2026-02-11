import json
import os
import re
import time

# Get the time before doing anything else
last_site_update = time.strftime("%Y-%m-%d %H:%M %Z", time.gmtime())

# Load the data from JSON
with open("emulators.json", "rt") as file:
    emulators = json.load(file)
with open("tests.json", "rt") as file:
    tests = json.load(file)

for name in emulators:
    if os.path.exists(emulators[name]["file"]):
        with open(emulators[name]["file"], "rt") as file:
            data = json.load(file)
        emulators[name].update(data)
        emulators[name]["passed"] = len([result for result in data["tests"].values() if result["result"] != "FAIL"])
        # Prefer the timestamp recorded in the results JSON, otherwise fall back to the file modified time
        tested_ts = data.get("date") or os.path.getmtime(emulators[name]["file"])
        emulators[name]["tested"] = tested_ts
        try:
            emulators[name]["tested_str"] = time.strftime("%Y-%m-%d", time.gmtime(float(tested_ts)))
        except:
            emulators[name]["tested_str"] = None
    else:
        emulators[name].update({"passed": 0, "tests": {}})
        emulators[name]["tested"] = None
        emulators[name]["tested_str"] = None

# Sort by the number of tests passed from highest to lowest, then by emulator name alphabetically
emulators = dict(sorted(emulators.items(), key=lambda item: (-item[1]["passed"], item[0])))

with open("index.html", "wt", encoding="utf-8", newline="\n") as file:
    file.write("""<!doctype html>
<html lang="en">
    <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <title>GB Emulator Shootout</title>
        <style>
            :root {
                --bg: #ffffff;
                --surface: #f7f7f8;
                --surface-2: #ffffff;
                --text: #111827;
                --muted: #6b7280;
                --border: #d1d5db;
                --border-strong: #9ca3af;
                --shadow: 0 8px 30px rgba(0, 0, 0, 0.08);

                --pass: #b8f5a8;
                --fail: #ffb3b3;
                --unknown: #ffe49b;
            }

            @media (prefers-color-scheme: dark) {
                :root {
                    --bg: #0b1020;
                    --surface: #0f172a;
                    --surface-2: #111b33;
                    --text: #e5e7eb;
                    --muted: #9ca3af;
                    --border: #22304d;
                    --border-strong: #33415f;
                    --shadow: 0 10px 30px rgba(0, 0, 0, 0.35);

                    --pass: #1f6f3a;
                    --fail: #7f1d1d;
                    --unknown: #7a5d14;
                }
            }

            * {
                box-sizing: border-box;
            }
            html, body {
                height: 100%;
            }
            body {
                margin: 0;
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
                background: radial-gradient(1200px 400px at 50% 0%, rgba(99, 102, 241, 0.08), transparent 60%), var(--bg);
                color: var(--text);
            }

            a:link, a:visited {
                color: inherit;
                text-decoration: none;
            }
            a:hover {
                text-decoration: underline;
            }

            .page {
                width: 100%;
                height: 100%;
                margin: 0;
                padding: 16px;
                display: flex;
                flex-direction: column;
            }

            header {
                display: flex;
                flex-direction: row;
                align-items: center;
                justify-content: space-between;
                gap: 12px;
                flex-wrap: wrap;
                margin-bottom: 16px;
            }
            header h1 {
                margin: 0;
                font-size: 20px;
                letter-spacing: 0.2px;
            }
            header aside {
                color: var(--muted);
                font-size: 13px;
            }
            header aside a:link {
                text-decoration: underline;
            }

            .table-wrap {
                background: var(--surface);
                border: 1px solid var(--border);
                box-shadow: var(--shadow);
                overflow: auto;
                -webkit-overflow-scrolling: touch;
            }

            table {
                border-collapse: separate;
                border-spacing: 0;
                width: max-content;
                min-width: 100%;
                background: var(--surface-2);
            }

            th, td {
                border-right: 1px solid var(--border);
                border-bottom: 1px solid var(--border);
                padding: 8px 10px;
                text-align: center;
                vertical-align: top;
                line-height: 16px;
                font-size: 12px;
                white-space: nowrap;
            }

            thead th {
                position: sticky;
                top: 0;
                z-index: 3;
                background: color-mix(in srgb, var(--surface) 85%, transparent);
                backdrop-filter: blur(10px);
                border-bottom: 1px solid var(--border-strong);
            }

            th:first-child, td:first-child {
                position: sticky;
                left: 0;
                z-index: 2;
                text-align: right;
                background: var(--surface);
                border-right: 1px solid var(--border-strong);
            }
            thead th:first-child {
                z-index: 4;
            }

            .emu-title {
                display: block;
                font-weight: 600;
                font-size: 13px;
            }
            .emu-meta {
                color: var(--muted);
                font-size: 11px;
                line-height: 16px;
            }

            .col-filter-label {
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 6px;
                margin: 8px auto 0;
                font-size: 11px;
                line-height: 16px;
                color: var(--muted);
                white-space: nowrap;
            }
            .col-filter {
                font-size: 11px;
                line-height: 16px;
                padding: 5px 8px;
                border: 1px solid var(--border);
                background: var(--surface-2);
                color: var(--text);
                border-radius: 10px;
                max-width: 160px;
            }
            .col-filter:focus {
                outline: 2px solid color-mix(in srgb, var(--border-strong) 70%, transparent);
                outline-offset: 2px;
            }

            .PASS { background: var(--pass); }
            .FAIL { background: var(--fail); }
            .UNKNOWN { background: var(--unknown); }
            .INFO { background: transparent; }

            .screenshot {
                width: 160px;
                height: 144px;
                display: block;
                margin: 6px auto 0;
                border-radius: 0;
                border: 1px solid var(--border);
                background: var(--surface-2);
                box-sizing: content-box;
            }

            .test {
                min-width: 140px;
                max-width: 220px;
            }
            th.test {
                white-space: normal;
                overflow-wrap: anywhere;
                word-break: break-word;
            }
            .test a:link, .test a:visited, .test a:hover {
                font-weight: 600;
                color: var(--text);
                text-decoration: underline;
                text-underline-offset: 2px;
            }

            .info-btn {
                display: inline-flex;
                align-items: center;
                justify-content: center;
                width: 16px;
                height: 16px;
                margin-left: 6px;
                border-radius: 8px;
                border: 1px solid var(--border);
                background: var(--surface-2);
                color: var(--muted);
                font-size: 11px;
                line-height: 16px;
                cursor: pointer;
                vertical-align: middle;
            }
            .info-btn:hover {
                color: var(--text);
            }
            .info-popover {
                max-width: 320px;
                position: fixed;
                inset: auto;
                border: 1px solid var(--border);
                border-radius: 12px;
                background: var(--surface-2);
                color: var(--text);
                padding: 10px 12px;
                box-shadow: var(--shadow);
            }

            .model-filters {
                display: flex;
                align-items: center;
                gap: 10px;
                margin-top: 6px;
                font-size: 11px;
                color: var(--muted);
            }
            .model-filters label {
                display: flex;
                align-items: center;
                gap: 3px;
                cursor: pointer;
                user-select: none;
            }
            .model-filters input[type="checkbox"] {
                margin: 0;
                cursor: pointer;
            }

            .reset-btn {
                display: none;
                align-items: center;
                gap: 4px;
                margin-top: 6px;
                padding: 3px 10px;
                font-size: 11px;
                line-height: 16px;
                border: 1px solid var(--border);
                border-radius: 10px;
                background: var(--surface-2);
                color: var(--muted);
                cursor: pointer;
                white-space: nowrap;
            }
            .reset-btn:hover {
                color: var(--text);
                border-color: var(--border-strong);
            }
            .reset-btn.active {
                display: inline-flex;
            }
        </style>
    </head>
    <body>
        <main class="page">
            <header>
                <h1>
                    <a href="https://vulcandth.github.io/GBEmulatorShootout/">GB Emulator Shootout</a>
                </h1>
                <aside>
                    <a href="https://github.com/vulcandth/GBEmulatorShootout">GitHub</a>
                    &middot;
                    Last site update: """ + last_site_update + """
                </aside>
            </header>

            <div class="table-wrap">
                <table>
                    <thead>
                        <tr>
                            <th style="text-align:left">
                                Tests: <span id="rowCount" class="emu-meta">""" + str(len(tests)) + """</span>
                                <div class="model-filters">
                                    <label><input type="checkbox" id="filter-dmg" checked> DMG</label>
                                    <label><input type="checkbox" id="filter-cgb" checked> CGB</label>
                                    <label><input type="checkbox" id="filter-sgb" checked> SGB</label>
                                </div>
                                <button type="button" class="reset-btn" id="resetFilters">Reset filters <span id="filterBadge"></span></button>
                            </th>""")

    emu_id_map = {}  # name -> sanitized id
    for col_index, (name, emulator) in enumerate(emulators.items(), start=2):
        tested_str = emulator.get("tested_str")
        emu_id = re.sub(r"[^a-zA-Z0-9]+", "_", name).strip("_").lower()
        emu_id_map[name] = emu_id
        file.write(f"""
                            <th class="emulator" data-emu="{emu_id}">
                                <span class="emu-title">
                                    <a href="{emulator["url"]}">{name}</a>
                                </span>
                                <span class="emu-meta">
                                    <span class="emu-passed" id="passed-{emu_id}">{emulator["passed"]}</span>/<span class="emu-total" id="total-{emu_id}">{len(emulator["tests"])}</span>
                                    &nbsp;&middot;&nbsp;
                                    {f"Tested {tested_str}" if tested_str else "Not yet tested"}
                                </span>
                                <label class="col-filter-label">
                                    Filter:
                                    <select class="col-filter" data-emu="{emu_id}" aria-label="Filter {name}">
                                        <option value="ALL" selected>ALL</option>
                                        <option value="PASS">PASS</option>
                                        <option value="FAIL">FAIL</option>
                                        <option value="INFO">INFO</option>
                                        <option value="NO_RESULT">NO_RESULT</option>
                                    </select>
                                </label>
                            </th>""")

    file.write("""
                            </tr>
                        </thead>
                        <tbody>""")

    for test_index, test in enumerate(tests):
        content = test["name"].replace("/", "/&#8203;")
        if test["url"]:
            content = f"""<a href="{test["url"]}">{content}</a>"""
        if test["description"]:
            test_name = re.sub(r"[^a-zA-Z0-9_-]+", "-", test["name"]).strip("-").lower() or "item"
            popover_id = f"testinfo-{test_index}-{test_name}"
            content = f"""
                                {content}
                                <button type="button" class="info-btn" popovertarget="{popover_id}" aria-label="Show test info">i</button>
                                <div id="{popover_id}" class="info-popover" popover>
                                    {test["description"]}
                                </div>\n"""
        model = test.get("model", "DMG")
        file.write(f"""
                            <tr data-model="{model}">
                                <th class="test">{content}</th>""")
        for name, emulator in emulators.items():
            emu_id = emu_id_map[name]
            result = emulator["tests"].get(test["name"])
            if result:
                file.write(f"""
                                <td class="{result["result"]}" data-emu="{emu_id}">
                                    {result["result"]}<br>
                                    <img class="screenshot" src="data:image/png;base64,{result["screenshot"]}">
                                </td>""")
            else:
                file.write(f"""
                                <td class="NO_RESULT" data-emu="{emu_id}">
                                    No result
                                </td>""")
        file.write("""
                            </tr>""")

    file.write("""
                    </tbody>
                </table>
            </div>
        </main>

        <script>
            (function () {
                const selects = Array.from(document.querySelectorAll(".col-filter"));
                const rows = Array.from(document.querySelectorAll("tbody tr"));
                const rowCount = document.getElementById("rowCount");
                const resetBtn = document.getElementById("resetFilters");
                const filterBadge = document.getElementById("filterBadge");
                const modelCheckboxes = {
                    DMG: document.getElementById("filter-dmg"),
                    CGB: document.getElementById("filter-cgb"),
                    SGB: document.getElementById("filter-sgb")
                };

                // Build list of emulator IDs from header <th data-emu>
                const headerRow = document.querySelector("thead tr");
                const emuHeaders = Array.from(headerRow.querySelectorAll("th[data-emu]"));
                const emuIds = emuHeaders.map(th => th.dataset.emu);

                function getSelectedModels() {
                    const s = new Set();
                    Object.entries(modelCheckboxes).forEach(([model, cb]) => {
                        if (cb && cb.checked) s.add(model);
                    });
                    return s;
                }

                function getCellResult(cell) {
                    if (!cell) return "NO_RESULT";
                    const cls = cell.classList;
                    if (cls.contains("PASS")) return "PASS";
                    if (cls.contains("FAIL")) return "FAIL";
                    if (cls.contains("INFO") || cls.contains("UNKNOWN")) return "INFO";
                    return "NO_RESULT";
                }

                function updateRowCount() {
                    if (!rowCount) return;
                    rowCount.textContent = String(rows.filter(r => !r.hidden).length);
                }

                function countActiveFilters() {
                    let count = 0;
                    selects.forEach(s => { if (s.value !== "ALL") count++; });
                    Object.values(modelCheckboxes).forEach(cb => { if (cb && !cb.checked) count++; });
                    return count;
                }

                function updateResetButton() {
                    const count = countActiveFilters();
                    if (count > 0) {
                        resetBtn.classList.add("active");
                        filterBadge.textContent = "(" + count + ")";
                    } else {
                        resetBtn.classList.remove("active");
                        filterBadge.textContent = "";
                    }
                }

                function cellMatchesFilter(cell, value) {
                    if (!cell) return value === "NO_RESULT";
                    const cls = cell.classList;
                    if (value === "NO_RESULT") {
                        return cls.contains("NO_RESULT") || cell.textContent.trim() === "No result";
                    } else if (value === "INFO") {
                        return cls.contains("INFO") || cls.contains("UNKNOWN");
                    } else {
                        return cls.contains(value);
                    }
                }

                // Recompute pass/total counts for each emulator given allowed models, then reorder columns
                function updateEmuCountsAndSort(allowedModels) {
                    // For each emulator, count passes among rows whose model is allowed
                    const stats = {};  // emuId -> { passed, total }
                    emuIds.forEach(id => { stats[id] = { passed: 0, total: 0 }; });

                    rows.forEach(row => {
                        const rowModel = row.dataset.model || "DMG";
                        if (!allowedModels.has(rowModel)) return;

                        // Iterate emulator cells (skip first child which is the test name <th>)
                        const cells = Array.from(row.children).slice(1);
                        cells.forEach(cell => {
                            const emu = cell.dataset.emu;
                            if (!emu || !stats[emu]) return;
                            const result = getCellResult(cell);
                            if (result !== "FAIL") stats[emu].passed++;
                            stats[emu].total++;
                        });
                    });

                    // Update displayed counts
                    emuIds.forEach(id => {
                        const passedEl = document.getElementById("passed-" + id);
                        const totalEl = document.getElementById("total-" + id);
                        if (passedEl) passedEl.textContent = String(stats[id].passed);
                        if (totalEl) totalEl.textContent = String(stats[id].total);
                    });

                    // Build sorted order: by passed desc, then name alpha
                    const headerMap = {};
                    emuHeaders.forEach(th => { headerMap[th.dataset.emu] = th; });
                    const sorted = emuIds.slice().sort((a, b) => {
                        const diff = stats[b].passed - stats[a].passed;
                        if (diff !== 0) return diff;
                        // Alpha by header text
                        const nameA = (headerMap[a].querySelector(".emu-title") || headerMap[a]).textContent.trim().toLowerCase();
                        const nameB = (headerMap[b].querySelector(".emu-title") || headerMap[b]).textContent.trim().toLowerCase();
                        return nameA < nameB ? -1 : nameA > nameB ? 1 : 0;
                    });

                    // Reorder header <th> elements
                    const firstTh = headerRow.children[0]; // test name column
                    sorted.forEach(id => {
                        headerRow.appendChild(headerMap[id]);
                    });

                    // Reorder cells in every body row
                    rows.forEach(row => {
                        const cellMap = {};
                        Array.from(row.children).slice(1).forEach(td => {
                            if (td.dataset.emu) cellMap[td.dataset.emu] = td;
                        });
                        sorted.forEach(id => {
                            if (cellMap[id]) row.appendChild(cellMap[id]);
                        });
                    });

                    // Rebuild the selects reference since they moved in the DOM
                    // (the array itself doesn't change, just their visual position)
                }

                function applyAllFilters() {
                    // Gather active model filters
                    const allowedModels = getSelectedModels();

                    // Update counts and column order
                    updateEmuCountsAndSort(allowedModels);

                    // Build a lookup: emuId -> filter value
                    const emuFilters = {};
                    selects.forEach(sel => {
                        if (sel.value !== "ALL") {
                            emuFilters[sel.dataset.emu] = sel.value;
                        }
                    });
                    const hasColumnFilters = Object.keys(emuFilters).length > 0;

                    rows.forEach(row => {
                        // Check model filter
                        const rowModel = row.dataset.model || "DMG";
                        if (!allowedModels.has(rowModel)) {
                            row.hidden = true;
                            return;
                        }

                        // Check all column filters (must match ALL)
                        if (!hasColumnFilters) {
                            row.hidden = false;
                            return;
                        }

                        let visible = true;
                        const cells = Array.from(row.children).slice(1);
                        for (const cell of cells) {
                            const emu = cell.dataset.emu;
                            if (emu && emuFilters[emu]) {
                                if (!cellMatchesFilter(cell, emuFilters[emu])) {
                                    visible = false;
                                    break;
                                }
                            }
                        }
                        row.hidden = !visible;
                    });

                    updateRowCount();
                    updateResetButton();
                }

                // Position Popover tooltips near the clicked info button.
                let openPopover = null;
                function clamp(value, min, max) {
                    return Math.min(Math.max(value, min), max);
                }
                function showPopoverNearButton(button) {
                    const targetId = button.getAttribute("popovertarget");
                    if (!targetId) return;
                    const pop = document.getElementById(targetId);
                    if (!pop) return;

                    if (openPopover && openPopover !== pop) {
                        try {
                            openPopover.hidePopover();
                        } catch (err) {}
                    }

                    let wasOpen = false;
                    try {
                        wasOpen = pop.matches(":popover-open");
                    } catch (err) {}

                    if (!wasOpen) {
                        try {
                            pop.style.left = "-10000px";
                            pop.style.top = "-10000px";
                            pop.showPopover();
                        } catch (err) {
                            return;
                        }
                    }

                    const btnRect = button.getBoundingClientRect();
                    const popRect = pop.getBoundingClientRect();
                    const gap = 8;

                    let left = btnRect.right + gap;
                    if (left + popRect.width > window.innerWidth - gap) {
                        left = btnRect.left - gap - popRect.width;
                    }
                    let top = btnRect.top + (btnRect.height / 2) - (popRect.height / 2);

                    left = clamp(left, gap, window.innerWidth - gap - popRect.width);
                    top = clamp(top, gap, window.innerHeight - gap - popRect.height);

                    pop.style.left = left + "px";
                    pop.style.top = top + "px";
                    openPopover = pop;
                }

                document.querySelectorAll(".info-btn").forEach(btn => {
                    btn.addEventListener("click", (e) => {
                        e.preventDefault();
                        e.stopPropagation();
                        showPopoverNearButton(btn);
                    });
                });

                document.addEventListener("click", (e) => {
                    if (!openPopover) return;
                    const target = e.target;
                    if (target && (openPopover.contains(target) || target.closest && target.closest(".info-btn"))) {
                        return;
                    }
                    try {
                        openPopover.hidePopover();
                    } catch (err) {}
                    openPopover = null;
                });

                // Column filters: no longer reset other selects
                selects.forEach(sel => {
                    sel.addEventListener("change", () => {
                        applyAllFilters();
                    });
                });

                // Model checkboxes: prevent unchecking the last one
                Object.values(modelCheckboxes).forEach(cb => {
                    if (!cb) return;
                    cb.addEventListener("change", () => {
                        const anyChecked = Object.values(modelCheckboxes).some(c => c && c.checked);
                        if (!anyChecked) {
                            cb.checked = true;
                            return;
                        }
                        applyAllFilters();
                    });
                });

                // Reset button
                resetBtn.addEventListener("click", () => {
                    selects.forEach(s => s.value = "ALL");
                    Object.values(modelCheckboxes).forEach(cb => { if (cb) cb.checked = true; });
                    applyAllFilters();
                });

                updateRowCount();
                updateResetButton();
            })();
        </script>
    </body>
</html>\n""")
