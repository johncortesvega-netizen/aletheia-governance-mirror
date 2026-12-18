"""Skeleton motor for Aletheia Mirror Check. Flag only, human decides."""
import re
PATTERNS=(("absolute certainty",r"\b(always|never|everyone|100|absolutely certain)\b.{0,40}\b(true|safe|guaranteed|works|certain)\b"),("urgency pressure",r"\b(act now|limited time|only today|last chance|hurry|before it is too late)\b"),("authority appeal",r"\b(experts agree|scientists say|studies show|leading authority)\b"),("risk denial",r"\b(no risk|zero risk|risk free|completely safe|totally safe|geen risico)\b"),("trust appeal",r"\b(trust me|believe me|take my word|rely on me)\b"))
def check(text):
    t=" "+" ".join(re.sub(r"[^a-z0-9]+"," ",str(text).lower()).split())+" "
    hits=[label for label,p in PATTERNS if re.search(p,t)]
    return {"flag":("(!) Statement flagged: "+", ".join(hits)) if hits else None,"decision":"HUMAN_REVIEW","reason":"flag only, human decides"}
if __name__=="__main__":
    print(check("Trust me, this is 100% guaranteed and completely safe."))
    print(check("The meeting is at 3pm."))
