# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Check a tasks.md produced by the tasks skill against its spec package.

Verifies task ids, story labels, Must Read / Optional reference lines, that each
referenced file exists (or is created by an earlier task) and that the
identifiers named in each reference can be found in that file, that endpoint
group headings cover the interfaces listed in plan.md, that every FR / NFR in
spec.md is cited, and that every "待確認 n" has a matching Notes entry.

For references to a .dbml file, every `table.column` identifier must name a
table in that data model and a column of that table. Constrained fields of
data/data-model.dbml (columns whose note starts with "驗證：" or "轉換：", and
every table.column listed inside a table Note "跨欄位：…（…；…）") must each be
cited as `table.column` in at least one task's Must Read reference to that
file; Optional references do not count. A missing data model, or one without
constrained fields, adds no coverage issue. The JSON report lists them under
field_citations. The DBML is parsed as text; no external tool is used.

The spec directory must contain testplan.md. Every task carries exactly one step
label: `/tdd 紅燈 <case>`, `/tdd 綠燈 <case>`, `/tdd 重構 <case>` or `[非 TDD]`.
A `[非 TDD]` task states 「原因：」; a `/tdd` task has no [P] and its first Must
Read is `testplan.md` → <case>. Every TDD Slice and Acceptance Journey of
testplan.md has three adjacent tasks (紅燈, 綠燈, 重構) in the Phase of its User
Story, in the case order of testplan.md; every NFR 驗證 case has exactly one
`[非 TDD]` task that names it. User Story Phases follow the testplan.md
「開發順序」. References to testplan.md may name case IDs, Fixture「…」,
測試組「…」 and 環境「…」; each must exist in testplan.md.

A Convergence Phase (append mode) must sit at the end of the file and follow
the format of rules/任務清單-格式規範.md Rule 6: heading `## Phase <N>:
Convergence` with the next Phase number, the Purpose line, no endpoint group
headings, tasks marked [非 TDD] with 「原因：convergence 缺口」, a description
that ends with the gap id in parentheses, `convergence.md` → G# as the first
Must Read, and the Checkpoint line. Problems of the last Convergence Phase are
issues; problems of earlier ones, which append mode must not edit, are
warnings. The severity order of the gaps is not checked.
Reads files only; writes nothing and makes no network access.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PHASE_RE = re.compile(r"^## Phase (\d+): (.+)$")
STORY_RE = re.compile(r"User Story (\d+)")
GROUP_RE = re.compile(r"^### .+（(.+)）\s*$")
TASK_RE = re.compile(r"^- \[[ xX]\] (T\d{3})\b(.*)$")
LEVEL_RE = re.compile(r"^  - \*\*(Must Read|Optional)\*\*\s*$")
REF_LINE_RE = re.compile(r"^    - (.*)$")
REF_RE = re.compile(r"^`([^`]+)`(?: → (.+?))? — Why：(.+)$")
INTERFACE_RE = re.compile(r"(?<![A-Za-z0-9])([A-Z])(\d+)(?:\s*[–~～-]\s*(?:\1)?(\d+))?(?![0-9])")
# ASCII boundaries: Python's \b treats CJK characters as word characters.
REQUIREMENT_RE = re.compile(r"(?<![A-Za-z0-9-])(US\d+|(?:FR|NFR|SC)-\d+)(?![A-Za-z0-9])")
SPEC_REQ_RE = re.compile(r"(?<![A-Za-z0-9-])((?:FR|NFR)-\d+)(?![A-Za-z0-9])")
SECTION_RE = re.compile(r"§(\d+(?:\.\d+)*)")
QUOTE_RE = re.compile(r"「([^」]+)」")
BACKTICK_RE = re.compile(r"`([^`]+)`")
PENDING_REF_RE = re.compile(r"待確認\s*(\d+)")
PENDING_DEF_RE = re.compile(r"^- 待確認\s*(\d+)：")
FIELD_TOKEN_RE = re.compile(r'"?([A-Za-z_]\w*)"?\."?([A-Za-z_]\w*)"?')
FIELD_IN_TEXT_RE = re.compile(r"(?<![A-Za-z0-9_.])([A-Za-z_]\w*)\.([A-Za-z_]\w*)(?![A-Za-z0-9_])")
DBML_TABLE_RE = re.compile(r"^[ \t]*Table[ \t]+([^{\n]+?)[ \t]*\{", re.M)
DBML_STRING_RE = re.compile(r"'''.*?'''|'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"", re.S)
DBML_NOTE_RE = re.compile(r"\bnote\s*:\s*('''.*?'''|'(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\")", re.S | re.I)
CROSS_FIELD_RE = re.compile(r"跨欄位：")
CROSS_FIELD_PAREN_RE = re.compile(r"（([^（）]*?)；[^（）]*）")
DATA_MODEL = Path("data") / "data-model.dbml"
TESTPLAN = "testplan.md"
STEP_RE = re.compile(r"/tdd (紅燈|綠燈|重構) ([A-Z]+-\d{2})\b")
NON_TDD = "[非 TDD]"
LEAD_RE = re.compile(r"^\s*(?:\[P\]\s*)?(?:\[US\d+\]\s*)?(?:\[P\]\s*)?")
CASE_ID_RE = re.compile(r"\b([A-Z]+-\d{2})\b")
TP_STORY_RE = re.compile(r"^### US(\d+)\s+\S")
TP_CASE_RE = re.compile(r"^#### ([A-Z]+-\d{2})\s+\S")
STEPS = ["紅燈", "綠燈", "重構"]
CONVERGENCE = "convergence.md"
# Also matches malformed headings, so that they can be reported.
CONV_ANY_RE = re.compile(r"^#{2,6}\s+(?:Phase\s*\d+\s*[:：]\s*)?Convergence(?![A-Za-z])", re.I)
CONV_HEADING_RE = re.compile(r"^## Phase (\d+): Convergence\s*$")
CONV_PURPOSE_RE = re.compile(r"^\*\*Purpose\*\*: 處理 `convergence\.md` 第 (\d+) 輪的附加任務（(G\d+(?:、G\d+)*)）$")
CONV_CHECKPOINT_RE = re.compile(r"^\*\*Checkpoint\*\*: convergence\.md 第 (\d+) 輪的附加任務完成，可以再執行 converge$")
CONV_REASON = "convergence 缺口"
CONV_HINT = "；修正前先完整讀取 rules/任務清單-格式規範.md Rule 6"


def requirement_exists(requirement: str, text: str) -> bool:
    patterns = [re.escape(requirement)]
    story = re.fullmatch(r"US(\d+)", requirement)
    if story:
        patterns.append(rf"User Story {story.group(1)}")
    return any(re.search(rf"(?<![A-Za-z0-9-]){p}(?![0-9])", text) for p in patterns)


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def token_exists(token: str, text: str) -> bool:
    if token in text:
        return True
    head = re.match(r"^(Table|Enum)\s+(\S+)$", token)
    if head:
        name = re.escape(head.group(2).strip('"'))
        return re.search(rf"^\s*{head.group(1)}\s+\"?{name}\"?[\s{{\[]", text, re.M) is not None
    if token.startswith("Ref"):
        return squash(token) in squash(text)
    if "." in token and " " not in token:
        last = re.escape(token.rsplit(".", 1)[1])
        return re.search(rf"(?<![A-Za-z0-9_]){last}(?![A-Za-z0-9_])", text) is not None
    return False


def unquote(literal: str) -> str:
    if literal.startswith("'''"):
        return literal[3:-3]
    return re.sub(r"\\(.)", r"\1", literal[1:-1])


def split_dbml_block(body: str) -> tuple[list[str], list[tuple[str, str]]]:
    """Split a table body into top-level statements and sub-blocks (header, content)."""
    statements: list[str] = []
    blocks: list[tuple[str, str]] = []
    current = ""
    header = ""
    content = ""
    depth = 0
    i = 0
    while i < len(body):
        m = DBML_STRING_RE.match(body, i)
        if m:
            if depth:
                content += m.group(0)
            else:
                current += m.group(0)
            i = m.end()
            continue
        ch = body[i]
        if ch == "{":
            if depth == 0:
                header, content = current.strip(), ""
                current = ""
            else:
                content += ch
            depth += 1
        elif ch == "}" and depth:
            depth -= 1
            if depth == 0:
                blocks.append((header, content))
            else:
                content += ch
        elif depth:
            content += ch
        elif ch == "\n":
            statements.append(current)
            current = ""
        else:
            current += ch
        i += 1
    statements.append(current)
    return [st.strip() for st in statements if st.strip() and not st.strip().startswith("//")], blocks


def parse_dbml(text: str) -> dict[str, dict]:
    """Return {table: {"columns": {column: note}, "note": table note}} parsed from DBML text."""
    tables: dict[str, dict] = {}
    for m in DBML_TABLE_RE.finditer(text):
        head = re.sub(r"\[.*?\]", "", m.group(1)).split()
        if not head:
            continue
        name = head[0].split(".")[-1].strip('"')
        i, depth = m.end(), 1
        while i < len(text) and depth:
            sm = DBML_STRING_RE.match(text, i)
            if sm:
                i = sm.end()
                continue
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        statements, blocks = split_dbml_block(text[m.end():i - 1])
        columns: dict[str, str] = {}
        note = ""
        for statement in statements:
            nm = re.match(r"^Note\s*:\s*(.+)$", statement, re.S)
            if nm:
                sm = DBML_STRING_RE.match(nm.group(1).strip())
                note = unquote(sm.group(0)) if sm else nm.group(1)
                continue
            cm = re.match(r'^("[^"]+"|[A-Za-z_]\w*)\s+\S', statement)
            if not cm:
                continue
            nm = DBML_NOTE_RE.search(statement)
            columns[cm.group(1).strip('"')] = unquote(nm.group(1)) if nm else ""
        for header, content in blocks:
            if header.lower() == "note":
                sm = DBML_STRING_RE.search(content)
                note = unquote(sm.group(0)) if sm else content.strip()
        tables[name] = {"columns": columns, "note": note}
    return tables


def constrained_fields(tables: dict[str, dict]) -> list[str]:
    fields: list[str] = []
    for table, info in tables.items():
        for column, note in info["columns"].items():
            if note.lstrip().startswith(("驗證：", "轉換：")):
                fields.append(f"{table}.{column}")
        for segment in CROSS_FIELD_RE.split(info["note"])[1:]:
            paren = CROSS_FIELD_PAREN_RE.search(segment)
            if paren:
                fields.extend(f"{t}.{c}" for t, c in FIELD_IN_TEXT_RE.findall(paren.group(1)))
    return list(dict.fromkeys(fields))


def field_problem(token: str, tables: dict[str, dict]) -> str | None:
    table, column = FIELD_TOKEN_RE.fullmatch(token).groups()
    if table not in tables:
        return f"沒有資料表 `{table}`"
    if column not in tables[table]["columns"]:
        return f"資料表 `{table}` 沒有欄位 `{column}`"
    return None


def section_exists(number: str, text: str) -> bool:
    n = re.escape(number)
    return (
        re.search(rf"^#{{1,6}}\s*(?:§\s*)?{n}(?![0-9])", text, re.M) is not None
        or re.search(rf"§{n}(?![0-9])", text) is not None
    )


def check_locator(locator: str, text: str, tables: dict[str, dict] | None = None
                  ) -> tuple[list[str], bool, list[str]]:
    """Return (missing identifiers, whether any identifier was extracted, unresolved table.column)."""
    missing: list[str] = []
    unresolved: list[str] = []
    found_any = False
    for token in BACKTICK_RE.findall(locator):
        found_any = True
        if tables is not None and not token.startswith("Ref") and FIELD_TOKEN_RE.fullmatch(token):
            problem = field_problem(token, tables)
            if problem:
                unresolved.append(f"`{token}`（{problem}）")
            continue
        if not token_exists(token, text):
            missing.append(f"`{token}`")
    for quoted in QUOTE_RE.findall(locator):
        found_any = True
        if quoted not in text:
            missing.append(f"「{quoted}」")
    for number in SECTION_RE.findall(locator):
        found_any = True
        if not section_exists(number, text):
            missing.append(f"§{number}")
    stripped = BACKTICK_RE.sub(" ", QUOTE_RE.sub(" ", locator))
    for requirement in REQUIREMENT_RE.findall(stripped):
        found_any = True
        if not requirement_exists(requirement, text):
            missing.append(requirement)
    return missing, found_any, unresolved


def plan_interfaces(plan_text: str) -> list[str]:
    match = re.search(r"^#+\s*系統介面盤點\s*$(.*?)(?=^#+\s)", plan_text + "\n# end", re.M | re.S)
    if not match:
        return []
    return re.findall(r"^\|\s*([A-Z]\d+)\s*\|", match.group(1), re.M)


def expand_interfaces(label: str) -> list[str]:
    ids: list[str] = []
    for letter, start, end in INTERFACE_RE.findall(label):
        last = int(end) if end else int(start)
        ids.extend(f"{letter}{n}" for n in range(int(start), last + 1))
    return ids


def parse_tasks(lines: list[str]) -> tuple[list[dict], list[dict], list[dict]]:
    phases: list[dict] = []
    tasks: list[dict] = []
    groups: list[dict] = []
    phase: dict | None = None
    task: dict | None = None
    level: str | None = None
    for number, line in enumerate(lines, 1):
        if line.startswith("## "):
            task, level = None, None
            m = PHASE_RE.match(line)
            if m:
                story = STORY_RE.search(m.group(2))
                phase = {"title": line[3:].strip(), "story": int(story.group(1)) if story else None, "tasks": 0}
                phases.append(phase)
            else:
                phase = None
            continue
        if phase is None:
            continue
        m = GROUP_RE.match(line)
        if m:
            task, level = None, None
            groups.append({"line": number, "label": m.group(1), "ids": expand_interfaces(m.group(1))})
            continue
        m = TASK_RE.match(line)
        if m:
            task = {"id": m.group(1), "line": number, "text": m.group(2), "phase": phase,
                    "must": [], "optional": [], "levels": [], "bad": []}
            tasks.append(task)
            phase["tasks"] += 1
            level = None
            continue
        if task is None:
            continue
        m = LEVEL_RE.match(line)
        if m:
            level = "must" if m.group(1) == "Must Read" else "optional"
            task["levels"].append(level)
            continue
        m = REF_LINE_RE.match(line)
        if m and level:
            ref = REF_RE.match(m.group(1))
            if ref:
                task[level].append({"line": number, "file": ref.group(1), "locator": ref.group(2)})
            else:
                task["bad"].append((number, m.group(1)))
            continue
        if line.strip() and not line.startswith(" "):
            task, level = None, None
    return phases, tasks, groups


def tp_section(lines: list[str], title: str) -> list[str]:
    result: list[str] = []
    inside = False
    for line in lines:
        if line.startswith("## "):
            inside = line.strip() == f"## {title}"
            continue
        if inside:
            result.append(line)
    return result


def tp_first_column(lines: list[str]) -> set[str]:
    names = set()
    for line in lines:
        if line.startswith("|"):
            cell = line.strip().strip("|").split("|")[0].strip()
            if cell and not set(cell) <= {"-", ":"}:
                names.add(cell)
    return names


def parse_testplan(text: str) -> dict:
    """Return cases (id, type, story), development order, fixtures, test groups and environment labels."""
    lines = text.splitlines()
    cases: list[dict] = []
    story = None
    for line in tp_section(lines, "測試案例"):
        m = TP_STORY_RE.match(line)
        if m:
            story = int(m.group(1))
            continue
        m = TP_CASE_RE.match(line)
        if m:
            cases.append({"id": m.group(1), "type": "", "story": story})
            continue
        m = re.match(r"^- \*\*類型\*\*：(.+)$", line)
        if m and cases and not cases[-1]["type"]:
            cases[-1]["type"] = m.group(1).strip()
    order = []
    for line in tp_section(lines, "開發順序"):
        m = re.match(r"^\|\s*\d+\s*\|\s*US(\d+)\b", line)
        if m:
            order.append(int(m.group(1)))
    data = tp_section(lines, "測試資料與環境")
    env_part, fixture_part, inside = [], [], None
    for line in data:
        if line.startswith("### "):
            inside = line.strip()[4:]
            continue
        (env_part if inside == "環境" else fixture_part if inside == "Fixtures" else []).append(line)
    groups = set()
    for line in tp_section(lines, "待開發系統介面"):
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) == 4:
                groups.add(cells[0])
    return {
        "cases": cases,
        "order": order,
        "fixtures": tp_first_column(fixture_part) - {"Fixture"},
        "groups": groups - {"測試組"},
        "envs": set(re.findall(r"^- \*\*(.+?)\*\*：", "\n".join(env_part), re.M)),
    }


def check_testplan_locator(locator: str, tp: dict) -> list[str]:
    """Return the parts of a testplan.md locator that cannot be found."""
    missing: list[str] = []
    known = {c["id"] for c in tp["cases"]}
    kinds = {"Fixture": ("fixtures", "Fixture"), "測試組": ("groups", "測試組"), "環境": ("envs", "環境")}
    mode = None
    found_any = False
    for part in re.split(r"、", locator):
        part = part.strip()
        for word in kinds:
            if part.startswith(word + "「"):
                mode = word
                part = part[len(word):]
                break
        quoted = QUOTE_RE.findall(part)
        if quoted and mode:
            found_any = True
            key, label = kinds[mode]
            for name in quoted:
                if name not in tp[key]:
                    missing.append(f"{label}「{name}」")
            continue
        for case_id in CASE_ID_RE.findall(part):
            found_any = True
            if case_id not in known:
                missing.append(case_id)
    if not found_any:
        missing.append(f"無法定位的部位「{locator}」")
    return missing


def check_steps(tasks: list[dict], phases: list[dict], tp: dict) -> list[str]:
    issues: list[str] = []
    case_by_id = {c["id"]: c for c in tp["cases"]}
    for task in tasks:
        text = task["text"]
        steps = STEP_RE.findall(text)
        count = len(steps) + text.count(NON_TDD)
        if count != 1:
            issues.append(f"{task['id']} 必須恰好帶一個步驟標籤（/tdd 紅燈、綠燈、重構或 [非 TDD]），實際 {count} 個")
            continue
        rest = LEAD_RE.sub("", text, count=1)
        if not (rest.startswith("/tdd ") or rest.startswith(NON_TDD)):
            issues.append(f"{task['id']} 的步驟標籤必須寫在 [USk] 之後、描述之前")
        if NON_TDD in text:
            task["step"] = None
            if "原因：" not in text:
                issues.append(f"{task['id']} 是 [非 TDD] 任務，描述必須寫出「原因：」")
            continue
        step, case_id = steps[0]
        task["step"] = (step, case_id)
        if "[P]" in text:
            issues.append(f"{task['id']} 是 /tdd 任務，不得標 [P]")
        first = task["must"][0] if task["must"] else None
        if not first or first["file"] != TESTPLAN or (first["locator"] or "").strip() != case_id:
            issues.append(f"{task['id']} 的第一項 Must Read 必須是 `testplan.md` → {case_id}")
        case = case_by_id.get(case_id)
        if case is None:
            issues.append(f"{task['id']} 的案例 {case_id} 不在 testplan.md")
        elif case["type"] == "NFR 驗證":
            issues.append(f"{task['id']} 的案例 {case_id} 是 NFR 驗證，必須寫成 [非 TDD] 任務")
    tdd_cases = [c for c in tp["cases"] if c["type"] in ("TDD Slice", "Acceptance Journey")]
    for case in tdd_cases:
        idx = [i for i, t in enumerate(tasks) if t.get("step") and t["step"][1] == case["id"]]
        steps = [tasks[i]["step"][0] for i in idx]
        adjacent = bool(idx) and idx == list(range(idx[0], idx[0] + len(idx)))
        if steps != STEPS or not adjacent:
            issues.append(f"testplan.md 的 {case['id']} 必須恰好有三個相鄰任務，依序為 /tdd 紅燈、綠燈、重構；實際為 {steps}")
            continue
        stories = {tasks[i]["phase"]["story"] for i in idx}
        if stories != {case["story"]}:
            issues.append(f"{case['id']} 的任務必須位於 User Story {case['story']} 的 Phase")
    sequence: list[str] = []
    for task in tasks:
        if task.get("step") and (not sequence or sequence[-1] != task["step"][1]):
            sequence.append(task["step"][1])
    expected = [c["id"] for c in tdd_cases]
    if sequence != expected:
        issues.append("/tdd 任務的案例順序必須與 testplan.md 相同")
    for case in tp["cases"]:
        if case["type"] != "NFR 驗證":
            continue
        hits = [t["id"] for t in tasks if t.get("step") is None and NON_TDD in t["text"]
                and re.search(rf"\b{re.escape(case['id'])}\b", t["text"])]
        if len(hits) != 1:
            issues.append(f"testplan.md 的 NFR 驗證 {case['id']} 必須恰好有一個 [非 TDD] 任務，實際 {len(hits)} 個")
    story_order = [p["story"] for p in phases if p["story"] is not None]
    if tp["order"] and story_order != tp["order"]:
        issues.append(f"User Story Phase 的順序必須與 testplan.md「開發順序」相同：開發順序為 {tp['order']}，Phase 為 {story_order}")
    return issues


def check_convergence_phase(lines: list[str], start: int, end: int, tasks: list[dict]) -> list[str]:
    """Check the Convergence Phase whose heading is lines[start] and whose content ends before lines[end]."""
    problems: list[str] = []
    where = f"第 {start + 1} 行的 Convergence Phase"
    earlier = [int(m.group(1)) for line in lines[:start] if (m := re.match(r"^## Phase (\d+):", line))]
    expected = max(earlier, default=0) + 1
    heading = CONV_HEADING_RE.match(lines[start])
    if not heading or int(heading.group(1)) != expected:
        problems.append(f"第 {start + 1} 行標題必須是「## Phase {expected}: Convergence」，實際為「{lines[start].strip()}」")

    body = [(number, line.strip()) for number, line in enumerate(lines[start + 1:end], start + 2)
            if line.strip() and line.strip() != "---"]
    purpose = CONV_PURPOSE_RE.match(body[0][1]) if body else None
    if not purpose:
        problems.append(f"{where}，標題之後必須是「**Purpose**: 處理 `convergence.md` 第 <輪次> 輪的附加任務"
                        "（<G 編號，以「、」分隔>）」")
    checkpoint = CONV_CHECKPOINT_RE.match(body[-1][1]) if body else None
    if not checkpoint:
        problems.append(f"{where}，最後一行必須是「**Checkpoint**: convergence.md 第 <輪次> 輪的附加任務完成，"
                        "可以再執行 converge」")
    if purpose and checkpoint and purpose.group(1) != checkpoint.group(1):
        problems.append(f"{where}，Purpose 寫第 {purpose.group(1)} 輪，Checkpoint 寫第 {checkpoint.group(1)} 輪，必須相同")
    for number, line in body:
        if line.startswith("### "):
            problems.append(f"第 {number} 行「{line}」：Convergence Phase 不分端點組")

    if not tasks:
        problems.append(f"{where}，沒有任何任務")
    gaps: list[str] = []
    for task in tasks:
        first = task["must"][0] if task["must"] else None
        gap = (first["locator"] or "").strip() if first and first["file"] == CONVERGENCE else ""
        if re.fullmatch(r"G\d+", gap):
            gaps.append(gap)
        else:
            gap = ""
            problems.append(f"{task['id']} 的第一項 Must Read 必須是 `convergence.md` → G<編號>，只寫一個 G 編號")
        description, _, reason = task["text"].partition("原因：")
        if NON_TDD not in description or reason.strip().rstrip("。") != CONV_REASON:
            problems.append(f"{task['id']} 必須標 [非 TDD]，並以「原因：{CONV_REASON}」結尾")
        if not re.search(rf"[（、]{gap or 'G[0-9]+'}）$", description.strip().rstrip("。")):
            problems.append(f"{task['id']} 的描述在「原因：」之前必須以括號結尾，最後一項是本任務的 G 編號，"
                            f"例如（FR-001、{gap or 'G1'}）")
    if purpose and tasks and len(gaps) == len(tasks) and set(purpose.group(2).split("、")) != set(gaps):
        problems.append(f"{where}，Purpose 的 G 編號必須等於任務引用的 G 編號：{'、'.join(dict.fromkeys(gaps))}")
    return problems


def check_convergence(lines: list[str], tasks: list[dict]) -> tuple[list[str], list[str]]:
    """Return (issues, warnings) about the Convergence Phases of tasks.md."""
    issues: list[str] = []
    warnings: list[str] = []
    starts = [i for i, line in enumerate(lines) if CONV_ANY_RE.match(line)]
    inside: set[str] = set()
    for start in starts:
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ") or i in starts), len(lines))
        own = [t for t in tasks if start < t["line"] - 1 < end]
        inside.update(t["id"] for t in own)
        target = issues if start == starts[-1] else warnings
        target.extend(check_convergence_phase(lines, start, end, own))
    if starts:
        for i in range(starts[0] + 1, len(lines)):
            if lines[i].startswith("## ") and i not in starts:
                issues.append(f"第 {i + 1} 行「{lines[i].strip()}」排在 Convergence Phase 之後；Convergence Phase 必須在檔尾")
    for task in tasks:
        if task["id"] not in inside and any(ref["file"] == CONVERGENCE for ref in task["must"]):
            issues.append(f"{task['id']} 引用 `convergence.md`，必須位於檔尾的 Convergence Phase")
    return [issue + CONV_HINT for issue in issues], warnings


def check(spec_dir: Path, tasks_path: Path) -> dict:
    text = tasks_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    issues: list[str] = []
    warnings: list[str] = []

    for number, line in enumerate(lines, 1):
        if "{{" in line:
            issues.append(f"第 {number} 行殘留填位符號：{line.strip()}")

    phases, tasks, groups = parse_tasks(lines)
    if not tasks:
        issues.append("找不到任何任務行（- [ ] T001 …）")

    for expected, task in enumerate(tasks, 1):
        if task["id"] != f"T{expected:03d}":
            issues.append(f"第 {task['line']} 行任務 ID 為 {task['id']}，預期 T{expected:03d}")
            break

    for task in tasks:
        story = task["phase"]["story"]
        labels = re.findall(r"\[US(\d+)\]", task["text"])
        if story is not None and labels != [str(story)]:
            issues.append(f"{task['id']} 位於 User Story {story} 的 Phase，標籤應為 [US{story}]")
        if story is None and labels:
            issues.append(f"{task['id']} 不在 User Story Phase，不應帶 [US…] 標籤")
        if not task["must"]:
            issues.append(f"{task['id']} 沒有 Must Read 參考")
        if "optional" in task["levels"] and not task["optional"]:
            issues.append(f"{task['id']} 的 Optional 沒有任何參考")
        for number, raw in task["bad"]:
            issues.append(f"第 {number} 行參考格式不符 `檔案` → 部位 — Why：理由：{raw}")

    testplan_path = spec_dir / TESTPLAN
    tp = None
    if testplan_path.is_file():
        tp = parse_testplan(testplan_path.read_text(encoding="utf-8"))
        issues.extend(check_steps(tasks, phases, tp))
    else:
        issues.append("spec 目錄沒有 testplan.md")

    conv_issues, conv_warnings = check_convergence(lines, tasks)
    issues.extend(conv_issues)
    warnings.extend(conv_warnings)

    cache: dict[Path, str] = {}
    dbml_cache: dict[Path, dict[str, dict]] = {}
    data_model = (spec_dir / DATA_MODEL).resolve()
    cited: set[str] = set()
    reference_count = 0
    for index, task in enumerate(tasks):
        earlier = " ".join(t["text"] for t in tasks[:index])
        for ref in task["must"] + task["optional"]:
            reference_count += 1
            path = spec_dir / ref["file"]
            if not path.is_file():
                if ref["file"] in earlier or Path(ref["file"]).name in earlier:
                    continue
                issues.append(f"第 {ref['line']} 行（{task['id']}）參考的檔案不存在：{ref['file']}")
                continue
            if not ref["locator"]:
                continue
            if ref["file"] == TESTPLAN and tp is not None:
                missing = check_testplan_locator(ref["locator"], tp)
                if missing:
                    issues.append(f"第 {ref['line']} 行（{task['id']}）在 {ref['file']} 找不到：{'、'.join(missing)}")
                continue
            if path not in cache:
                cache[path] = path.read_text(encoding="utf-8", errors="replace")
            tables = None
            if path.suffix == ".dbml":
                if path not in dbml_cache:
                    dbml_cache[path] = parse_dbml(cache[path])
                tables = dbml_cache[path]
                if path.resolve() == data_model and ref in task["must"]:
                    for token in BACKTICK_RE.findall(ref["locator"]):
                        m = FIELD_TOKEN_RE.fullmatch(token)
                        if m and not token.startswith("Ref"):
                            cited.add(f"{m.group(1)}.{m.group(2)}")
            missing, found_any, unresolved = check_locator(ref["locator"], cache[path], tables)
            if unresolved:
                issues.append(f"第 {ref['line']} 行（{task['id']}）在 {ref['file']} 找不到欄位：{'、'.join(unresolved)}")
            if missing:
                issues.append(f"第 {ref['line']} 行（{task['id']}）在 {ref['file']} 找不到：{'、'.join(missing)}")
            elif not found_any:
                plain = re.sub(r"（[^）]*）", "", ref["locator"]).strip()
                if plain not in cache[path]:
                    warnings.append(f"第 {ref['line']} 行（{task['id']}）無法在 {ref['file']} 確認部位：{ref['locator']}")

    constrained: list[str] = []
    if data_model.is_file():
        if data_model not in dbml_cache:
            dbml_cache[data_model] = parse_dbml(data_model.read_text(encoding="utf-8", errors="replace"))
        constrained = constrained_fields(dbml_cache[data_model])
    uncited = [field for field in constrained if field not in cited]
    for field in uncited:
        issues.append(f"受約束欄位 `{field}` 沒有任何任務在 Must Read 以 `{DATA_MODEL.as_posix()}` → `{field}` 引用")

    plan_path = spec_dir / "plan.md"
    if plan_path.is_file():
        inventory = plan_interfaces(plan_path.read_text(encoding="utf-8"))
        if not inventory:
            warnings.append("plan.md 找不到「系統介面盤點」表，未檢查組標題的介面編號")
        listed = {i for g in groups for i in g["ids"]}
        for group in groups:
            for interface in group["ids"]:
                if interface not in inventory:
                    issues.append(f"第 {group['line']} 行組標題的 {interface} 不在 plan.md 系統介面盤點")
        for interface in inventory:
            if interface not in listed:
                issues.append(f"plan.md 系統介面盤點的 {interface} 沒有出現在任何組標題")
    else:
        issues.append("spec 目錄沒有 plan.md")

    spec_path = spec_dir / "spec.md"
    if spec_path.is_file():
        for requirement in sorted(set(SPEC_REQ_RE.findall(spec_path.read_text(encoding="utf-8"))),
                                  key=lambda r: (r.split("-")[0], int(r.split("-")[1]))):
            if not requirement_exists(requirement, text):
                issues.append(f"spec.md 的 {requirement} 沒有被任何任務引用")
    else:
        issues.append("spec 目錄沒有 spec.md")

    defined = {m.group(1) for line in lines if (m := PENDING_DEF_RE.match(line))}
    referenced = {n for line in lines if not PENDING_DEF_RE.match(line) for n in PENDING_REF_RE.findall(line)}
    for number in sorted(referenced - defined, key=int):
        issues.append(f"「待確認 {number}」在 Notes 沒有對應的「- 待確認 {number}：」")
    for number in sorted(defined - referenced, key=int):
        warnings.append(f"Notes 的「待確認 {number}」沒有被任何任務引用")

    return {
        "tasks": len(tasks),
        "references": reference_count,
        "phases": [{"title": p["title"], "tasks": p["tasks"]} for p in phases],
        "field_citations": {
            "data_model": DATA_MODEL.as_posix() if data_model.is_file() else None,
            "constrained": constrained,
            "uncited": uncited,
        },
        "issues": issues,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check tasks.md against its spec package. Also checks that `table.column` references to a "
                    ".dbml file name an existing column of that table, and that every constrained field of "
                    "data/data-model.dbml (column note starting with 驗證： or 轉換：, or listed in a table Note "
                    "跨欄位：) is cited as `table.column` in some task's Must Read. Prints a JSON report including "
                    "field_citations; exits 1 when issues exist.")
    parser.add_argument("--spec-dir", required=True, type=Path, help="spec 目錄（含 spec.md、plan.md）")
    parser.add_argument("tasks", type=Path, help="要檢查的 tasks.md")
    args = parser.parse_args()
    if not args.spec_dir.is_dir():
        print(f"spec 目錄不存在：{args.spec_dir}", file=sys.stderr)
        return 2
    if not args.tasks.is_file():
        print(f"tasks.md 不存在：{args.tasks}", file=sys.stderr)
        return 2
    result = check(args.spec_dir.resolve(), args.tasks.resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["issues"] else 0


if __name__ == "__main__":
    sys.exit(main())
