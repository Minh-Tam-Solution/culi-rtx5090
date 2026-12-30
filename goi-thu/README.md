# Mười bài mẫu

Viết mới để công khai, không thuộc bộ 60 bài. Dễ hơn, dùng để kiểm thiết lập chạy đúng, không dùng để xếp hạng model.

| Tệp | Nội dung |
|---|---|
| `bai_mau.py` | đề, ca kiểm thử, lời giải mẫu |
| `chay.py` | gọi một máy chủ có API kiểu OpenAI, in JSONL |
| `cham.py` | chấm từng ca |
| `so-lieu/mau-*.jsonl`, `mau-*.cham.txt` | câu trả lời thô và kết quả chấm của mục 4.5 |
| `so-lieu/agent.csv` | một dòng là một việc sửa lỗi (mục 4.1); tên bài đã đổi thành mã |
| `so-lieu/tai-nhieu-luot.csv` | một dòng là một kịch bản nhiều lượt (mục 4.4) |

```bash
python3 cham.py --tu-kiem
BASE=http://127.0.0.1:8080/v1 MODEL=ten KEY=... EXTRA='{"reasoning_effort":"low"}' python3 chay.py > tra-loi.jsonl
docker run --rm --network none --read-only --tmpfs /tmp --cap-drop ALL --user 65534 \
  -v "$PWD:/g:ro" -w /g python:3.12-slim python -B cham.py tra-loi.jsonl
```

Chấm nghĩa là chạy mã do model viết: luôn dùng container không mạng như trên. Bộ chấm không chống được mã cố tình gian lận, vì đáp án nằm cùng thư mục; đừng dùng nó để xếp hạng. Chấm lại số của chúng tôi thì thay `tra-loi.jsonl` bằng `so-lieu/mau-muse-s1.jsonl`. Lệch một vài bài khi tự gọi model là bình thường, vì không đặt hạt giống.
