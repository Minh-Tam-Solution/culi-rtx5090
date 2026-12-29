"""Đo thông lượng, thời gian chờ chữ đầu và thời gian đọc đầu vào dài. Chỉ cần Python 3.9+.

  python3 do-luong.py ten-model tai 1 4 8 16 32 >> ../du-lieu/yeu-cau-cua-toi.csv
  python3 do-luong.py ten-model dai 4000 16000 64000 125000 >> ../du-lieu/yeu-cau-cua-toi.csv

Biến môi trường: BASE_URL (mặc định http://127.0.0.1:8080/v1), API_KEY, DOAN_TRUOC (1 hoặc 0, chỉ để ghi vào cột),
EXTRA (JSON gộp vào mọi yêu cầu, mặc định '{"reasoning_effort":"low"}').
Mỗi mức chạy 3 đợt, mỗi yêu cầu một dòng CSV, cột như du-lieu/yeu-cau-29-12.csv (đầu cột in ở lần chạy «tai»).
`ignore_eos` buộc trả lời đủ 512 token; máy chủ bỏ qua tham số này thì số token ra sẽ khác nhau, hãy xem cột token_ra.
"""
import csv, json, os, random, sys, threading, time, urllib.request

BASE = os.environ.get("BASE_URL", "http://127.0.0.1:8080/v1").rstrip("/")
HEADERS = {"Content-Type": "application/json", "Authorization": "Bearer " + os.environ.get("API_KEY", "none")}
EXTRA = json.loads(os.environ.get("EXTRA", '{"reasoning_effort":"low"}'))


def mot(cau_hoi, toi_da, kq):
    """Một yêu cầu dạng luồng. Lỗi là một kết quả đo, không ném ra ngoài."""
    body = {"model": MODEL, "messages": [{"role": "user", "content": cau_hoi}], "max_tokens": toi_da, "stream": True,
            "stream_options": {"include_usage": True}, "temperature": 0.7, "ignore_eos": True, **EXTRA}
    t0, dau, u, loi = time.time(), None, {}, ""
    try:
        with urllib.request.urlopen(urllib.request.Request(BASE + "/chat/completions", json.dumps(body).encode(), HEADERS), timeout=900) as r:
            for dong in r:
                if not dong.startswith(b"data: ") or dong.startswith(b"data: [DONE]"):
                    continue
                d = json.loads(dong[6:])
                loi = str(d["error"])[:200] if d.get("error") else loi
                u = d.get("usage") or u
                c = (d.get("choices") or [{}])[0].get("delta") or {}
                if dau is None and any(c.get(k) for k in ("content", "reasoning_content", "reasoning")):
                    dau = time.time() - t0
    except Exception as e:
        loi = repr(e)[:200]
    kq.update(dau=dau, tong=time.time() - t0, vao=u.get("prompt_tokens"), ra=u.get("completion_tokens"), loi=loi)


def van_ban(x):
    muoi = f"{random.getrandbits(32):08x}"   # chuỗi ngẫu nhiên để máy không dùng lại bộ đệm
    return "\n".join(f"Ghi chu {muoi}-{i:06d}: du lieu thu nghiem so {i * 7919 % 100003:05d} khong lien quan." for i in range(x // 27)) + "\nTom tat mot dong."


if __name__ == "__main__":
    if len(sys.argv) < 4 or sys.argv[2] not in ("tai", "dai"):
        sys.exit(__doc__)
    ten, phep, cac_muc = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]
    with urllib.request.urlopen(urllib.request.Request(BASE + "/models", headers=HEADERS), timeout=30) as r:
        MODEL = json.load(r)["data"][0]["id"]
    ghi = csv.writer(sys.stdout, lineterminator="\n")
    if phep == "tai":
        ghi.writerow("model,doan_truoc,phep,muc,lan,ca_dot_s,cho_chu_dau_s,tong_s,token_vao,token_ra,loi".split(","))
    for x in cac_muc:
        for lan in (1, 2, 3):
            kqs = [{} for _ in range(x if phep == "tai" else 1)]
            hoi = [(f"[{random.random()}] Viet mot bai van dai khoang 900 tu ve loi ich cua viec doc sach.", 512) if phep == "tai" else (van_ban(x), 1) for _ in kqs]
            t0 = time.time()
            ths = [threading.Thread(target=mot, args=(*h, k)) for h, k in zip(hoi, kqs)]
            [t.start() for t in ths]
            [t.join() for t in ths]
            dot = round(time.time() - t0, 3) if phep == "tai" else ""
            for k in kqs:
                ghi.writerow([ten, os.environ.get("DOAN_TRUOC", "1"), phep, x, lan, dot, k["dau"] and round(k["dau"], 4), round(k["tong"], 4), k["vao"], k["ra"], k["loi"]])
            sys.stdout.flush()
