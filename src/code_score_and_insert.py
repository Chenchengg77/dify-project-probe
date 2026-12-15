import json, re


def _esc(s):
    s = str(s)
    s = s.replace("\\", "\\\\").replace("'", "''")
    s = s.replace("\n", "\\n").replace("\r", "\\r")
    return s


def main(text: str, qid, answer: str):
    t = (text or "").strip()
    m = re.search(r"```(?:json)?\s*(.*?)```", t, re.S)
    if m:
        t = m.group(1).strip()
    if not t.startswith("{"):
        s = t.find("{")
        e = t.rfind("}")
        if s >= 0 and e > s:
            t = t[s:e + 1]
    d = json.loads(t)
    score = int(d.get("score", 0) or 0)
    feedback = str(d.get("feedback", ""))
    sql = (
        "INSERT INTO attempts (question_id, answer, score, feedback) VALUES ("
        f"{int(qid)}, '{_esc(answer)}', {score}, '{_esc(feedback)}')"
    )
    return {"insert_sql": sql, "score": score, "feedback": feedback}