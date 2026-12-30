"""Tính mọi con số của lượt đo 29/12/2026 từ các dòng thô trong du-lieu/. Chỉ cần Python 3.9+.

  python3 cong-cu/tinh-so-lieu.py [thư mục dữ liệu] [đuôi tệp, mặc định -29-12; lượt tối: -29-12-toi]

Yêu cầu lỗi được đếm và in ra, không bị bỏ im lặng. Phần nào không có tệp dữ liệu thì bỏ qua và báo.
"""
import csv, math, os, random, statistics as st, sys
from collections import defaultdict

GOC = sys.argv[1] if len(sys.argv) > 1 and __name__ == "__main__" else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "du-lieu")
DUOI = sys.argv[2] if len(sys.argv) > 2 and __name__ == "__main__" else "-29-12"


def doc(ten):
    tep = os.path.join(GOC, ten + DUOI + ".csv")
    if not os.path.exists(tep):
        print("(không có " + os.path.basename(tep) + ", bỏ qua phần này)")
        return []
    with open(tep, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def phan_vi(xs, q):
    """Phân vị theo hạng gần nhất; mẫu nhỏ thì p95 chính là giá trị lớn nhất."""
    xs = sorted(xs)
    return xs[max(0, math.ceil(q * len(xs)) - 1)]


def tai():
    """{(model, đoán trước, luồng): số liệu}. Tổng token/giây = token ra của cả đợt / thời gian cả đợt."""
    nhom = defaultdict(list)
    for r in doc("yeu-cau"):
        if r["phep"] == "tai":
            nhom[r["model"], int(r["doan_truoc"]), int(r["muc"])].append(r)
    kq = {}
    for k, rs in nhom.items():
        tot = [r for r in rs if not r["loi"] and r["token_ra"] and r["cho_chu_dau_s"]]
        if not tot:
            print(f"{k}: cả {len(rs)} yêu cầu đều lỗi hoặc không có số token")
            continue
        dot = defaultdict(list)
        for r in tot:
            dot[r["lan"]].append(r)
        tong = [sum(int(r["token_ra"]) for r in d) / float(d[0]["ca_dot_s"]) for d in dot.values()]
        cho = [float(r["cho_chu_dau_s"]) for r in tot]
        rieng = [(int(r["token_ra"]) - 1) / (float(r["tong_s"]) - float(r["cho_chu_dau_s"])) for r in tot]
        kq[k] = dict(yeu_cau=len(rs), loi=len(rs) - len(tot), tong=st.median(tong), tong_min=min(tong), tong_max=max(tong),
                     rieng=st.median(rieng), cho=st.median(cho), cho95=phan_vi(cho, .95),
                     giay=sum(float(d[0]["ca_dot_s"]) for d in dot.values()), token=sum(int(r["token_ra"]) for r in tot))
    return kq


def dai():
    """Đầu vào dài, trả lời 1 token. Dùng tổng thời gian cho mọi model vì một model không báo mốc chữ đầu."""
    nhom = defaultdict(list)
    for r in doc("yeu-cau"):
        if r["phep"] == "dai":
            nhom[r["model"], int(r["muc"])].append(r)
    kq = {}
    for k, rs in nhom.items():
        tot = [r for r in rs if not r["loi"]]
        s = [float(r["tong_s"]) for r in tot]
        kq[k] = dict(yeu_cau=len(rs), loi=len(rs) - len(tot), vi_du=next((r["loi"] for r in rs if r["loi"]), ""),
                     giay=st.median(s) if s else None, giay_min=min(s, default=None), giay_max=max(s, default=None),
                     token=st.median(int(r["token_vao"]) for r in tot) if tot else None,
                     toc=st.median(int(r["token_vao"]) / float(r["tong_s"]) for r in tot) if tot else None)
    return kq


def dien(t):
    """Công suất trung bình của các giây GPU bận >= 90 %, và joule mỗi token ra = công suất x thời gian đợt / token."""
    nhom = defaultdict(list)
    for r in doc("cong-suat"):
        if r["luong"] and int(r["gpu_phan_tram"]) >= 90:
            nhom[r["model"], int(r["luong"])].append(float(r["watt"]))
    return {k: dict(mau=len(w), watt=st.mean(w), joule=st.mean(w) * t[k[0], 1, k[1]]["giay"] / t[k[0], 1, k[1]]["token"]) for k, w in nhom.items() if (k[0], 1, k[1]) in t}


def khoang_bai(v, boots=10000):
    """Bootstrap theo bài: rút lại cả bài, nên các lượt của một bài luôn đi cùng nhau."""
    n, g = len(v), random.Random(1)
    bs = sorted(sum(g.choices(v, k=n)) / n for _ in range(boots))
    return 100 * sum(v) / n, 100 * bs[int(.025 * boots)], 100 * bs[int(.975 * boots) - 1]


def diem():
    """{cột: (đạt trung bình %, dưới, trên)}. Khoảng tin cậy bootstrap theo bài."""
    rows, kq = doc("diem"), {}
    for c in rows[0] if rows else []:
        if c != "bai":
            v = [float(r[c]) for r in rows if r[c] != ""]
            kq[c] = khoang_bai(v)
    return kq


def cap(a, b, boots=10000, hoan_vi=20000):
    """b - a theo từng bài: chênh, khoảng tin cậy bootstrap, p hoán vị dấu."""
    d = [float(r[b]) - float(r[a]) for r in doc("diem") if r[a] != "" and r[b] != ""]
    n, m, g = len(d), sum(d) / len(d), random.Random(1)
    bs = sorted(sum(g.choices(d, k=n)) / n for _ in range(boots))
    p = (1 + sum(abs(sum(g.choice((1, -1)) * x for x in d)) / n >= abs(m) - 1e-12 for _ in range(hoan_vi))) / (hoan_vi + 1)
    return n, 100 * m, 100 * bs[int(.025 * boots)], 100 * bs[int(.975 * boots) - 1], p


if __name__ == "__main__":
    assert khoang_bai([1.0] * 5) == (100, 100, 100) and khoang_bai([0, .5, 1] * 20)[1] < 50 < khoang_bai([0, .5, 1] * 20)[2] and phan_vi([1, 2, 3], .95) == 3
    t = tai()
    MODEL = list(dict.fromkeys(k[0] for k in t))
    print("== Tải: trả lời đúng 512 token, 3 đợt mỗi mức")
    print("model đoán_trước luồng yêu_cầu lỗi | tổng tok/s trung vị (thấp-cao) | mỗi yêu cầu tok/s | chờ chữ đầu trung vị, p95 (s)")
    for k, v in sorted(t.items(), key=lambda x: (MODEL.index(x[0][0]), -x[0][1], x[0][2])):
        print(f"{k[0]:8}{k[1]:2}{k[2]:4}{v['yeu_cau']:4}{v['loi']:3} | {v['tong']:6.0f} ({v['tong_min']:.0f}-{v['tong_max']:.0f}) | {v['rieng']:6.1f} | {v['cho']:.2f} {v['cho95']:.2f}")
    print("== Tăng sản lượng")
    for m in MODEL:
        print(m, " ".join(f"{a}->{b}: x{t[m, 1, b]['tong'] / t[m, 1, a]['tong']:.2f}" for a, b in ((1, 8), (8, 32), (1, 32)) if (m, 1, a) in t and (m, 1, b) in t))
    print("== Bật so với tắt đoán trước (tổng tok/s)")
    for m in MODEL:
        print(m, " ".join(f"{n} luồng: x{t[m, 1, n]['tong'] / t[m, 0, n]['tong']:.2f}" for n in (1, 8, 32) if (m, 0, n) in t and (m, 1, n) in t) or "chưa đo")
    print("== Đầu vào dài (cùng văn bản, số token khác nhau vì bộ tách từ khác nhau)")
    d = dai()
    MODEL += [m for m in dict.fromkeys(k[0] for k in d) if m not in MODEL]
    for (m, x), v in sorted(d.items(), key=lambda x: (MODEL.index(x[0][0]), x[0][1])):
        print(f"{m:8} mục tiêu {x:6} lỗi {v['loi']}/{v['yeu_cau']} {v['vi_du']}" + (f" token {v['token']:.0f} | {v['giay']:.2f} s ({v['giay_min']:.2f}-{v['giay_max']:.2f}) | {v['toc']:.0f} tok/s" if v["giay"] else ""))
    print("== Điện")
    for (m, n), v in sorted(dien(t).items(), key=lambda x: (MODEL.index(x[0][0]), x[0][1])):
        print(f"{m:8}{n:3} luồng: {v['watt']:.0f} W ({v['mau']} mẫu), {v['joule']:.2f} J/token")
    print("== Bộ nhớ"); [print(*r.values()) for r in doc("bo-nho")]
    print("== Điểm: % đạt [bootstrap 95 % theo bài]; đuôi _t0 là nhiệt độ 0")
    for k, v in diem().items():
        print(f"{k:24} {v[0]:.1f} [{v[1]:.1f}; {v[2]:.1f}]")
    print("== Nhiệt độ 0,2: số bài đạt cả 2 lượt, đạt 1 lượt, trượt cả 2")
    rows = doc("diem")
    for c in rows[0] if rows else []:
        if c != "bai" and not c.endswith("_t0"):
            v = [float(r[c]) for r in rows if r[c] != ""]
            print(f"{c:24} {v.count(1)} {v.count(.5)} {v.count(0)}")
    print("== Điểm từng phần: % ca kiểm thử đạt, trung bình trên bài")
    tp = doc("diem-tung-phan")
    for c in list(tp[0])[1:] if tp else []:
        print(f"{c:24} {100 * st.mean(float(r[c]) for r in tp):.1f}")
    print("== So theo cặp (sau trừ trước)")
    cot = diem()
    for a, b in (("muse", "qwen3.8"), ("muse_t0", "qwen3.8_t0"), ("muse", "qwen4"), ("muse", "mistral"), ("qwen4", "mistral"), ("qwen4", "gpt-oss-20b"), ("muse", "gpt-oss-20b"), ("qwen2.5-14b", "qwen2.5-coder-14b"),
                 ("qwen2.5-coder-14b", "gpt-oss-20b"), ("qwen2.5-coder-14b", "muse"), ("qwen4_t0", "qwen4_ollama_t0"), ("muse_t0", "mistral_t0"), ("muse_t0", "qwen4_t0")):
        if a not in cot or b not in cot:
            continue
        n, m, lo, hi, p = cap(a, b)
        print(f"{b} - {a}: n={n} {m:+.1f} [{lo:+.1f}; {hi:+.1f}] p={p:.4f}")
    print("== Thời gian xong một bài (giây)")
    nhom = defaultdict(list)
    for r in doc("thoi-gian-bai"):
        nhom[r["model"]].append(r)
    for m, rs in nhom.items():
        s = [float(r["giay"]) for r in rs if r["giay"]]
        print(f"{m:20} làm {len(s)}, bỏ qua vì hết giờ {len(rs) - len(s)} | trung vị {st.median(s):.1f} trung bình {st.mean(s):.1f} p95 {phan_vi(s, .95):.1f}")
