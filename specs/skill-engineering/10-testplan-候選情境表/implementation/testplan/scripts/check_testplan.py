# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Check a testplan.md against its spec.md and the testplan skeleton.

The skeleton is read from ../templates/testplan.md next to this script.

The testplan groups its cases by User Story: in the "## 測試案例" section,
each "### US<n> ..." heading starts a User Story section, and each
"#### <prefix>-<two digits> <name>" heading under it starts a case.

Checks:
- every FR, NFR and SC number in spec.md appears in testplan.md;
- no {{PLACEHOLDER}} is left, and the fixed skeleton text appears in order;
- case fields follow the order for the case type (TDD Slice and
  Acceptance Journey use ten fields; NFR 驗證 uses its own nine fields);
- case IDs use two digits, and each prefix counts from 01 across the file;
- every referenced case ID exists;
- a TDD Slice does not use 「接續」 in its preconditions;
- an Acceptance Journey has as many numbered input steps as expected outputs;
- endpoint paths are not abbreviated with "...";
- the "## 開發順序" table lists every "### User Story <n>" of spec.md once,
  and the User Story sections follow the same order;
- each User Story section has exactly one Acceptance Journey; TDD Slices with
  the Journey's prefix come after it, other TDD Slices come before it, and
  NFR 驗證 cases come last;
- the "## NFR 涵蓋" table lists every NFR number of spec.md;
- the "案例" column of the "## 需求涵蓋" table and the cases' 需求依據
  agree in both directions.

The script only reads files. It prints one JSON object to standard output:
{"findings": [{"check": ..., "location": ..., "message": ...}]}
An empty "findings" list means every check passed. Findings do not change
the exit status. Unreadable files or bad arguments exit with a non-zero
status and a reason on standard error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SLICE_FIELDS = [
    "類型",
    "介面／seam",
    "意圖",
    "前置條件",
    "輸入",
    "觀測通道",
    "預期輸出",
    "必須不變",
    "預期 Red",
    "需求依據",
]
NFR_FIELDS = [
    "類型",
    "介面／seam",
    "意圖",
    "前置條件",
    "量測步驟",
    "觀測通道",
    "通過門檻",
    "執行時機",
    "需求依據",
]
SLICE = "TDD Slice"
JOURNEY = "Acceptance Journey"
NFR_CHECK = "NFR 驗證"
FIELDS_BY_TYPE = {SLICE: SLICE_FIELDS, JOURNEY: SLICE_FIELDS, NFR_CHECK: NFR_FIELDS}

REQ_RE = re.compile(r"\b(?:FR|NFR|SC)-\d+\b")
NFR_RE = re.compile(r"\bNFR-\d+\b")
SPEC_STORY_RE = re.compile(r"^### User Story (\d+)\b", re.M)
STORY_HEADING_RE = re.compile(r"^### US(\d+)\s+\S")
CASE_HEADING_RE = re.compile(r"^#### ([A-Z]+)-(\d+)\s+\S")
ROW_STORY_RE = re.compile(r"^US(\d+)\b")
FIELD_RE = re.compile(r"^- \*\*(.+?)\*\*：(.*)$")
NUMBERED_RE = re.compile(r"^\s+\d+\.\s")
PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
ABBREVIATED_PATH_RE = re.compile(r"\.\.\./|/\.\.\.")


def finding(check: str, location: str, message: str) -> dict:
    return {"check": check, "location": location, "message": message}


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as error:
        sys.exit(f"無法讀取 {path}：{error}")


def section_lines(lines: list[str], title: str) -> list[str]:
    """Return the lines of the "## <title>" section, without its heading."""
    result: list[str] = []
    inside = False
    for line in lines:
        if line.startswith("## "):
            inside = line.strip() == f"## {title}"
            continue
        if inside:
            result.append(line)
    return result


def table_rows(lines: list[str]) -> list[list[str]]:
    """Return the cells of every table row, skipping header separators."""
    rows = []
    for line in lines:
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if all(set(cell) <= {"-", ":", " "} for cell in cells):
            continue
        rows.append(cells)
    return rows


def parse_cases(lines: list[str]) -> tuple[list[dict], list[str]]:
    """Split the 測試案例 section into User Story sections and case blocks.

    Returns the cases in file order and the User Story numbers of the
    sections in file order.
    """
    cases: list[dict] = []
    stories: list[str] = []
    story: str | None = None
    current: dict | None = None
    inside = False
    for number, line in enumerate(lines, start=1):
        if line.startswith("## "):
            inside = line.strip() == "## 測試案例"
            story = None
            current = None
            continue
        if not inside:
            continue
        story_heading = STORY_HEADING_RE.match(line)
        if story_heading:
            story = story_heading.group(1)
            stories.append(story)
            current = None
            continue
        heading = CASE_HEADING_RE.match(line)
        if heading:
            current = {
                "prefix": heading.group(1),
                "digits": heading.group(2),
                "id": f"{heading.group(1)}-{heading.group(2)}",
                "line": number,
                "story": story,
                "body": [],
            }
            cases.append(current)
            continue
        if line.startswith("#"):
            current = None
            continue
        if current is not None:
            current["body"].append(line)
    for case in cases:
        case["fields"] = parse_fields(case["body"])
        case["type"] = field_text(case, "類型").strip()
    return cases, stories


def parse_fields(body: list[str]) -> list[tuple[str, str, list[str]]]:
    """Return (field name, inline text, indented lines) in order."""
    fields: list[tuple[str, str, list[str]]] = []
    for line in body:
        match = FIELD_RE.match(line)
        if match:
            fields.append((match.group(1), match.group(2), []))
        elif fields and line.startswith((" ", "\t")):
            fields[-1][2].append(line)
    return fields


def field_text(case: dict, name: str) -> str:
    for field, inline, extra in case["fields"]:
        if field == name:
            return "\n".join([inline, *extra])
    return ""


def expand_ids(text: str, prefixes: set[str]) -> set[str]:
    """Collect case IDs from text, expanding ranges such as BE-37～BE-40."""
    ids: set[str] = set()
    if not prefixes:
        return ids
    group = "|".join(sorted(prefixes))
    pattern = re.compile(rf"\b({group})-(\d+)(?:\s*[～~]\s*(?:{group})-(\d+))?")
    for match in pattern.finditer(text):
        prefix, start = match.group(1), match.group(2)
        end = match.group(3) or start
        width = len(start)
        for value in range(int(start), int(end) + 1):
            ids.add(f"{prefix}-{value:0{width}d}")
    return ids


def check_requirements(spec: str, plan: str) -> list[dict]:
    missing = sorted(set(REQ_RE.findall(spec)) - set(REQ_RE.findall(plan)))
    return [finding("req_ids", req, f"spec 的 {req} 沒有出現在 testplan.md") for req in missing]


def check_placeholders(lines: list[str]) -> list[dict]:
    return [
        finding("placeholder", f"第 {n} 行", "殘留填位符號 {{")
        for n, line in enumerate(lines, start=1)
        if "{{" in line
    ]


def check_skeleton(skeleton: str, lines: list[str]) -> list[dict]:
    """Every fixed skeleton line must appear in order in the testplan."""
    results: list[dict] = []
    position = 0
    for raw in skeleton.splitlines():
        line = raw.rstrip()
        if not line.strip() or PLACEHOLDER_RE.fullmatch(line.strip()):
            continue
        if PLACEHOLDER_RE.search(line):
            parts = PLACEHOLDER_RE.split(line)
            pattern = re.compile("^" + ".+".join(re.escape(p) for p in parts) + "$")
            matches = lambda text, rx=pattern: bool(rx.match(text))
        else:
            matches = lambda text, fixed=line: text == fixed
        for index in range(position, len(lines)):
            if matches(lines[index].rstrip()):
                position = index + 1
                break
        else:
            results.append(finding("skeleton_order", line, "骨架的固定文字沒有依序出現"))
    return results


def check_fields(cases: list[dict]) -> list[dict]:
    results = []
    for case in cases:
        names = [name for name, _, _ in case["fields"]]
        expected = FIELDS_BY_TYPE.get(case["type"])
        if expected is None:
            results.append(
                finding(
                    "case_type",
                    case["id"],
                    f"類型必須是 {'、'.join(FIELDS_BY_TYPE)} 其中一種，實際為「{case['type']}」",
                )
            )
            continue
        if names != expected:
            results.append(
                finding(
                    "case_fields",
                    case["id"],
                    f"{case['type']} 的欄位應依序為 {'、'.join(expected)}，實際為 {'、'.join(names)}",
                )
            )
    return results


def check_ids(cases: list[dict]) -> list[dict]:
    results = []
    expected: dict[str, int] = {}
    for case in cases:
        if len(case["digits"]) != 2:
            results.append(finding("case_ids", case["id"], "ID 必須是前綴加兩位數"))
        want = expected.get(case["prefix"], 0) + 1
        if int(case["digits"]) != want:
            results.append(
                finding(
                    "case_ids",
                    case["id"],
                    f"同一前綴在整份文件從 01 起連號，這裡應為 {case['prefix']}-{want:02d}",
                )
            )
        expected[case["prefix"]] = int(case["digits"])
    return results


def check_references(text: str, cases: list[dict]) -> list[dict]:
    known = {case["id"] for case in cases}
    prefixes = {case["prefix"] for case in cases}
    unknown = sorted(expand_ids(text, prefixes) - known)
    return [finding("case_refs", ref, f"引用的案例 {ref} 不存在") for ref in unknown]


def check_continuation(cases: list[dict]) -> list[dict]:
    return [
        finding("slice_continuation", case["id"], "TDD Slice 的前置條件使用了「接續」")
        for case in cases
        if case["type"] == SLICE and "接續" in field_text(case, "前置條件")
    ]


def check_journeys(cases: list[dict]) -> list[dict]:
    results = []
    for case in cases:
        if case["type"] != JOURNEY:
            continue
        counts = {}
        for name in ("輸入", "預期輸出"):
            extra = next((lines for field, _, lines in case["fields"] if field == name), [])
            counts[name] = sum(1 for line in extra if NUMBERED_RE.match(line))
        if counts["輸入"] != counts["預期輸出"]:
            results.append(
                finding(
                    "journey_counts",
                    case["id"],
                    f"輸入有 {counts['輸入']} 步，預期輸出有 {counts['預期輸出']} 條，必須相同",
                )
            )
    return results


def check_paths(lines: list[str]) -> list[dict]:
    return [
        finding("abbreviated_path", f"第 {n} 行", "端點路徑使用了 ... 縮寫")
        for n, line in enumerate(lines, start=1)
        if ABBREVIATED_PATH_RE.search(line)
    ]


def check_development_order(spec: str, lines: list[str], stories: list[str]) -> list[dict]:
    results = []
    spec_stories = SPEC_STORY_RE.findall(spec)
    order: list[str] = []
    for cells in table_rows(section_lines(lines, "開發順序"))[1:]:
        story = ROW_STORY_RE.match(cells[1]) if len(cells) > 1 else None
        if story:
            order.append(story.group(1))
        else:
            results.append(finding("development_order", "|".join(cells), "開發順序表的 User Story 欄必須以 US<n> 開頭"))
    for story in spec_stories:
        count = order.count(story)
        if count != 1:
            results.append(
                finding("development_order", f"US{story}", f"開發順序表必須恰好列出一次，實際 {count} 次")
            )
    for story in sorted(set(order) - set(spec_stories)):
        results.append(finding("development_order", f"US{story}", "spec.md 沒有這個 User Story"))
    if stories != order:
        results.append(
            finding(
                "story_sections",
                "測試案例",
                f"User Story 節的順序必須與開發順序表相同：表為 {order}，節為 {stories}",
            )
        )
    return results


def check_story_sections(cases: list[dict]) -> list[dict]:
    results = []
    by_story: dict[str, list[dict]] = {}
    for case in cases:
        if case["story"] is None:
            results.append(finding("story_sections", case["id"], "案例必須位於 ### US<n> 節底下"))
            continue
        by_story.setdefault(case["story"], []).append(case)
    for story, items in by_story.items():
        journeys = [index for index, case in enumerate(items) if case["type"] == JOURNEY]
        if len(journeys) != 1:
            results.append(
                finding(
                    "story_journey",
                    f"US{story}",
                    f"每個 User Story 節必須恰好一個 Acceptance Journey，實際 {len(journeys)} 個",
                )
            )
            continue
        at = journeys[0]
        journey_prefix = items[at]["prefix"]
        seen_nfr = False
        for index, case in enumerate(items):
            if case["type"] == NFR_CHECK:
                seen_nfr = True
                continue
            if seen_nfr:
                results.append(finding("story_order", case["id"], "NFR 驗證必須排在 User Story 節的最後"))
            if case["type"] != SLICE:
                continue
            if case["prefix"] == journey_prefix and index < at:
                results.append(
                    finding("story_order", case["id"], f"與 Journey 同前綴的 TDD Slice 必須排在 {items[at]['id']} 之後")
                )
            if case["prefix"] != journey_prefix and index > at:
                results.append(
                    finding("story_order", case["id"], f"與 Journey 不同前綴的 TDD Slice 必須排在 {items[at]['id']} 之前")
                )
    return results


def check_nfr_coverage(spec: str, lines: list[str]) -> list[dict]:
    listed = set()
    for cells in table_rows(section_lines(lines, "NFR 涵蓋"))[1:]:
        match = NFR_RE.match(cells[0]) if cells else None
        if match:
            listed.add(match.group(0))
    missing = sorted(set(NFR_RE.findall(spec)) - listed, key=lambda r: int(r.split("-")[1]))
    return [finding("nfr_coverage", req, "「NFR 涵蓋」表沒有列出這條 NFR") for req in missing]


def check_coverage(lines: list[str], cases: list[dict]) -> list[dict]:
    prefixes = {case["prefix"] for case in cases}
    rows = table_rows(section_lines(lines, "需求涵蓋"))
    results: list[dict] = []
    if not rows or "案例" not in rows[0]:
        return [finding("coverage", "需求涵蓋", "需求涵蓋表必須有「案例」欄")]
    column = rows[0].index("案例")
    table: dict[str, set[str]] = {}
    for cells in rows[1:]:
        req = REQ_RE.match(cells[0]) if cells else None
        if req and column < len(cells):
            table.setdefault(req.group(0), set()).update(expand_ids(cells[column], prefixes))
    cited: dict[str, set[str]] = {}
    for case in cases:
        for req in REQ_RE.findall(field_text(case, "需求依據")):
            cited.setdefault(req, set()).add(case["id"])
    for req in sorted(set(table) | set(cited)):
        in_table = table.get(req, set())
        in_cases = cited.get(req, set())
        if in_table != in_cases:
            results.append(
                finding(
                    "coverage",
                    req,
                    f"需求涵蓋表多列 {sorted(in_table - in_cases)}，案例需求依據多列 {sorted(in_cases - in_table)}",
                )
            )
    return results


CANDIDATE_TITLE = "## 候選情境表"
CANDIDATE_COLUMNS = "操作者 對方狀態 時間點 操作 預期結果 觀測時機 需求依據 去向".split()
VERSION_MARKER = "<!-- testplan:v7 -->"


def check_candidates(lines: list[str], cases: list[dict]) -> list[dict]:
    """Check row structure and destinations. Business coverage needs review."""
    headings = [i for i, line in enumerate(lines) if line.strip() == CANDIDATE_TITLE]
    if len(headings) != 1:
        return [finding("candidate_table", CANDIDATE_TITLE, "須有一張候選情境表")]
    rows = []
    for number, line in enumerate(lines[headings[0] + 1:], headings[0] + 2):
        if line.startswith("## "):
            break
        if line.strip():
            rows.append((number, line.strip()))
    if len(rows) < 3:
        return [finding("candidate_table", CANDIDATE_TITLE, "表頭、分隔線及情境列不可缺少")]
    known = {case["id"] for case in cases}
    results = []
    for index, (number, line) in enumerate(rows):
        location = f"第 {number} 行"
        cells = [cell.strip() for cell in line[1:-1].split("|")]
        if not (line.startswith("|") and line.endswith("|") and len(cells) == 8 and all(cells)):
            results.append(finding("candidate_format", location, "須填滿八欄，包含去向"))
            continue
        if index < 2:
            valid = cells == CANDIDATE_COLUMNS if index == 0 else all(
                re.fullmatch(r":?-{3,}:?", cell) for cell in cells
            )
            if not valid:
                results.append(finding("candidate_format", location, "表頭或分隔線不符"))
            continue
        expected, target = cells[4], cells[7]
        question = re.fullmatch(r"待釐清問題：\s*[^？?\s].*[？?]", target)
        if re.search(r"未定|待定|待釐清|無法決定|尚未決定|不明確|TBD", expected, re.I):
            if not question:
                results.append(finding("candidate_question", location, "未定預期須列出待釐清問題"))
        if question:
            results.append(finding("candidate_pending", location, "回到 Phase 2 釐清，暫停交付"))
        elif target not in known and not re.fullmatch(r"不適用：\s*\S.*", target):
            results.append(finding("candidate_target", location, "去向須為既有案例、待釐清問題或附理由的不適用"))
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="查核 testplan.md 的機械式規則，輸出 JSON")
    parser.add_argument("--spec", required=True, type=Path, help="目標 spec.md 路徑")
    parser.add_argument("--testplan", required=True, type=Path, help="testplan.md 路徑")
    args = parser.parse_args()

    spec = read(args.spec)
    plan = read(args.testplan)
    skeleton = read(Path(__file__).resolve().parent.parent / "templates" / "testplan.md")
    lines = plan.splitlines()
    cases, stories = parse_cases(lines)

    findings: list[dict] = []
    findings += check_requirements(spec, plan)
    findings += check_placeholders(lines)
    # Unmarked plans from earlier versions use the original skeleton.
    if VERSION_MARKER in plan or "候選情境表" in plan:
        findings += check_candidates(lines, cases)
    else:
        skeleton = skeleton.replace(VERSION_MARKER, "")
        skeleton = skeleton[:skeleton.index(CANDIDATE_TITLE)] + skeleton[skeleton.index("## 開發順序"):]
    findings += check_skeleton(skeleton, lines)
    findings += check_fields(cases)
    findings += check_ids(cases)
    findings += check_references(plan, cases)
    findings += check_continuation(cases)
    findings += check_journeys(cases)
    findings += check_paths(lines)
    findings += check_development_order(spec, lines, stories)
    findings += check_story_sections(cases)
    findings += check_nfr_coverage(spec, lines)
    findings += check_coverage(lines, cases)

    print(json.dumps({"findings": findings}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
