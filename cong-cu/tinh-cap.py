"""So hai model theo cặp trên cùng bộ bài. Chạy: python3 cong-cu/tinh-cap.py [tệp.csv]"""
import csv, os, random, sys

path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "du-lieu", "diem-60-bai.csv")
rows = list(csv.DictReader(open(path, encoding="utf-8")))
col = lambda k: {r["bai"]: float(r[k]) for r in rows if r[k] not in ("", None)}

def compare(a, b, boots=10000, perms=20000):
    A, B = col(a), col(b)
    d = [B[i] - A[i] for i in sorted(A.keys() & B.keys())]
    n, m, r = len(d), sum(d) / len(d), random.Random(1)
    bs = sorted(sum(r.choice(d) for _ in range(n)) / n for _ in range(boots))
    p = (1 + sum(abs(sum(r.choice((1, -1)) * x for x in d) / n) >= abs(m) - 1e-12 for _ in range(perms))) / (perms + 1)
    print(f"{b} - {a}: n={n} {100*m:+.1f} [{100*bs[int(.025*boots)]:+.1f}; {100*bs[int(.975*boots)-1]:+.1f}] p={p:.4f}")
    return n, m

names = [k for k in rows[0] if k != "bai"]
for k in names:
    v = col(k).values()
    print(f"{k:20s} n={len(v)} trung binh={100*sum(v)/len(v):.1f}")
base = "muse_low_int8"
for k in names:
    if k != base:
        compare(base, k)
