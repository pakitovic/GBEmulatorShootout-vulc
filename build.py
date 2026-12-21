"""Build the self-contained shootout report from published or local JSON."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_date(timestamp):
    if timestamp is None:
        return None
    return datetime.fromtimestamp(timestamp, timezone.utc).date().isoformat()


def load_emulators(catalog, results_dir):
    emulators = {}
    for name, spec in catalog.items():
        path = results_dir / spec["file"]
        data = read_json(path) if path.exists() else {"tests": {}}
        results = data["tests"]
        # Upstream #81 renamed these ROMs and references without changing
        # their contents. A few archived results still use the original names.
        for key in list(results):
            if key.startswith("hacktix/"):
                current = key.replace("hacktix/", "ashiepaws/", 1)
                results.setdefault(current, results.pop(key))
        counts = Counter(row["result"] for row in results.values())
        # Like upstream, count INFO and other non-failing results in the total.
        passed = len(results) - counts["FAIL"]
        # A single-test run only dates its own cell, never the full suite.
        tested = test_date(data.get("date"))
        emulators[name] = {
            "url": spec["url"],
            "tests": results,
            "passed": passed,
            "summary": f'{counts["PASS"]} passed, {counts["FAIL"]} failed, {counts["INFO"]} INFO',
            "status": f"Tested {tested}" if tested else ("Partial results" if results else "Not yet tested"),
        }
    return dict(sorted(emulators.items(), key=lambda item: (-item[1]["passed"], item[0])))


def render(file, emulators, tests):
    last_site_update = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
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
            th.emulator {
                scroll-margin-inline-start: 230px;
            }
            th.emulator:target {
                outline: 2px solid #818cf8;
                outline-offset: -2px;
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
            .rerun {
                margin-left: 6px;
                font-size: 11px;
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
                    <a href="./index.html">GB Emulator Shootout</a>
                </h1>
                <aside>
                    <a href="https://github.com/vulcandth/GBEmulatorShootout-vulc">GitHub</a>
                    &middot;
                    <a href="https://gbdev.io/GBEmulatorShootout/">Upstream</a>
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

    for col_index, (name, emulator) in enumerate(emulators.items(), start=2):
        anchor = escape("emu-" + name.lower().replace(" ", "-"))
        name = escape(name)
        file.write(f"""
                            <th class="emulator" scope="col" id="{anchor}">
                                <span class="emu-title">
                                    <a href="{escape(emulator["url"])}">{name}</a>
                                </span>
                                <span class="emu-meta" title="{emulator['summary']}. Total includes INFO.">
                                    {emulator["passed"]}/{len(emulator["tests"])}
                                    &nbsp;&middot;&nbsp;
                                    {emulator["status"]}
                                </span>
                                <label class="col-filter-label">
                                    Filter:
                                    <select class="col-filter" data-col="{col_index}" aria-label="Filter {name}">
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
        content = escape(test["name"]).replace("/", "/&#8203;")
        if test["url"]:
            content = f"""<a href="{escape(test["url"])}">{content}</a>"""
        if test["description"]:
            popover_id = f"testinfo-{test_index}"
            content = f"""
                                {content}
                                <button type="button" class="info-btn" popovertarget="{popover_id}" aria-label="Show test info">i</button>
                                <div id="{popover_id}" class="info-popover" popover>
                                    {escape(test["description"])}
                                </div>\n"""
        model = escape(test.get("model", ""))
        file.write(f"""
                            <tr data-model="{model}">
                                <th class="test" scope="row">{content}</th>""")
        for name, emulator in emulators.items():
            result = emulator["tests"].get(test["name"])
            if result:
                status = escape(result["result"])
                date = test_date(result.get("date"))
                rerun = f'<time class="rerun" datetime="{date}">Retested {date}</time>' if date else ""
                screenshot = result.get("screenshot")
                image = ""
                if screenshot:
                    image = (f'<img class="screenshot" loading="lazy" alt="{escape(name)} screenshot" '
                             f'src="data:image/png;base64,{escape(screenshot)}">')
                file.write(f"""
                                <td class="{status}">
                                    {status}{rerun}
                                    {image}
                                </td>""")
            else:
                file.write("""
                                <td class="NO_RESULT">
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
                    if (!cell) return true;
                    const cls = cell.classList;
                    if (value === "NO_RESULT") {
                        return cls.contains("NO_RESULT") || cell.textContent.trim() === "No result";
                    } else if (value === "INFO") {
                        return cls.contains("INFO") || cls.contains("UNKNOWN");
                    } else {
                        return cls.contains(value);
                    }
                }

                function applyAllFilters() {
                    // Gather active column filters
                    const activeFilters = [];
                    selects.forEach(sel => {
                        if (sel.value !== "ALL") {
                            activeFilters.push({
                                col: parseInt(sel.dataset.col, 10),
                                value: sel.value
                            });
                        }
                    });

                    // Gather active model filters
                    const allowedModels = new Set();
                    Object.entries(modelCheckboxes).forEach(([model, cb]) => {
                        if (cb && cb.checked) allowedModels.add(model);
                    });

                    rows.forEach(row => {
                        // Check model filter
                        const rowModel = row.dataset.model;
                        if (rowModel && !allowedModels.has(rowModel)) {
                            row.hidden = true;
                            return;
                        }

                        // Check all column filters (must match ALL)
                        if (activeFilters.length === 0) {
                            row.hidden = false;
                            return;
                        }

                        let visible = true;
                        for (const f of activeFilters) {
                            const cell = row.children[f.col - 1];
                            if (!cellMatchesFilter(cell, f.value)) {
                                visible = false;
                                break;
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emulators", type=Path, default="emulators.json")
    parser.add_argument("--tests", type=Path, default="tests.json")
    parser.add_argument("--results-dir", type=Path, default=".")
    parser.add_argument("--output", type=Path, default="index.html")
    args = parser.parse_args()

    emulators = load_emulators(read_json(args.emulators), args.results_dir)
    tests = read_json(args.tests)
    with args.output.open("w", encoding="utf-8", newline="\n") as output:
        render(output, emulators, tests)


if __name__ == "__main__":
    main()
