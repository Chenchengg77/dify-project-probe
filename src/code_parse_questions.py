import json, re


def _esc(s) -> str:
    """转义进 MySQL 单引号字符串：' -> ''，反斜杠、换行也要处理。"""
    s = str(s)
    s = s.replace("\\", "\\\\").replace("'", "''")
    s = s.replace("\n", "\\n").replace("\r", "\\r")
    return s


def main(text: str):
    t = (text or "").strip()
    m = re.search(r"```(?:json)?\s*(.*?)```", t, re.S)
    if m:
        t = m.group(1).strip()
    if not t.startswith("{"):
        s = t.find("{")
        e = t.rfind("}")
        if s >= 0 and e > s:
            t = t[s:e + 1]
    data = json.loads(t)
    project = str(data.get("project", "未命名项目"))[:200]
    qs = data.get("questions", [])

    # 重新采集 = 覆盖：先删该项目的历史作答与旧题，再插入新题
    project_esc = _esc(project)
    sqls = [
        "DELETE FROM attempts WHERE question_id IN "
        f"(SELECT id FROM question_bank WHERE project = '{project_esc}')",
        f"DELETE FROM question_bank WHERE project = '{project_esc}'",
    ]

    for q in qs:
        cap = _esc(q.get("capability", ""))
        layer = int(q.get("layer", 1) or 1)
        question = _esc(q.get("question", ""))
        focus = _esc(q.get("focus", ""))
        ref = _esc(q.get("reference", ""))
        pit = _esc(q.get("pitfall", ""))
        sqls.append(
            "INSERT INTO question_bank "
            "(project, capability, layer, question, focus, reference, pitfall) "
            f"VALUES ('{project_esc}', '{cap}', {layer}, '{question}', "
            f"'{focus}', '{ref}', '{pit}')"
        )

    return {
        "project": project,
        "questions": qs,
        "count": len(qs),
        "sqls": sqls,
    }
