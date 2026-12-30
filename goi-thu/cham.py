# Chấm: chạy mã do model viết, so từng ca. CHỈ chạy trong container không mạng (mã lạ):
#   docker run --rm --network none --read-only --tmpfs /tmp --cap-drop ALL --user 65534 -v "$PWD:/g:ro" -w /g python:3.12-slim python -B cham.py tra-loi.jsonl
#   python cham.py --tu-kiem   (chấm lời giải mẫu, phải đạt hết)
import ast, collections, json, os, re, subprocess, sys
from bai_mau import T
# Tiến trình con chỉ in giá trị tính được, tiến trình cha so với đáp án.
# Giới hạn: mã được chấm vẫn đọc được bai_mau.py trong container, nên không chống được mã cố tình gian lận.
# Muốn dùng để xếp hạng thì chạy từng bài trong container riêng, không gắn thư mục này.
HARNESS = '''
def _err(f, *a):
    try: f(*a)
    except Exception as e: return type(e).__name__
    return None
for e in BIEU_THUC:
    try: print("KQ=" + repr(eval(e)))
    except BaseException: print("KQ=!")
'''
def cham(code, cases):
    sai = [False] * len(cases)
    try:
        r = subprocess.run([sys.executable, "-I", "-c", f"{code}\nBIEU_THUC={[e for e, _ in cases]!r}\n{HARNESS}"], capture_output=True, text=True, timeout=20, env={})
        kq = [l[3:] for l in r.stdout.splitlines() if l.startswith("KQ=")]
        if r.returncode or len(kq) != len(cases): return sai
    except Exception:
        return sai
    return [dung(k, w) for k, (_, w) in zip(kq, cases)]
def dung(k, want):
    try: v = ast.literal_eval(k)
    except Exception: return False
    return v == want and type(v) == type(want)
C = {i: c for i, _, c, _ in T}
if sys.argv[1] == "--tu-kiem":
    xau = {i: cham(r, c) for i, _, c, r in T if not all(cham(r, c))}
    print(f"tự kiểm: {len(T)-len(xau)}/{len(T)} bài đạt", xau or ""); sys.exit(bool(xau))
if not os.path.exists("/.dockerenv"):
    sys.exit("Dừng: chấm là chạy mã lạ. Hãy chạy bằng lệnh docker ở đầu tệp (container không mạng).")
kq = collections.defaultdict(list)
for l in open(sys.argv[1]):
    a = json.loads(l)
    k = re.findall(r"```(?:python)?[ \t]*\n(.*?)```", a["text"], re.S)
    ok = cham(k[-1] if k else a["text"], C[a["id"]])
    kq[a["id"]].append((a["temperature"], all(ok), sum(ok), len(ok)))
    print("mau", a["id"], a["temperature"], int(all(ok)), f"{sum(ok)}/{len(ok)}")
m = [x for v in kq.values() for x in v if x[0]]; z = [x for v in kq.values() for x in v if not x[0]]
print(f"T=0,2: đạt đủ {sum(x[1] for x in m)}/{len(m)} · T=0: {sum(x[1] for x in z)}/{len(z)}")
