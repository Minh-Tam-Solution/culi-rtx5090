"""Vẽ 4 ảnh 1080x1350 từ du-lieu/. Cần Python 3.9+ và Chrome (biến CHROME nếu nằm chỗ khác). Chạy: python3 hinh/ve-hinh.py"""
import html, importlib.util, math, os, subprocess

DAY = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("so", os.path.join(DAY, "..", "cong-cu", "tinh-so-lieu.py"))
so = importlib.util.module_from_spec(spec); spec.loader.exec_module(so)
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
spec = importlib.util.spec_from_file_location("toi", os.path.join(DAY, "..", "cong-cu", "tinh-so-lieu.py"))
toi = importlib.util.module_from_spec(spec); spec.loader.exec_module(toi); toi.DUOI = "-29-12-toi"  # lượt tối: Qwen3.8 và Mistral
NEN, CHU, PHU, LUOI, XANH, XAM, XAM2 = "#FFFBF2", "#262626", "#5A5A55", "#E3DFD4", "#446344", "#8A8A8A", "#BAB8B0"
MAU = {"muse": XANH, "qwen3.8": "#8CA85D", "qwen4": XAM, "mistral": "#F7B90B"}
TEN = {"muse": "Muse 30B, dense", "qwen3.8": "Qwen3.8 27B, dense", "qwen4": "Qwen4 35B, MoE vừa card", "mistral": "Mistral 95B, MoE một phần ở RAM"}


def gop(sang, toi_):
    """Mistral và Qwen3.8 lấy lượt tối, Muse và Qwen4 lấy lượt sáng."""
    return {**{k: v for k, v in sang.items() if k[0] in ("muse", "qwen4")}, **{k: v for k, v in toi_.items() if k[0] in ("mistral", "qwen3.8")}}


def so_vn(x, le=0):
    return f"{x:,.{le}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def chu(x, y, t, co=28, dam=400, mau=CHU, neo="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{co}" font-weight="{dam}" fill="{mau}" text-anchor="{neo}" stroke="{NEN}" stroke-width="8" stroke-linejoin="round" paint-order="stroke">{html.escape(t)}</text>'


def dong(x, y, ds, co=28, cach=1.36, **k):
    return "".join(chu(x, y + i * co * cach, d, co, **k) for i, d in enumerate(ds))


def ke(x1, y1, x2, y2, mau=LUOI, day=1, them=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{mau}" stroke-width="{day}" {them}/>'


def cot_ngang(x, y, w, h, mau):
    """Thanh ngang: vuông ở gốc, bo 4 px ở đầu dữ liệu."""
    r = min(4, w / 2)
    return f'<path d="M{x},{y}h{w-r:.1f}q{r},0 {r},{r}v{h-2*r}q0,{r} -{r},{r}h-{w-r:.1f}z" fill="{mau}"/>'


def anh(ten, tieu_de, phu_de, than, ghi_chu):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350" font-family="Roboto, Arial, sans-serif">'
           f'<rect width="1080" height="1350" fill="{NEN}"/>' + dong(64, 104, tieu_de, 48, 1.22, dam=700)
           + dong(64, 104 + 58.6 * len(tieu_de), phu_de, 28, mau=PHU) + than
           + ke(64, 1296 - 32 * len(ghi_chu), 1016, 1296 - 32 * len(ghi_chu)) + dong(64, 1334 - 32 * len(ghi_chu), ghi_chu, 24, 1.33, mau=PHU) + "</svg>")
    tep = os.path.join(DAY, ten)
    with open(tep + ".svg", "w", encoding="utf-8") as f:
        f.write(svg)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--window-size=1080,1350",
                    "--screenshot=" + tep + ".png", "file://" + tep + ".svg"], check=True, stderr=subprocess.DEVNULL)
    os.remove(tep + ".svg")


def hinh_diem():
    d, X = {**so.diem(), "qwen3.8": toi.diem()["qwen3.8"]}, lambda v: 400 + v * 5.4
    than = "".join(ke(X(v), 384, X(v), 1112) + chu(X(v), 1148, f"{v} %", 26, mau=PHU, neo="middle") for v in (0, 25, 50, 75, 100))
    y = 372
    for nhom, mau, ds in (("Model dùng năm 2025, chạy lại 29/12/2026 bằng Ollama", XAM, [("qwen2.5-14b", "Qwen2.5 14B"), ("qwen2.5-coder-14b", "Qwen2.5-Coder 14B"), ("gpt-oss-20b", "gpt-oss 20B")]),
                          ("Model dùng năm 2026, chạy bằng Basalt", XANH, [("qwen4", "Qwen4 35B-A3B"), ("qwen3.8", "Qwen3.8 27B"), ("muse", "Muse 1.5 30B"), ("mistral", "Mistral 5 Nano 95B")])):
        than += f'<rect x="60" y="{y-34}" width="960" height="46" fill="{NEN}"/>' + chu(64, y, nhom, 30, 700); y += 72
        for cot, ten in ds:
            p, a, b = d[cot]
            than += chu(64, y + 10, ten, 30) + ke(X(a), y, X(b), y, mau, 6, 'stroke-linecap="round"')
            than += f'<circle cx="{X(p):.1f}" cy="{y}" r="13" fill="{mau}" stroke="{NEN}" stroke-width="3"/>' + chu(X(p), y - 26, so_vn(p, 1) + " %", 30, 700, neo="middle")
            y += 86
        y += 26
    anh("1-diem-xua-va-nay", ["60 bài viết code, cùng một card:", "model năm trước và model năm nay"], ["Tỉ lệ bài qua mọi ca kiểm thử. Vạch ngang: khoảng tin cậy 95 %."], than,
        ["Đo 29/12/2026, một card RTX 5090 32 GB, nhiệt độ 0,2, mỗi bài 2 lượt, khoảng bootstrap", "theo bài. Bài tự soạn, chưa công khai. Hai nhóm khác engine, bản nén và độ dài ngữ cảnh.", "Muse và Mistral: so theo cặp chưa thấy khác biệt."])


def hinh_tai():
    t, ns = gop(so.tai(), toi.tai()), (1, 4, 8, 16, 32)
    X, Y = lambda n: 150 + (math.log2(n)) * 110, lambda v: 1080 - v / 3000 * 700
    than = "".join(ke(150, Y(v), 700, Y(v)) + chu(134, Y(v) + 9, so_vn(v), 26, mau=PHU, neo="end") for v in (0, 1000, 2000, 3000))
    than += "".join(chu(X(n), 1122, str(n), 28, mau=PHU, neo="middle") for n in ns) + chu(425, 1164, "Số yêu cầu cùng lúc", 28, mau=PHU, neo="middle") + chu(64, 344, "token/giây, cộng mọi yêu cầu", 26, mau=PHU)
    for m in ("mistral", "qwen3.8", "qwen4", "muse"):
        co = [n for n in ns if (m, 1, n) in t]
        than += f'<polyline fill="none" stroke="{MAU[m]}" stroke-width="5" stroke-linejoin="round" points="' + " ".join(f"{X(n):.1f},{Y(t[m,1,n]['tong']):.1f}" for n in co) + '"/>'
        than += "".join(f'<circle cx="{X(n):.1f}" cy="{Y(t[m,1,n]["tong"]):.1f}" r="9" fill="{MAU[m]}" stroke="{NEN}" stroke-width="3"/>' for n in co)
        y = {"qwen4": 420, "muse": 610, "qwen3.8": 800, "mistral": 960}[m]
        ten, loai = TEN[m].split(", ")
        than += chu(728, y, so_vn(t[m, 1, 32]["tong"]), 36, 700) + chu(728, y + 36, ten, 28, 700) + chu(728, y + 70, loai, 26)
        than += chu(728, y + 104, f"8 lên 32: tăng {so_vn(t[m, 1, 32]['tong'] / t[m, 1, 8]['tong'], 1)} lần", 26, mau=PHU)
    anh("2-thong-luong", ["Thêm người dùng cùng lúc,", "tổng tốc độ tăng tới đâu"], ["Câu hỏi ngắn, mỗi câu trả lời đúng 512 token, trung vị của 3 đợt."], than,
        ["Đo 29/12/2026, một card RTX 5090 32 GB, Basalt 0.11.0, ngữ cảnh tối đa 131.072 token.", "Bốn model còn khác nhau ở nhiều thứ ngoài dense hay MoE. Mistral dùng số buổi tối; buổi", "sáng nó chậm hơn. Qwen3.8 chỉ đo ở 1, 8 và 32 yêu cầu."])


def hinh_dai():
    d = gop(so.dai(), toi.dai())
    than, y, X0, S = "", 366, 64, 44
    for muc, ten in ((16000, "Văn bản ngắn"), (64000, "Văn bản vừa"), (125000, "Văn bản dài")):
        than += chu(64, y, f"{ten}: khoảng {so_vn(round(d['muse', muc]['token'], -3) / 1000)} nghìn token theo cách đếm của Muse", 28, 700); y += 24
        for m in ("muse", "qwen3.8", "qwen4", "mistral"):
            v = d.get((m, muc), {}).get("giay")
            if (m, muc) not in d:
                than += chu(X0, y + 27, "Qwen3.8: chưa đo mức này", 26, mau=PHU)
            elif v is None:
                than += chu(X0, y + 27, "Qwen4: bị từ chối (ước khoảng 165 nghìn token, quá trần 131.072)", 26, mau=PHU)
            else:
                w = max(4, v * S)
                than += cot_ngang(X0, y + 6, w, 24, MAU[m])
                nhan = f"{so_vn(v, 1)} giây"
                than += f'<text x="{X0+w+14:.1f}" y="{y+28}" font-size="28" fill="{CHU}"><tspan font-weight="700">{nhan}</tspan><tspan fill="{PHU}" font-size="26">  {m.capitalize()}</tspan></text>'
            y += 46
        y += 52
    x = 64
    for m, w in (("muse", 330), ("qwen3.8", 0)):
        than += f'<rect x="{x}" y="{y-22}" width="24" height="24" rx="4" fill="{MAU[m]}"/>' + chu(x + 36, y, TEN[m], 26); x += w
    x, y = 64, y + 42
    for m, w in (("qwen4", 400), ("mistral", 0)):
        than += f'<rect x="{x}" y="{y-22}" width="24" height="24" rx="4" fill="{MAU[m]}"/>' + chu(x + 36, y, TEN[m], 26); x += w
    anh("3-doc-van-ban-dai", ["Đọc một văn bản dài", "mất bao lâu"], ["Thời gian hoàn tất một yêu cầu chỉ sinh 1 token. Một yêu cầu", "mỗi lúc, trung vị của 3 lần."], than,
        ["Đo 29/12/2026, RTX 5090 32 GB, Basalt 0.11.0. Mỗi model đếm token một cách khác nhau.", "Mistral dùng số buổi tối. Buổi sáng cùng ngày nó đọc chậm hơn tới 15 lần, chưa rõ", "nguyên nhân; cả hai lượt đều có trong bài đầy đủ."])


def hinh_cau_hinh():
    than, y = "", 262
    for nhom, ds in (("Phần cứng", [("GPU", "RTX 5090, 32 GB GDDR7, trần công suất đặt 575 W"), ("CPU, RAM", "Ryzen 9 9950X 16 nhân, 125 GiB"), ("Hệ điều hành", "Ubuntu 24.04, driver 620.70"), ("Máy đỡ", "Mac Mini M4 Pro, 48 GB")]),
                     ("Phần mềm và model", [("Engine", "Basalt 0.11.0, mã nguồn mở, giấy phép MIT"), ("Model", "Muse Glimmer 1.5 30B, NVFP4, tệp 18 GiB"), ("Loại", "dense, giấy phép Apache-2.0"), ("Máy đỡ", "oMLX 0.8.9, Gemma 4 26B-A4B 4 bit")]),
                     ("Tham số chạy hằng ngày", [("--kv", "int8 (bộ đệm ngữ cảnh nén còn khoảng một nửa)"), ("--max-context", "409600 (lượt đo 29/12: 131072)"), ("--max-running", "32 yêu cầu cùng lúc"), ("--fit-max-tokens", "tự thu độ dài trả lời"), ("--vision-cache-mib", "256, kèm /tmp 8 GB")])):
        than += chu(64, y, nhom, 32, 700) + ke(64, y + 18, 1016, y + 18, XANH, 3); y += 62
        for a, b in ds:
            than += chu(64, y, a, 27, mau=PHU) + chu(330, y, b, 27, 500); y += 49
        y += 38
    bn = {(r["model"], r["doan_truoc"], r["luc"]): int(r["vram_mib"]) / 1024 for r in so.doc("bo-nho")}
    than += chu(64, y, f"VRAM Muse trong lượt đo: {so_vn(bn['muse','1','ranh'],1)} GiB lúc rảnh, {so_vn(bn['muse','1','32 luong'],1)} GiB ở 32 yêu cầu", 27, 500)
    anh("4-cau-hinh", ["Phần cứng và cấu hình"], ["Tệp cấu hình đầy đủ nằm trong kho kèm bài."], than,
        ["Đây là cấu hình chúng tôi đang dùng, không phải cấu hình tối thiểu."])


if __name__ == "__main__":
    hinh_diem(); hinh_tai(); hinh_dai(); hinh_cau_hinh()
