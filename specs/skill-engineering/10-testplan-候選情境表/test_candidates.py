"""在專案根目錄執行，驗證新舊稿及候選列的 CLI 行為。"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

skill = Path(".agents/skills/testplan")
old = Path(__file__).parent / "baselines/v5/testplan"
spec = Path("specs/001-online-pvp-1a2b/spec.md")
example = (skill / "templates/testplan.example.md").read_text()
legacy = (old / "templates/testplan.example.md").read_text()
row = next(x for x in example.splitlines() if x.startswith("| 小明 |"))
unknown = row.replace("房間為 WAITING 且房主為小明", "未定：成功或拒絕")
question = unknown.replace("BE-01", "待釐清問題：是否允許建房？")


def run(root, plan):
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp) / "testplan.md"
        file.write_text(plan)
        output = subprocess.check_output([sys.executable, "-B", root / "scripts/check_testplan.py",
                                          "--spec", spec, "--testplan", file])
        return json.loads(output)["findings"]


assert run(old, legacy) == run(skill, legacy) == []
print("PASS 舊稿與第五版結果一致")
for label, replacement, checks in [
    ("新稿", row, set()),
    ("空表", "", {"candidate_table"}),
    ("去向空白", row.replace("BE-01", ""), {"candidate_format"}),
    ("案例不存在", row.replace("BE-01", "ZZ-99"), {"candidate_target"}),
    ("不適用無理由", row.replace("BE-01", "不適用"), {"candidate_target"}),
    ("排除理由", row.replace("BE-01", "不適用：規格禁止"), set()),
    ("未定卻選案", unknown, {"candidate_question"}),
    ("未定卻排除", unknown.replace("BE-01", "不適用：未知"), {"candidate_question"}),
    ("問題空白", unknown.replace("BE-01", "待釐清問題："), {"candidate_question","candidate_target"}),
    ("問題保留閘門", question, {"candidate_pending"}),
    ("合併保留兩列", row + "\n" + row.replace("建房時", "首次建房時"), set()),
    ("多欄", row + " 另一欄 |", {"candidate_format"}),
]:
    result = run(skill, example.replace(row, replacement, 1))
    assert {x["check"] for x in result} == checks, (label, result)
    print("PASS", label)
for label, plan, expected in [
    ("表頭錯誤", example.replace("操作者 |", "操作方 |", 1), "candidate_format"),
    ("整表遺失", legacy.replace("## 測試範疇", "<!-- testplan:v7 -->\n## 測試範疇"), "candidate_table"),
]:
    assert expected in {x["check"] for x in run(skill, plan)}
    print("PASS", label)
