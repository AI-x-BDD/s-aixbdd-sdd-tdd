# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Check a testplan.md against its spec.md and the testplan skeleton.

The skeleton is read from ../templates/testplan.md next to this script.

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

FIELDS = [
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
REQ_RE = re.compile(r"\b(?:FR|NFR|SC)-\d+\b")
CASE_HEADING_RE = re.compile(r"^### ([A-Z]+)-(\d+)\s+\S")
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


def parse_cases(lines: list[str]) -> list[dict]:
    """Split the testplan into case blocks keyed by their heading."""
    cases: list[dict] = []
    current: dict | None = None
    for number, line in enumerate(lines, start=1):
        heading = CASE_HEADING_RE.match(line)
        if heading:
            current = {
                "prefix": heading.group(1),
                "digits": heading.group(2),
                "id": f"{heading.group(1)}-{heading.group(2)}",
                "line": number,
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
    return cases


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
        if names != FIELDS:
            results.append(
                finding("case_fields", case["id"], f"欄位應依序為 {'、'.join(FIELDS)}，實際為 {'、'.join(names)}")
            )
    return results


def check_ids(cases: list[dict]) -> list[dict]:
    results = []
    expected: dict[str, int] = {}
    for case in cases:
        if len(case["digits"]) != 2:
            results.append(finding("case_ids", case["id"], "ID 必須是測試組前綴加兩位數"))
        want = expected.get(case["prefix"], 0) + 1
        if int(case["digits"]) != want:
            results.append(
                finding("case_ids", case["id"], f"同一組應從 01 起連號，這裡應為 {case['prefix']}-{want:02d}")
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
        if "TDD Slice" in field_text(case, "類型") and "接續" in field_text(case, "前置條件")
    ]


def check_journeys(cases: list[dict]) -> list[dict]:
    results = []
    for case in cases:
        if "Acceptance Journey" not in field_text(case, "類型"):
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


def check_coverage(lines: list[str], cases: list[dict]) -> list[dict]:
    prefixes = {case["prefix"] for case in cases}
    table: dict[str, set[str]] = {}
    inside = False
    for line in lines:
        if line.startswith("## "):
            inside = line.strip() == "## 需求涵蓋"
            continue
        if not inside or not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        req = REQ_RE.match(cells[0]) if cells else None
        if req:
            table.setdefault(req.group(0), set()).update(expand_ids(" ".join(cells[1:]), prefixes))
    cited: dict[str, set[str]] = {}
    for case in cases:
        for req in REQ_RE.findall(field_text(case, "需求依據")):
            cited.setdefault(req, set()).add(case["id"])
    results = []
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


def main() -> None:
    parser = argparse.ArgumentParser(description="查核 testplan.md 的機械式規則，輸出 JSON")
    parser.add_argument("--spec", required=True, type=Path, help="目標 spec.md 路徑")
    parser.add_argument("--testplan", required=True, type=Path, help="testplan.md 路徑")
    args = parser.parse_args()

    spec = read(args.spec)
    plan = read(args.testplan)
    skeleton = read(Path(__file__).resolve().parent.parent / "templates" / "testplan.md")
    lines = plan.splitlines()
    cases = parse_cases(lines)

    findings: list[dict] = []
    findings += check_requirements(spec, plan)
    findings += check_placeholders(lines)
    findings += check_skeleton(skeleton, lines)
    findings += check_fields(cases)
    findings += check_ids(cases)
    findings += check_references(plan, cases)
    findings += check_continuation(cases)
    findings += check_journeys(cases)
    findings += check_paths(lines)
    findings += check_coverage(lines, cases)

    print(json.dumps({"findings": findings}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
