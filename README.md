# Chạy model ngôn ngữ trên một card RTX 5090: số đo, cấu hình, công cụ

Kho này đi kèm bài viết [`bai-viet.md`](bai-viet.md). Nó chứa cấu hình chúng tôi dùng, số thô đã bỏ tên bài, và công cụ để bạn đo lại trên máy của mình. Đây là ghi chép của một máy, không phải bảng xếp hạng.

## Có gì ở đây

| Thư mục | Nội dung |
|---|---|
| `bai-viet.md` | bài đầy đủ |
| `cau-hinh/` | `compose.yml` và `basalt_config.json` cho engine Basalt 0.11.0 với Muse Glimmer 1.5 30B |
| `cong-cu/do-luong.py` | đo thông lượng, thời gian chờ chữ đầu, thời gian đọc đầu vào dài; in CSV |
| `cong-cu/do-tai.py` | đo tải với câu hỏi khoảng 3.000 token, tìm một mã trong văn bản dài (sửa ở bản 1.3, chưa chạy lại), đọc ảnh tự tạo |
| `cong-cu/tinh-so-lieu.py` | tính mọi con số của hai lượt 29/12/2026 từ dòng thô |
| `cong-cu/tinh-cap.py` | so các model theo cặp trên điểm ngày 20/12/2026 |
| `du-lieu/` | số thô, xem bảng dưới |
| `goi-thu/` | mười bài mẫu công khai, script gọi và chấm, câu trả lời thô, số của mục 4.1, 4.4 và 4.5 |
| `hinh/` | 4 ảnh và script vẽ |

| Tệp trong `du-lieu/` | Mỗi dòng là |
|---|---|
| `yeu-cau-29-12.csv` | một yêu cầu đo tốc độ, kể cả yêu cầu lỗi. `phep` là `tai` (thông lượng) hoặc `dai` (đọc đầu vào dài); `muc` là số luồng hoặc số token nhắm tới; `doan_truoc` = 0 là lượt tắt model phụ |
| `cong-suat-29-12.csv` | một giây của GPU: công suất, VRAM, độ bận. Cột `luong` gán theo giờ kết thúc từng mức |
| `bo-nho-29-12.csv` | VRAM cả card và RAM còn trống, lúc rảnh và sau mức 32 luồng |
| `diem-29-12.csv` | một bài: tỉ lệ lượt đạt đủ ở nhiệt độ 0,2; cột đuôi `_t0` là một lượt ở nhiệt độ 0 |
| `diem-tung-phan-29-12.csv` | một bài: tỉ lệ ca kiểm thử đạt ở nhiệt độ 0,2 |
| `thoi-gian-bai-29-12.csv` | thời gian một lượt làm bài; `bi_bo_qua` = 1 là không chạy vì hết giờ. `luot` 0 là nhiệt độ 0 |
| `luot-cham-29-12.csv` | tổng kết từng lượt chấm: số mẫu, lỗi, bị cắt, độ dài trả lời |
| `diem-60-bai.csv` | điểm ngày 20/12/2026 |

Các tệp đuôi `-29-12-toi` là lượt tối cùng ngày, cùng cột với lượt sáng: Qwen3.8 27B, và Mistral đo lại với trần RAM 92 GB (`mistral`) và 64 GB (`mistral-64g`, chỉ một mức). Cột `muse` trong `diem-29-12-toi.csv` là điểm buổi sáng, để so theo cặp. Lượt tối không ghi công suất và bộ nhớ.

Mã bài: `a` thuật toán, `b` phân tích cú pháp, `c` sửa lỗi, `d` nghiệp vụ. Cùng mã là cùng bài trong mọi tệp.

## Phần cứng đã đo

RTX 5090 32 GB (trần công suất đặt 575 W), Ryzen 9 9950X, 125 GiB RAM, Ubuntu 24.04, driver 620.70.

Lượt 29/12/2026 dùng Basalt 0.11.0 với `--kv int8 --max-context 131072 --max-running 32 --fit-max-tokens`. Model cũ chạy bằng Ollama 0.40.21, ngữ cảnh 16.384, 4 yêu cầu cùng lúc (Qwen4 trên Ollama: 1).

## Làm lại từng bước

1. Tính lại số của chúng tôi, không cần GPU, chỉ cần Python 3.9 trở lên:

   ```bash
   python3 cong-cu/tinh-so-lieu.py
   python3 cong-cu/tinh-so-lieu.py du-lieu -29-12-toi
   python3 cong-cu/tinh-cap.py
   ```

2. Dựng engine và tải model theo mục 2.2 của bài, kiểm `sha256`. Đặt `basalt_config.json` vào `data/`, model vào `models/`, khoá truy cập tự tạo vào `secrets/api_key`. Rồi `docker compose up -d` và đợi nhật ký báo đã nạp xong trọng số. Muốn giống lượt 29/12 thì đổi `--max-context` thành `131072` và bỏ các tham số đọc ảnh.

3. Đo máy của bạn. Công cụ chạy với mọi máy chủ có API kiểu OpenAI:

   ```bash
   export BASE_URL=http://127.0.0.1:8080/v1 API_KEY=...
   python3 cong-cu/do-luong.py ten-model tai 1 4 8 16 32 >  du-lieu/yeu-cau-cua-toi.csv
   python3 cong-cu/do-luong.py ten-model dai 4000 16000 64000 125000 >> du-lieu/yeu-cau-cua-toi.csv
   python3 cong-cu/tinh-so-lieu.py du-lieu -cua-toi
   ```

   Muốn đo lượt tắt model phụ, khởi động Basalt với `--spec 0`, đặt `DOAN_TRUOC=0` rồi ghi nối vào cùng tệp (bỏ dòng tiêu đề thừa).

4. Đo tải gần việc thật hơn: `python3 cong-cu/do-tai.py tai 4 8 16 32`.

5. Chất lượng: soạn 20–30 bài từ việc của bạn, chấm bằng máy, rồi so hai model theo cặp. Bộ 60 bài của chúng tôi chưa công khai, nên bước này bạn không lặp lại y nguyên được.

6. Vẽ lại ảnh: `python3 hinh/ve-hinh.py` (cần Chrome).

## Giới hạn

- Một máy, một ngày, 3 đợt mỗi mức. Không có lượt lặp lại Muse để kiểm độ trôi.
- 60 bài do chúng tôi soạn, chưa công khai, gần chạm trần với hai model đứng đầu.
- Hai model dense và hai model MoE. Chúng còn khác nhau ở attention, bản nén và model phụ, nên không tách được riêng ảnh hưởng của dense hay MoE.
- Mistral đọc đầu vào buổi sáng chậm hơn buổi tối tới 15 lần. Trần RAM 64 GB một mình không gây ra việc đó; thứ tự đo hai buổi cũng khác nhau, chưa thử tách. Bài dùng số buổi tối.
- Muốn nạp Qwen3.8 phải dựng engine có thêm họ `qwen35`. Qwen3.8 chỉ đo ở 1, 8 và 32 luồng.
- Qwen4 ở mức 125.000 token: 3/3 yêu cầu bị từ chối (HTTP 400). Các dòng này vẫn nằm trong dữ liệu.
- Model cũ chạy trên Ollama của tháng 12/2026, không dựng lại đúng máy của năm 2025.
- Qwen4 trên Ollama hết giờ: chỉ có đủ lượt nhiệt độ 0.
- Công suất chỉ tính GPU, mỗi mức 3 tới 70 mẫu.
- `compose.yml` là bản rút gọn của cấu hình đang chạy, chưa được dựng thử từ đầu.

## Giấy phép

- Mã và cấu hình (`cong-cu/`, `cau-hinh/`, `goi-thu/*.py`, `hinh/ve-hinh.py`): MIT, xem [`LICENSE`](LICENSE).
- Bài viết, số liệu và ảnh (`README.md`, `bai-viet.md`, `du-lieu/`, `goi-thu/README.md`, `goi-thu/so-lieu/`, `hinh/*.png`): © 2026 Minh Tam Solution, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.vi). Dùng lại được, kể cả thương mại, miễn là ghi nguồn và nêu chỗ đã sửa.
