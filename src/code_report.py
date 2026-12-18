def main(sql_json, project: str):
    """把汇总查询的 JSON 行拼成报告式 Markdown（供 Markdown Exporter 导出 DOCX）。"""
    rows = []
    try:
        if isinstance(sql_json, list) and sql_json:
            rows = sql_json[0].get("result", []) or []
        elif isinstance(sql_json, dict):
            rows = sql_json.get("result", []) or []
    except Exception:
        rows = []

    def num(r):
        try:
            return float(r.get("score") or 0)
        except Exception:
            return 0.0

    rows = sorted(rows, key=num)
    n = len(rows)
    avg = round(sum(num(r) for r in rows) / n, 1) if n else 0

    lines = [f"# 面试成绩单 · {project or '未命名项目'}", ""]
    lines.append(f"共 {n} 题 ｜ 平均分 {avg}")
    if n:
        lines.append(
            f"最高分 {rows[-1].get('score')}（{rows[-1].get('capability','')}）｜ "
            f"最低分 {rows[0].get('score')}（{rows[0].get('capability','')}）"
        )
    lines += ["", "## 成绩一览", "", "| 能力点 | 得分 |", "|---|---|"]
    for r in rows:
        lines.append(f"| {r.get('capability','')} | {r.get('score','')} |")
    lines += ["", "## 逐题点评", ""]
    for i, r in enumerate(rows, 1):
        lines.append(f"### {i}. {r.get('capability','')}（{r.get('score','')} 分）")
        lines.append("")
        lines.append(f"**问题**：{r.get('question','')}")
        lines.append("")
        lines.append(f"**点评**：{r.get('feedback','')}")
        lines.append("")
    return {"report": "\n".join(lines)}
