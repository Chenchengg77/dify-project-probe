def main(sql_json, project_name: str):
    rows = []
    try:
        if isinstance(sql_json, list) and sql_json:
            rows = sql_json[0].get("result", []) or []
        elif isinstance(sql_json, dict):
            rows = sql_json.get("result", []) or []
    except Exception:
        rows = []

    if rows:
        r = rows[0]
        qid = int(r.get("id") or 0)
        cap = str(r.get("capability") or "")
        q = str(r.get("question") or "")
        reply = (
            f"第 1 题（能力点：{cap}）\n\n{q}\n\n"
            "请直接回答，我会根据参考答案给这道题打分。"
        )
        return {"qid": qid, "project_to_set": str(project_name), "reply": reply}

    return {
        "qid": 0,
        "project_to_set": "",
        "reply": "题库里没有找到这个项目的题。请先运行「项目追问采集器」，或检查项目名是否一致。",
    }