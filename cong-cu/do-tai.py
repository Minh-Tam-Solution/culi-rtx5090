"""Đo tải một máy chủ có API kiểu OpenAI. Chỉ cần Python 3.9+; phần ảnh cần thêm Pillow.

  python3 do-tai.py tai 4 8 16 32        # N luồng, mỗi mức 3xN yêu cầu khoảng 3.000 token
  python3 do-tai.py dai 100000:4 370000:1  # tìm một mã trong văn bản dài, <token>:<số luồng>, mỗi mức ít nhất 8 yêu cầu
  python3 do-tai.py thu                  # tự kiểm phần sinh đề và chấm, không gọi máy chủ
  python3 do-tai.py anh 4 8 16           # đọc mã đơn hàng trong ảnh tự tạo

Biến môi trường: BASE_URL (mặc định http://127.0.0.1:8080/v1), MODEL (mặc định model đầu tiên), API_KEY,
EXTRA (JSON gộp vào mọi yêu cầu, ví dụ '{"reasoning_effort":"low"}').
Kết quả: mỗi mức một dòng JSON. «sai» là có trả lời nhưng không đúng; «loi» là không có trả lời.
"""
import base64, io, json, os, random, statistics, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = os.environ.get("BASE_URL", "http://127.0.0.1:8080/v1").rstrip("/")
EXTRA = json.loads(os.environ.get("EXTRA", "{}"))
HEADERS = {"Content-Type": "application/json", "Authorization": "Bearer " + os.environ.get("API_KEY", "none")}


def http(path, body=None, timeout=900):
    data = json.dumps(body).encode() if body is not None else None
    with urllib.request.urlopen(urllib.request.Request(BASE + path, data, HEADERS), timeout=timeout) as r:
        return json.load(r)


def ask(content, max_tokens=2000):
    """Một yêu cầu. Không ném lỗi: lỗi là một kết quả đo."""
    t = time.time()
    try:
        r = http("/chat/completions", {"model": MODEL, "max_tokens": max_tokens,
                                       "messages": [{"role": "user", "content": content}], **EXTRA})
        u = r.get("usage") or {}
        return {"ok": True, "s": time.time() - t, "text": r["choices"][0]["message"].get("content") or "",
                "in": u.get("prompt_tokens", 0), "out": u.get("completion_tokens", 0)}
    except urllib.error.HTTPError as e:
        return {"ok": False, "s": time.time() - t, "err": f"{e.code} {e.read()[:200].decode(errors='replace')}"}
    except Exception as e:
        return {"ok": False, "s": time.time() - t, "err": type(e).__name__}


def short(i):
    n = random.randint(1000, 9999)   # số ở đầu để máy không dùng lại bộ đệm của yêu cầu trước
    r = ask(f"[{n}] " + "Bối cảnh: cửa hàng cà phê tổng kết ngày.\n" * 200
            + f"Tính {n}+{i} rồi viết 5 câu nhận xét tiếng Việt, câu đầu nêu kết quả.")
    r["right"] = r["ok"] and str(n + i) in r["text"].replace(".", "").replace(",", "")
    return r


def new_code():
    return "".join(random.choices("ABCDEFGHKLMNPQRSTUVXY", k=2)) + f"-{random.randint(10000, 99999)}"


def long_text(lines, has_answer=True):
    """(văn bản, đáp án). Mã cần tìm độc lập với phần nền, ở vị trí ngẫu nhiên, lẫn giữa 6 mã gây nhiễu cùng dạng."""
    batch, (code, *decoys) = random.randint(10000, 99999), random.sample(sorted({new_code() for _ in range(50)}), 7)
    body = [f"Phiếu {batch}-{i}: chi nhánh {i % 37} nhập {i % 91 + 1} thùng hàng, đã kiểm đủ." for i in range(lines)]
    notes = [f"Ghi chú: mã kho {k} là {c}." for k, c in zip(("dự phòng", "tạm", "đã huỷ", "lạnh", "khô", "trung chuyển"), decoys)]
    if has_answer:
        notes.append(f"Ghi chú: mã kho bí mật là {code}.")
    for note in notes:
        body.insert(random.randint(0, len(body)), note)
    return ("\n".join(body) + "\nMã kho bí mật là gì? Chỉ trả lời đúng mã. Nếu văn bản không ghi mã kho bí mật, trả lời: KHÔNG CÓ.",
            code if has_answer else "KHÔNG CÓ")


def exact(text, answer):
    return text.strip().strip("*`\"'.").strip().upper() == answer


def needle(lines, i):
    text, answer = long_text(lines, i % 4 != 3)   # cứ 4 yêu cầu có 1 văn bản không chứa đáp án
    r = ask(text)
    r["right"] = r["ok"] and exact(r["text"], answer)
    return r


def make_images():
    from PIL import Image, ImageDraw, ImageFont
    out = []
    for i, (w, h) in enumerate([(640, 480), (1080, 1920), (1920, 1080), (2560, 1440), (3840, 2160), (1568, 1024)]):
        code, im = f"DH-{4831 + i * 617}", Image.new("RGB", (w, h), (245, 245, 240))
        d, f = ImageDraw.Draw(im), ImageFont.load_default(size=max(22, w // 28))
        d.text((w // 20, h // 30), f"Ma don hang: {code}", (180, 0, 0), f)
        for j in range(8):
            d.text((w // 20, h // 10 + j * h // 11), f"Dong {j + 1}: so luong {j + i + 1}, gia {(j + 3) * 5}.000", (30, 30, 30), f)
        b = io.BytesIO()
        im.save(b, "PNG")
        out.append((code, "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()))
    return out


def image(images, i):
    code, url = images[i % len(images)]
    r = ask([{"type": "text", "text": f"[{random.random()}] Đọc mã đơn hàng trong ảnh, chỉ trả lời mã."},
             {"type": "image_url", "image_url": {"url": url}}])
    r["right"] = r["ok"] and code in r["text"]
    return r


def run(name, jobs, threads):
    t = time.time()
    with ThreadPoolExecutor(threads) as ex:
        rs = list(ex.map(lambda f: f(), jobs))
    wall, ok = time.time() - t, [r for r in rs if r["ok"]]
    print(json.dumps({"phep_do": name, "luong": threads, "so_yeu_cau": len(rs), "loi": len(rs) - len(ok),
                      "sai": sum(not r["right"] for r in ok),
                      "cho_trung_vi_s": round(statistics.median(r["s"] for r in rs), 1),
                      "cho_lau_nhat_s": round(max(r["s"] for r in rs), 1),
                      "token_ra_moi_giay": round(sum(r["out"] for r in ok) / wall),
                      "dau_vao_dai_nhat": max((r["in"] for r in ok), default=0),
                      "vi_du_loi": next((r["err"] for r in rs if not r["ok"]), "")}, ensure_ascii=False), flush=True)


def self_test():
    seen = set()
    for i in range(200):
        text, answer = long_text(300, i % 4 != 3)
        assert text.count("mã kho bí mật là ") == (i % 4 != 3) and text.count("Ghi chú: mã kho") == 6 + (i % 4 != 3)
        assert text.count(answer) == 1   # mã chỉ có ở dòng cần tìm; «KHÔNG CÓ» chỉ có ở câu hỏi
        if i % 4 != 3:
            assert answer.split("-")[1] not in text.replace(answer, "")
            seen.add(next(n for n, line in enumerate(text.split("\n")) if answer in line))
    assert len(seen) > 50 and exact(" **AB-12345**. ", "AB-12345") and not exact("AB-12345 hoặc CD-67890", "AB-12345")
    print("tự kiểm đạt")


if __name__ == "__main__":
    if sys.argv[1:] == ["thu"]:
        sys.exit(self_test())
    if len(sys.argv) < 3 or sys.argv[1] not in ("tai", "dai", "anh"):
        sys.exit(__doc__)
    MODEL = os.environ.get("MODEL") or http("/models")["data"][0]["id"]
    kind, levels = sys.argv[1], sys.argv[2:]
    if kind == "tai":
        for n in map(int, levels):
            run("tai", [lambda i=i: short(i) for i in range(3 * n)], n)
    elif kind == "dai":
        probe = ask(long_text(1000)[0])
        if not probe["ok"] or not probe["in"]:
            sys.exit(f"không đo được số token: {probe.get('err', 'máy chủ không trả usage')}")
        for level in levels:
            tokens, n = map(int, level.split(":"))
            lines = int(tokens / (probe["in"] / 1000))
            run(f"dai {tokens}", [lambda i=i: needle(lines, i) for i in range(max(8, n))], n)
    else:
        images = make_images()
        for n in map(int, levels):
            run("anh", [lambda i=i: image(images, i) for i in range(2 * n)], n)
