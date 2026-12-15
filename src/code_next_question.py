def main(sql_json):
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
        nid = int(r.get("id") or 0)
        cap = str(r.get("capability") or "")
        q = str(r.get("question") or "")
        return {
            "has_next": True,
            "next_qid": nid,
            "next_reply": f"下一题（能力点：{cap}）\n\n{q}\n\n请继续回答。",
        }

    return {"has_next": False, "next_qid": 0, "next_reply": ""}