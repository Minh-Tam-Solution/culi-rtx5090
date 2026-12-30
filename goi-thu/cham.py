# Chấm: chạy mã do model viết, so từng ca. CHỈ chạy trong container không mạng (mã lạ):
#   docker run --rm --network none --read-only --tmpfs /tmp --cap-drop ALL --user 65534 -v "$PWD:/g:ro" -w /g python:3.12-slim python -B cham.py tra-loi.jsonl
#   python cham.py --tu-kiem   (chấm lời giải mẫu, phải đạt hết)
import collections, json, re, subprocess, sys
from bai_mau import T
HARNESS = '''
def _err(f, *a):
    try: f(*a)
    except Exception as e: return type(e).__name__
    return None
import json, sys
ok = []
for e, want in CASES:
    try: ok.append(eval(e) == want and type(eval(e)) == type(want))
    except BaseException: ok.append(False)
print("\\nKQ=" + json.dumps(ok))
'''
def cham(code, cases):
    try:
        r = subprocess.run([sys.executable, "-I", "-c", f"{code}\nCASES={cases!r}\n{HARNESS}"], capture_output=True, text=True, timeout=20)
        return json.loads(r.stdout.rsplit("KQ=", 1)[1])
    except Exception:
        return [False] * len(cases)
C = {i: c for i, _, c, _ in T}
if sys.argv[1] == "--tu-kiem":
    xau = {i: cham(r, c) for i, _, c, r in T if not all(cham(r, c))}
    print(f"tự kiểm: {len(T)-len(xau)}/{len(T)} bài đạt", xau or ""); sys.exit(bool(xau))
kq = collections.defaultdict(list)
for l in open(sys.argv[1]):
    a = json.loads(l)
    k = re.findall(r"```(?:python)?[ \t]*\n(.*?)```", a["text"], re.S)
    ok = cham(k[-1] if k else a["text"], C[a["id"]])
    kq[a["id"]].append((a["temperature"], all(ok), sum(ok), len(ok)))
    print("mau", a["id"], a["temperature"], int(all(ok)), f"{sum(ok)}/{len(ok)}")
m = [x for v in kq.values() for x in v if x[0]]; z = [x for v in kq.values() for x in v if not x[0]]
print(f"T=0,2: đạt đủ {sum(x[1] for x in m)}/{len(m)} · T=0: {sum(x[1] for x in z)}/{len(z)}")
