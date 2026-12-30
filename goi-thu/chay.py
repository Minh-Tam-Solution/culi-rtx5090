# Gọi một máy chủ kiểu OpenAI cho 10 bài mẫu: 2 mẫu ở T=0,2 và 1 mẫu ở T=0. Ra JSONL.
#   BASE=http://may-chu:cong/v1 MODEL=ten KEY=... EXTRA='{"reasoning_effort":"low"}' python3 chay.py > tra-loi.jsonl
import json, os, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from bai_mau import T
WRAP = "Write Python 3.12 code for the task. Standard library only. Reply with one ```python code block containing the complete solution.\n\n"
def goi(a):
    (i, p, _, _), vong, temp = a
    body = {"model": os.environ["MODEL"], "messages": [{"role": "user", "content": WRAP + p}], "max_tokens": 14000, "temperature": temp, **json.loads(os.environ.get("EXTRA") or "{}")}
    t0 = time.time()
    try:
        r = urllib.request.Request(os.environ["BASE"] + "/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json", "Authorization": "Bearer " + os.environ.get("KEY", "x")})
        d = json.load(urllib.request.urlopen(r, timeout=900))
        out = {"text": d["choices"][0]["message"].get("content") or "", "token_ra": (d.get("usage") or {}).get("completion_tokens"), "loi": None}
    except Exception as e:
        out = {"text": "", "token_ra": None, "loi": type(e).__name__}
    return {"id": i, "vong": vong, "temperature": temp, "giay": round(time.time() - t0, 2), **out}
with ThreadPoolExecutor(2) as ex:
    for o in ex.map(goi, [(t, v, temp) for v, temp in ((0, 0), (1, 0.2), (2, 0.2)) for t in T]):
        print(json.dumps(o, ensure_ascii=False), flush=True)
