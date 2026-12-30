# Một card 32 GB và một Mac Mini làm được gì? Ghi chép đo đạc, gồm cả chỗ hỏng

*Bản 1.3, 30/12/2026. Số đo từ 20 đến 30/12/2026.*

*Sửa ở bản 1.3, sau một lượt phản biện kỹ thuật từ bên ngoài: phép tìm chi tiết trong tài liệu dài (mục 4.3) có lỗi thiết kế, nên chúng tôi rút lại kết luận về khả năng tìm đúng; nói rõ lượt 64 yêu cầu đọc ảnh chỉ dùng 6 ảnh tự tạo (mục 5); ghi đúng tên đại lượng ở phép đọc văn bản dài (mục 6.2); đổi khoảng tin cậy của lượt 29/12 sang bootstrap theo bài. Không số đo nào đổi.*

*Thêm ở bản 1.2: thời gian sửa lỗi có công cụ (mục 4.1), phiên nhiều lượt (mục 4.4), mười bài mẫu công khai kèm câu trả lời thô (mục 4.5 và thư mục `goi-thu/`). Kết luận không đổi.*

*Sửa so với bản 1: kết quả bộ 8 bài sửa lỗi khó (mục 4.1) ghi thiếu mức suy luận; ngày đo của Flint 1.1 và của các mục 4.2, 4.3, 5; điều kiện sử dụng của model. Kết luận không đổi.*

## Tóm tắt

Chúng tôi chạy model ngôn ngữ trên hai máy của mình: một máy có RTX 5090 32 GB và một Mac Mini M4 Pro 48 GB. Bài này ghi lại cách đo, cấu hình đầy đủ, kết quả và những chỗ chưa giải quyết, để người khác có thể làm lại hoặc bác lại. Sáu điều chính:

1. Trên bộ 60 bài viết code của chúng tôi, Muse Glimmer 1.5 30B đạt 90,0 % ngày 20/12 và 91,7 % khi đo lại ngày 29/12. Model dùng trước đó (Qwen4 35B-A3B) đạt 78,3 % và 70,8 %. Cả hai lần, chênh theo cặp đều khó giải thích bằng may rủi. Mistral 5 Nano 95B và Muse thì cả hai lần đều **chưa** phân biệt được.
2. Ba model dùng hằng ngày năm 2025, chạy lại trên đúng 60 bài này, đạt 9,2 %, 9,2 % và 44,2 %.
3. Tốc độ không chia gọn theo dense hay MoE. Qwen4, loại MoE vừa card, nhanh nhất ở mọi mức tải đã đo: 2,3 lần Muse khi có một yêu cầu, 1,5 lần khi có 32. Mistral 95B, loại MoE phải để một phần ở RAM, nhanh hơn Muse khi có ít yêu cầu và khi đọc văn bản dài, nhưng thua xa khi có 32 yêu cầu. Mỗi loại chỉ có hai model, nên đây là so bốn model cụ thể, chưa phải kết luận về hai kiến trúc.
4. Cùng một model, cùng engine, cùng máy, hai lượt đo trong một ngày lệch nhau 15 lần ở phép đọc văn bản dài. Chúng tôi suýt kết luận sai vì lượt đầu. Mục 6.2 ghi lại cả hai.
5. Với câu hỏi khoảng 3.000 token, card này phục vụ 32 yêu cầu cùng lúc không lỗi trong bài thử, nhưng thời gian chờ trung vị tăng từ 6,3 giây (4 yêu cầu) lên 29,1 giây.
6. Đọc ảnh là chỗ yếu. 64 yêu cầu trên 6 ảnh tự tạo không ghi nhận lỗi gọi, vậy mà hôm sau, lúc bộ nhớ GPU gần đầy, nhật ký máy có 1.133 dòng báo thiếu bộ nhớ cho bộ đọc ảnh trong khoảng một giờ.

Bộ bài của chúng tôi nhỏ và gần chạm trần. Nó đủ để loại một model yếu hơn hẳn, chưa đủ để xếp hạng các model đứng đầu.

## 1. Câu hỏi

- Một card 32 GB phục vụ được bao nhiêu người cùng lúc, với thời gian chờ chấp nhận được?
- Trong các model vừa với máy này, model nào viết code tốt nhất trên bộ bài của chúng tôi?
- Model dense và model MoE khác nhau thế nào khi chạy tại chỗ, và khi nào nên chọn loại nào?
- So với một năm trước, cùng card này làm thêm được gì?
- Với kết quả đó, doanh nghiệp nhỏ và cá nhân dùng được vào việc gì?

## 2. Thiết lập

### 2.1. Phần cứng

| | Máy chính | Máy đỡ |
|---|---|---|
| Bộ xử lý | AMD Ryzen 9 9950X, 16 nhân | Apple M4 Pro, 12 nhân |
| GPU | RTX 5090, 32 GB GDDR7, bus 512 bit, trần công suất đặt 575 W | tích hợp |
| Bộ nhớ | 125 GiB RAM | 48 GB dùng chung |
| Hệ điều hành, driver | Ubuntu 24.04, driver 620.70 | macOS 26 |
| Engine | Basalt 0.11.0 (các phép đo ngày 20/12 dùng 0.10.0) | oMLX 0.8.9 |
| Model | Muse Glimmer 1.5 30B, NVFP4 | Gemma 4 26B-A4B, 4 bit |

Ứng dụng gọi một cổng duy nhất, API kiểu OpenAI. Máy chính lỗi thì cổng chuyển việc ngắn sang máy đỡ. Việc dài quá giới hạn của máy đỡ sẽ báo lỗi, không được đỡ.

### 2.2. Cấu hình model trên máy chính

Engine Basalt có mã nguồn mở (giấy phép MIT) tại `github.com/jesdga95/basalt`. Tải mã nguồn tag `v0.11.0` rồi dựng image trong thư mục đó:

```bash
docker build -t culi:0.11.0 --build-arg BASALT_MODELS="qwen4exp;museglimmer;mistral5" .
```

Bản chúng tôi chạy không sửa mã engine: so với tag `v0.11.0`, kho của chúng tôi chỉ thêm công thức dựng và script vận hành, và bỏ các tệp CI. Muốn chạy thêm Qwen3.8 27B thì phải thêm họ `qwen35` vào `BASALT_MODELS`; thiếu nó, container dừng ngay khi nạp. Công thức dựng khác bản gốc ở ba điểm: chỉ dựng các họ model cần dùng, ghim ảnh nền CUDA 13.4.3 theo mã băm, và biên dịch 8 luồng.

Model là Muse Glimmer 1.5 30B, giấy phép Apache-2.0; người dùng còn phải theo chính sách sử dụng của Meta, theo trang của gói model. Tải và kiểm tệp (19.307.681.408 byte):

```bash
hf download jesdga/Muse-Glimmer-1.5-Basalt \
  Muse-Glimmer-1.5-30B-NVFP4.basalt --local-dir models
sha256sum models/Muse-Glimmer-1.5-30B-NVFP4.basalt
# 81e22de281e86879333edc91f5a0b1c9e0bbd98c58f9a6da013921260cab385e
```

`data/basalt_config.json`:

```json
{
  "version": 2,
  "models": [{ "model": "/models/Muse-Glimmer-1.5-30B-NVFP4.basalt", "alias": "muse" }],
  "server": { "port": 8080 }
}
```

`compose.yml`:

```yaml
services:
  culi:
    image: culi:0.11.0
    entrypoint: ["basalt", "serve", "--config", "/data/basalt_config.json", "--host", "0.0.0.0"]
    command: ["--api-key-file", "/run/secrets/api_key",
              "--kv", "int8", "--max-context", "409600", "--fit-max-tokens",
              "--max-running", "32",
              "--vision", "dynamic", "--image-remote-only", "--vision-cache-mib", "256"]
    volumes:
      - ./data:/data
      - ./models:/models:ro
      - ./secrets/api_key:/run/secrets/api_key:ro
    ports: ["127.0.0.1:8080:8080"]     # chỉ mở cho chính máy này
    deploy:
      resources:
        reservations:
          devices: [{ driver: nvidia, count: 1, capabilities: [gpu] }]
    read_only: true
    tmpfs: ["/tmp:rw,size=8g"]
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    pids_limit: 4096
    mem_limit: 64g
    ulimits: { memlock: -1, nofile: 1048576 }
```

| Tham số | Lý do |
|---|---|
| `--kv int8` | Bộ nhớ đệm ngữ cảnh tốn 6,9 KiB mỗi token, so với 13 KiB ở `fp16` (theo tài liệu engine, phần các lớp nhìn toàn bộ ngữ cảnh) |
| `--max-context 409600` | Một yêu cầu dài tới khoảng 400 nghìn token |
| `--max-running 32` | Số yêu cầu sinh chữ cùng lúc |
| `--fit-max-tokens` | Tự thu độ dài trả lời cho vừa ngữ cảnh còn lại |
| `--vision-cache-mib 256`, `/tmp` 8 GB | Xem mục 5 |
| `--image-remote-only` | Chỉ nhận ảnh gửi kèm trong yêu cầu hoặc từ nguồn đã cho phép |

### 2.3. Cấu hình máy đỡ

```bash
omlx serve --headless --host 127.0.0.1 --port 8081 --model-dir ./models \
  --max-concurrent-requests 3 --memory-guard-gb 20 \
  --paged-ssd-cache-dir ./ssd --paged-ssd-cache-max-size 20GB --no-hf-cache
```

Model `gemma-4-26b-a4b-it-4bit`, tắt suy luận, ngữ cảnh 24.576 token, tự rời bộ nhớ sau 600 giây rảnh.

## 3. Cách đo

Vài từ dùng trong bài:

- **KTC 95 %**: khoảng tin cậy. Nếu làm lại phép đo nhiều lần theo cùng cách, khoảng 95 % số khoảng tính ra sẽ chứa giá trị thật. Khoảng càng rộng thì con số càng ít chắc.
- **p**: nếu hai model thật ra như nhau, khả năng thấy chênh lệch lớn cỡ này hoặc hơn chỉ do may rủi. p càng nhỏ thì càng khó giải thích bằng may rủi.
- **Luồng**: số yêu cầu gửi cùng một lúc.
- **Bộ đệm ngữ cảnh** (KV cache): phần bộ nhớ giữ lại những gì model đã đọc trong cuộc trò chuyện. Văn bản càng dài thì phần này càng lớn.
- **Model phụ**: model nhỏ đoán trước vài token, model chính kiểm lại một lần. Đoán đúng nhiều thì nhanh hơn.
- **NVFP4, int8, 4 bit**: cách nén số cho nhẹ bộ nhớ. Nén càng mạnh thì càng nhẹ, và có thể mất chút độ chính xác.

**Chất lượng.** 60 bài Python tự soạn, bốn nhóm bằng nhau: thuật toán, phân tích cú pháp, sửa lỗi, nghiệp vụ. Mỗi bài có bộ ca kiểm thử ẩn; mã của model chạy trong container không có mạng. Một lượt chỉ tính là đạt khi qua mọi ca. Dự kiến mỗi bài 2 lượt ở nhiệt độ 0,2 (riêng Qwen4 ngày 20/12 là 4 lượt) và 1 lượt ở nhiệt độ 0, trần trả lời 14.000 token. Bộ chấm cấm một số thư viện; lời giải dùng thư viện bị cấm tính là trượt.

**Thống kê.** So theo cặp, đơn vị là bài chứ không phải lượt. Khoảng tin cậy 95 % bằng bootstrap 10.000 lần trên bài; giá trị p bằng hoán vị dấu 20.000 lần. Chúng tôi không hiệu chỉnh cho việc so nhiều cặp, nên các p quanh 0,05 chỉ nên đọc là gợi ý. Với lượt 29/12, khoảng tin cậy 95 % của từng model cũng là bootstrap theo bài: rút lại cả bài, hai lượt của một bài luôn đi cùng nhau. (Bản 1.2 dùng khoảng Wilson, chỉ là xấp xỉ vì điểm mỗi bài có thể là 0, 0,5 hoặc 1.) Các khoảng này chỉ nói về bộ đề tự soạn của chúng tôi.

**Tải.** Mỗi mức gửi số yêu cầu bằng 3 lần số luồng. Mỗi yêu cầu khoảng 3.000 token, mở đầu bằng một số ngẫu nhiên để không dùng lại bộ đệm, và có một phép cộng để kiểm câu trả lời đúng hay sai.

**Thông lượng, lượt 29/12.** Mỗi mức gửi đúng bằng số luồng, chờ xong cả đợt rồi gửi đợt sau, 3 đợt. Câu hỏi ngắn (một câu yêu cầu viết bài văn), buộc trả lời đủ 512 token, nhiệt độ 0,7, suy luận thấp. Tổng token/giây là số token ra của cả đợt chia cho thời gian cả đợt, kể cả lúc chờ chữ đầu. Phép này khác phép «Tải» ở trên, nên số của hai bảng không so trực tiếp được.

**Đọc đầu vào dài, lượt 29/12.** Văn bản sinh tự động có chuỗi ngẫu nhiên, chỉ xin 1 token trả lời, 3 lần mỗi độ dài, mỗi lúc một yêu cầu.

**Tài liệu dài.** Giấu một mã trong văn bản sinh tự động rồi hỏi lại mã đó.

**Ảnh.** Ảnh PNG tự tạo, sáu cỡ từ 640×480 đến 3840×2160, hỏi mã đơn hàng in trong ảnh.

## 4. Kết quả

### 4.1. Chọn model

**Lượt ngày 20/12**

| Model | Loại | Engine | Mẫu có được (T = 0,2) | Đạt đủ (KTC 95 %) |
|---|---|---|---|---|
| Mistral 5 Nano 95B, suy luận thấp | MoE | 0.10.0 | 120/120 | 95,0 % (90,0–99,2) |
| Mistral 5 Nano 95B, suy luận thấp | MoE | 0.11.0 | 120/120 | 94,2 % (88,3–99,2) |
| Muse 30B, suy luận cao | dense | 0.10.0 | 120/120 | 93,3 % (86,7–98,3) |
| Muse 30B, suy luận thấp (đang dùng) | dense | 0.10.0 | 120/120 | 90,0 % (83,3–95,8) |
| Muse 30B, thấp, đệm `nvfp4` | dense | 0.10.0 | 120/120 | 85,0 % (76,7–92,5) |
| Flint 1.1 (đo 28/12) | chưa kiểm | bản thử | **92/120** | 80,8 % (71,7–90,0) |
| Qwen4 35B-A3B (model cũ), suy luận mặc định | MoE | 0.10.0 | 240/240 | 78,3 % (70,0–85,8) |
| Qwen3.8 27B, suy luận thấp | dense | 0.10.0 | **78/120** | 74,2 % (63,3–84,2) |

Hai model có số in đậm bị thiếu mẫu vì chúng tôi đặt hạn giờ quá ngắn. Những bài trả lời dài dễ bị rơi hơn, nên điểm của hai model đó có thể lệch.

So theo cặp với Muse suy luận thấp:

| So với Muse thấp | Chênh (điểm %) | KTC 95 % | p |
|---|---|---|---|
| Qwen4 (model cũ) | −11,7 | −20,4 đến −3,3 | 0,013 |
| Muse suy luận cao | +3,3 | −4,2 đến +10,8 | 0,52 |
| Muse, đệm `nvfp4` thay `int8` | −5,0 | −10,0 đến −0,8 | 0,07 |
| Mistral 5 Nano, 0.10.0 | +5,0 | −1,7 đến +11,7 | 0,25 |
| Flint 1.1 (thiếu mẫu) | −9,2 | −19,2 đến +0,8 | 0,11 |
| Qwen3.8 27B (thiếu mẫu) | −15,8 | −25,8 đến −5,8 | 0,004 |

Chúng tôi chọn Muse vì hai lý do. Nó hơn model cũ một khoảng khó giải thích bằng may rủi. Mistral có điểm cao hơn nhưng chênh chưa rõ, trong khi gói nặng 55 GiB so với 18 GiB và phải mượn thêm RAM máy chủ.

**Đo lại ngày 29/12**

Cùng 60 bài, cùng Basalt 0.11.0, cùng tham số, suy luận thấp cho cả bốn, 8 yêu cầu cùng lúc, đủ 120 mẫu ở nhiệt độ 0,2 và 60 mẫu ở nhiệt độ 0, không có cuộc gọi lỗi. Ba model đầu chấm buổi sáng, Qwen3.8 chấm buổi tối:

| Model | Nhiệt độ 0,2 (KTC 95 %) | Nhiệt độ 0 (KTC 95 %) | Ca kiểm thử đạt | Độ dài trả lời trung bình | Thời gian mỗi bài: trung vị, trung bình |
|---|---|---|---|---|---|
| Muse 30B | 91,7 % (85,8–96,7) | 90,0 % (81,7–96,7) | 92,8 % | 1.127 token | 6,4 s, 8,4 s |
| Mistral 5 Nano 95B | 92,5 % (86,7–97,5) | 96,7 % (91,7–100) | 95,2 % | 3.829 token | 45,8 s, 88,5 s |
| Qwen4 35B-A3B | 70,8 % (60,8–80,0) | 68,3 % (56,7–80,0) | 83,8 % | 3.112 token | 5,1 s, 11,0 s |
| Qwen3.8 27B | 80,0 % (70,8–88,3) | 76,7 % (65,0–86,7) | 90,4 % | 4.896 token | 26,7 s, 38,3 s |

Cùng số liệu đó, đếm theo bài ở nhiệt độ 0,2, mỗi bài hai lượt:

| Model | Đạt cả 2 lượt | Đạt 1 lượt | Trượt cả 2 | Tổng lượt đạt |
|---|---|---|---|---|
| Muse 30B | 52 | 6 | 2 | 110/120 |
| Mistral 5 Nano 95B | 53 | 5 | 2 | 111/120 |
| Qwen4 35B-A3B | 35 | 15 | 10 | 85/120 |
| Qwen3.8 27B | 44 | 8 | 8 | 96/120 |

Có 32 bài cả Muse lẫn Qwen4 đều đạt hai lượt. Muse đạt cả hai trong khi Qwen4 trượt cả hai ở 9 bài; chiều ngược lại có một bài (`b11`). Hai lượt chưa đủ để nói về độ ổn định lâu dài.

| So theo cặp, 29/12, nhiệt độ 0,2 | Chênh (điểm %) | KTC 95 % | p |
|---|---|---|---|
| Qwen4 so với Muse | −20,8 | −31,7 đến −10,0 | 0,0006 |
| Mistral so với Muse | +0,8 | −5,8 đến +6,7 | 1,00 |
| Mistral so với Qwen4 | +21,7 | +13,3 đến +30,0 | < 0,001 |
| Qwen3.8 so với Muse | −11,7 | −21,7 đến −1,7 | 0,03 |
| Qwen3.8 so với Qwen4 | +9,2 | +0,8 đến +18,3 | 0,06 |
| Qwen3.8 so với Mistral | −12,5 | −21,7 đến −3,3 | 0,02 |

Đọc bảng này thế nào:

- Muse hơn Qwen4 ở cả hai ngày. Độ lớn của khoảng cách thì chưa chắc: Qwen4 xuống từ 78,3 % còn 70,8 %, nhưng ngày 20/12 nó chạy với mức suy luận mặc định và trả lời dài hơn (4.721 token), ngày 29/12 chạy mức thấp. Hai lượt còn khác phiên bản engine, nên chúng tôi không quy phần giảm cho nguyên nhân nào.
- Mistral và Muse không phân biệt được. Ở nhiệt độ 0, Mistral cao hơn 6,7 điểm, nhưng p = 0,12. Mức 95,0 % của Mistral ngày 20/12 không nên đọc là «tốt hơn Muse».
- Qwen3.8 thấp hơn Muse 11,7 điểm (p = 0,03, chưa hiệu chỉnh cho nhiều phép so). Phần hụt nằm nhiều nhất ở nhóm phân tích cú pháp: 53,3 % so với 86,7 %. Nó thường chỉ trượt một hai ca, nên tính theo ca kiểm thử thì gần bằng Muse (90,4 % so với 92,8 %). Hai trong 180 câu trả lời bị cắt vì chạm trần 14.000 token.
- Thời gian mỗi bài của Mistral trong bảng này là của buổi sáng, lúc nó chạy chậm hơn hẳn buổi tối (mục 6.2). Chúng tôi không chấm lại buổi tối.
- Có một bài mà cả bốn model trượt ở mọi lượt vì dùng thư viện lịch bị cấm. Đó là luật của bộ chấm, không hẳn là model không giải được.

**Sửa lỗi thật, có công cụ.** 11 lỗi rút từ lịch sử một kho mã, mỗi lỗi 3 lượt, tối đa 30 bước: Muse và Mistral cùng đạt 33/33. Bộ 8 bài khó hơn, cũng 3 lượt mỗi bài: ở mức suy luận cao, cả hai cùng 22/24; ở mức thấp, Muse 23/24 và Mistral 24/24. Mọi lượt hỏng đều rơi vào cùng một bài. Bộ này không phân biệt được hai model, cũng không cho thấy suy luận nhiều hơn thì tốt hơn.

Chỗ khác nhau là thời gian. Bảng dưới tính tổng thời gian model trả lời trong một việc, 2 việc cùng lúc, suy luận thấp, đo ngày 29/12 (`goi-thu/so-lieu/agent.csv`):

| Bộ | Model | Đạt | Trung bình, trung vị | Token sinh trung bình |
|---|---|---|---|---|
| 11 lỗi × 3 lượt | Muse | 33/33 | 23,8 s, 19,8 s | 7.275 |
| 11 lỗi × 3 lượt | Mistral | 33/33 | 56,8 s, 48,3 s | 11.285 |
| 8 bài khó × 3 lượt | Muse | 23/24 | 32,1 s, 17,4 s | 9.791 |
| 8 bài khó × 3 lượt | Mistral | 24/24 | 87,9 s, 39,3 s | 21.432 |

Trong lượt đo này, tính trung bình Mistral lâu hơn Muse 2,4 và 2,7 lần. Tốc độ của Mistral dao động lớn giữa các lượt (mục 6.2), nên đừng coi đây là tỉ lệ cố định.

### 4.2. Nhiều yêu cầu cùng lúc

Đo ngày 26/12.

| Luồng | Số yêu cầu | Tổng token/giây | Chờ trung vị | Chờ lâu nhất | Lỗi / trả lời sai |
|---|---|---|---|---|---|
| 4 | 12 | 586 | 6,3 s | 8,7 s | 0 / 0 |
| 8 | 24 | 752 | 10,3 s | 16,7 s | 0 / 0 |
| 16 | 48 | 924 | 17,1 s | 24,5 s | 0 / 0 |
| 32 | 96 | 1.071 | 29,1 s | 42,2 s | 0 / 0 |

Tăng 8 lần số luồng chỉ tăng 1,8 lần sản lượng, còn thời gian chờ tăng 4,6 lần. Con số nên dùng khi tính số người là thời gian chờ, không phải tổng token/giây.

Mục 6.2 có một con số cao hơn (1.895 token/giây ở 32 luồng). Phép đo đó dùng câu hỏi rất ngắn, buộc trả lời đủ 512 token, ngữ cảnh tối đa 131.072 và máy không có người dùng khác. Bảng trên gần với việc thật hơn.

### 4.3. Tài liệu dài

Đo ngày 26/12.

| Độ dài | Yêu cầu cùng lúc | Thời gian chờ trung vị | Yêu cầu hoàn tất |
|---|---|---|---|
| ~107 nghìn token | 4 | 42,9 s | 4/4 |
| ~194 nghìn token | 2 | 68,9 s | 2/2 |
| ~399 nghìn token | 1 | 118,6 s | 1/1 |

Bảng này chỉ cho biết máy xử lý được đầu vào khoảng 399 nghìn token, ở một lượt. Nó **không** cho biết model có tìm đúng chi tiết trong tài liệu dài hay không.

Bản 1.2 ghi cột cuối là «tìm đúng». Chúng tôi rút lại cách ghi đó vì phép thử có lỗi: phần số của mã cần tìm lặp lại ở mọi dòng của văn bản, và dòng chứa mã luôn nằm ở một phần ba tài liệu. Model có thể trả lời đúng mà không cần tìm. `do-tai.py` trong kho này đã sửa: mã độc lập với phần nền, vị trí ngẫu nhiên, có 6 mã gây nhiễu, một phần tư số văn bản không chứa đáp án, và phải khớp toàn bộ. Chúng tôi **chưa chạy lại** bằng bản mới.

### 4.4. Phiên nhiều lượt

Đo ngày 29/12. Mỗi phiên có một lượt đầu kèm mã nguồn dài, rồi 5 lượt hỏi tiếp dùng lại phần đã đọc. Mỗi lượt hỏi tiếp cài một chi tiết phải trả lời đúng. Số trong bảng là trung vị, giây.

| Kịch bản (số token lượt đầu) | Muse: lượt đầu, lượt sau | Mistral: lượt đầu, lượt sau |
|---|---|---|
| 1 phiên, ~10 nghìn | 1,52 · 0,36 | 1,72 · 0,44 |
| 1 phiên, ~55 nghìn | 7,41 · 0,89 | 4,22 · 0,57 |
| 1 phiên, ~140 nghìn | 24,50 · 0,88 | 9,18 · 0,64 |
| 4 phiên, ~10 nghìn | 5,67 · 1,48 | 4,85 · 1,26 |
| 4 phiên trộn độ dài | 15,01 · 1,25 | 12,80 · 1,21 |

Mỗi model trả đúng 54/55 lượt, không yêu cầu nào lỗi. Điều đáng nhớ: chỉ lượt đầu chậm. Khi engine còn giữ phần đã đọc, câu hỏi tiếp theo trên tài liệu 140 nghìn token vẫn xong dưới một giây với một phiên. Chúng tôi chưa đo nhiều phiên dài hơn mức bộ nhớ giữ được.

### 4.5. Mười bài mẫu bạn có thể chạy lại

Bộ 60 bài còn kín, nên chúng tôi viết mười bài mới để công khai. Chúng dễ hơn, dùng để kiểm máy của bạn chạy đúng, không dùng để xếp hạng model. Đo sáng 30/12, trần 14.000 token, 2 yêu cầu cùng lúc:

| Model | Nhiệt độ 0,2 | Nhiệt độ 0 | Chạm trần 14.000 token | Thời gian mỗi câu, trung vị |
|---|---|---|---|---|
| Muse 30B, máy chính, suy luận thấp | 19/20 | 10/10 | 0/30 | 1,3 s |
| Gemma 4 26B, Mac Mini, tắt suy luận | 13/20 | 8/10 | 7/30 | 18,3 s |

Bảy câu chạm trần của Gemma 4 trên Mac Mini cho thấy máy đỡ cần trần trả lời thấp hơn và có người xem lại. Câu trả lời thô nằm trong `goi-thu/so-lieu/`, nên bạn chấm lại được mà không cần GPU.

## 5. Chỗ hỏng: đọc ảnh

Đo ngày 26 và 27/12.

| Cấu hình | 4 luồng | 8 luồng | 16 luồng | 32 luồng |
|---|---|---|---|---|
| Ban đầu | lỗi 2/8 | lỗi 4/16 | lỗi 20/32 | không chạy |
| Thêm `--vision-cache-mib 256` | 0/8 | 0/16 | lỗi 16/32 | không chạy |
| Thêm `/tmp` 8 GB (trước là 1 GB) | 0/8 | 0/16 | 0/32 | 0/64 |

Bảng đếm **lỗi gọi**, tức là yêu cầu không có câu trả lời. Các yêu cầu xoay vòng trên 6 ảnh tự tạo, nên 0/64 nghĩa là 64 lượt trên 6 ảnh, không phải 64 ảnh khác nhau. Chúng tôi chưa tìm lại được số lượt đọc sai nội dung của đợt đó, nên bảng không nói gì về độ chính xác.

Nếu dừng ở bảng này thì kết luận sẽ là «đã sửa xong». Hôm sau, từ khoảng 12:22 đến 13:22, bộ nhớ GPU lên trên 31,6 GB và máy ghi 1.133 dòng «không còn bộ nhớ cho bộ đọc ảnh». Đây là số dòng nhật ký, không phải số yêu cầu: một yêu cầu có thể ghi nhiều dòng hoặc được gửi lại, nên chưa tính được tỉ lệ lỗi.

Theo dõi mỗi 30 phút cho thấy bộ nhớ không chỉ tăng một chiều. Lúc 13:22 nó đã giảm từ 31,8 xuống 21,6 GB mà container không khởi động lại. Điều này khớp với tài liệu của engine: vùng đệm phình và co theo các cuộc hội thoại đang giữ. Cách giải thích hợp lý nhất của chúng tôi là khi nhiều hội thoại dài chiếm gần hết card, bộ đọc ảnh không còn chỗ. Chúng tôi **chưa chứng minh** được điều đó. Bước kế tiếp là giữ sẵn 4 GB bằng `--vram-reserve-mib 4096` rồi đo lại.

Lưu ý khi đọc bảng: lượt «ban đầu» chạy sau nhiều bài thử nặng hơn, lúc card đã đầy 31 GB, nên ba dòng không hoàn toàn cùng điều kiện.

## 6. Dense và MoE

### 6.1. Khác nhau ở đâu

Model **dense** dùng toàn bộ trọng số cho mỗi token. Model **MoE** (mixture of experts) có một bộ định tuyến chọn vài «chuyên gia» trong số nhiều chuyên gia cho mỗi token, nên dung lượng tăng mà lượng tính toán tăng ít hơn nhiều [1, 2]. Ví dụ Mixtral 8x7B có 47 tỉ tham số nhưng mỗi token chỉ dùng 13 tỉ [3]; DeepSeek-V3 có 671 tỉ, dùng 37 tỉ [4].

Khi chạy tại chỗ, tốc độ sinh chữ thường bị chặn bởi việc đọc trọng số từ bộ nhớ. RTX 5090 đọc khoảng 1.792 GB/giây. Muse có 14,6 GiB trọng số trên card, nên nếu mỗi token phải đọc hết một lần thì trần lý thuyết là khoảng 114 token/giây. Chúng tôi đo được 179–185 với một luồng. Vượt được trần này là nhờ model phụ đoán trước nhiều token rồi model chính kiểm một lần: khi tắt model phụ, tốc độ còn 102 token/giây, nằm dưới trần. MoE thoát trần theo cách khác: mỗi token chỉ đọc một phần trọng số.

| | Dense | MoE |
|---|---|---|
| Đọc trọng số mỗi token | toàn bộ | một phần nhỏ |
| Chỗ chứa cần có | đúng cỡ model | phải chứa mọi chuyên gia, dù mỗi lúc chỉ dùng vài cái |
| Model lớn hơn card | thường chậm hẳn | chạy được, vì có thể để bớt chuyên gia ở RAM; đổi lại tốc độ phụ thuộc RAM và đường nối |
| Tăng số luồng | có lợi rõ, vì nhiều luồng dùng chung một lần đọc trọng số | có thể lợi ít hơn, vì mỗi luồng gọi chuyên gia khác nhau |
| Đọc đầu vào dài | mỗi token vẫn qua toàn bộ trọng số | ít tính toán hơn nếu vừa card; nếu để ở RAM, có thể phải đưa gần như mọi chuyên gia qua card |
| Dự đoán tốc độ, bộ nhớ | dễ | khó hơn, tuỳ nội dung và chỗ đặt chuyên gia |

Các ô trên là lập luận từ kiến trúc và tài liệu. Mục sau là số đo.

### 6.2. Số đo

Hai model dense (Muse 30B, Qwen3.8 27B) và hai model MoE (Qwen4 35B-A3B nằm gọn trong card, Mistral 95B để một phần chuyên gia ở RAM). Bốn model còn khác nhau ở cách tính attention, bản nén và model phụ, nên đọc các bảng dưới như so bốn model cụ thể.

Điều kiện: ngày 29/12/2026, cùng card, Basalt 0.11.0, `--kv int8 --max-context 131072 --max-running 32 --fit-max-tokens`, engine phục vụ hằng ngày đã tắt. Cấu hình phục vụ hằng ngày dùng ngữ cảnh 409.600 và có đọc ảnh, nên số có thể khác. Muse và Qwen4 đo buổi sáng. Qwen3.8 đo buổi tối, vì bản dựng buổi sáng thiếu họ model này. Mistral đo cả hai buổi; các bảng dùng số buổi tối, lý do ở phần «Mistral, hai lượt».

**Thông lượng.** Trung vị của 3 đợt, trong ngoặc là đợt thấp nhất và cao nhất. Không có yêu cầu nào lỗi.

| Yêu cầu cùng lúc | Muse 30B, dense | Qwen3.8 27B, dense | Qwen4 35B-A3B, MoE vừa card | Mistral 95B-A7B, MoE một phần ở RAM |
|---|---|---|---|---|
| 1 | 179 (173–198) tok/s | 171 (164–190) | 412 (342–447) | 291 (229–304) |
| 4 | 484 (477–489) | chưa đo | 1.013 (1.006–1.079) | 580 (532–636) |
| 8 | 698 (697–710) | 594 (590–663) | 1.472 (1.465–1.497) | 773 (741–817) |
| 16 | 1.208 (1.192–1.260) | chưa đo | 2.222 (2.202–2.273) | 917 (917–932) |
| 32 | 1.895 (1.890–1.897) | 1.186 (1.141–1.188) | 2.831 (2.801–2.855) | 1.093 (1.089–1.120) |
| Tăng từ 8 lên 32 | 2,7 lần | 2,0 lần | 1,9 lần | 1,4 lần |

![Tổng token/giây theo số yêu cầu cùng lúc](hinh/2-thong-luong.png)

**Từng người dùng thấy gì.** Tốc độ chữ chảy ra ở mỗi yêu cầu, và thời gian chờ chữ đầu (trung vị / p95). Ở mức 1 luồng chỉ có 3 mẫu, nên p95 chính là lần chậm nhất.

| Yêu cầu cùng lúc | Muse | Qwen3.8 | Qwen4 | Mistral |
|---|---|---|---|---|
| 1 | 182 tok/s, chờ 0,05 / 0,10 s | 175 tok/s, chờ 0,07 / 0,18 s | 429 tok/s, chờ 0,05 / 0,05 s | 305 tok/s, chờ 0,08 / 0,17 s |
| 4 | 127 tok/s, chờ 0,15 / 0,15 s | chưa đo | 282 tok/s, chờ 0,11 / 0,14 s | 156 tok/s, chờ 0,21 / 0,28 s |
| 8 | 94 tok/s, chờ 0,26 / 0,26 s | 95 tok/s, chờ 1,29 / 1,36 s | 204 tok/s, chờ 0,17 / 0,17 s | 104 tok/s, chờ 0,32 / 0,34 s |
| 16 | 82 tok/s, chờ 0,47 / 0,48 s | chưa đo | 151 tok/s, chờ 0,18 / 0,22 s | 63 tok/s, chờ 0,63 / 0,68 s |
| 32 | 66 tok/s, chờ 0,87 / 0,89 s | 43 tok/s, chờ 2,03 / 2,51 s | 98 tok/s, chờ 0,31 / 0,32 s | 38 tok/s, chờ 1,39 / 1,40 s |

**Đọc đầu vào dài.** Cùng kiểu văn bản, nhưng mỗi model tách từ khác nhau: hai model Qwen đếm ra nhiều token hơn Muse khoảng 1,4 lần. Người dùng quan tâm số giây cho cùng một văn bản, nên cột chính là giây; trong ngoặc là số token model đó đếm được. Số giây là thời gian hoàn tất một yêu cầu chỉ sinh 1 token, không phải mốc token đầu tiên: máy chủ không báo mốc đó cho Mistral, nên chúng tôi dùng cùng một đại lượng cho cả bốn model.

| Cỡ văn bản (số lần thử: 3) | Muse | Qwen3.8 | Qwen4 | Mistral |
|---|---|---|---|---|
| ~4 nghìn | 0,28 s (4.005) | 0,36 s (5.521) | 0,16 s (5.503) | 0,73 s (4.016) |
| ~16 nghìn | 1,2 s (16.141) | 1,5 s (21.357) | 0,55 s (21.339) | 0,94 s (15.412) |
| ~64 nghìn | 6,5 s (64.147) | 9,3 s (90.105) | 2,5 s (87.717) | 4,3 s (66.380) |
| ~125 nghìn | 16,1 s (120.511) | chưa đo | **lỗi 3/3**, HTTP 400 | 7,2 s (120.374) |

![Thời gian đọc văn bản dài](hinh/3-doc-van-ban-dai.png)

Ba lần lỗi của Qwen4 bị máy chủ từ chối trong vài phần nghìn giây. Theo tỉ lệ token ở các mức dưới, văn bản đó dài khoảng 165 nghìn token với Qwen4, vượt trần 131.072 chúng tôi đặt. Đây là giới hạn cấu hình, không phải model hỏng. Hai model dense đọc chậm dần khi văn bản dài ra (Muse từ 14.350 xuống 7.476 token/giây). Hai model MoE thì giữ được tốc độ: Qwen4 khoảng 36–38 nghìn token/giây tới mức 88 nghìn token, Mistral khoảng 16 nghìn từ mức 16 tới 125 nghìn token.

**Mistral, hai lượt.** Đây là chỗ chúng tôi suýt viết sai. Buổi sáng, Mistral mất 14,2 giây để đọc văn bản ~16 nghìn token; buổi tối mất 0,94 giây, nhanh hơn 15 lần.

| Mistral 95B | Sáng 29/12 | Tối 29/12 |
|---|---|---|
| Trần RAM của container | 64 GB | 92 GB |
| Chuyên gia giữ ở RAM, theo nhật ký engine | 29,7 GB | 49,6 GB |
| Thứ tự đo | thông lượng trước, đọc dài sau | đọc dài trước, thông lượng sau |
| 1 và 32 luồng | 187 và 695 tok/s | 291 và 1.093 tok/s |
| Đọc ~16 nghìn token | 14,2 s | 0,94 s |
| Đọc ~125 nghìn token | 97,8 s | 7,2 s |

Nghi phạm đầu tiên là trần RAM, nên tối đó chúng tôi khởi động lại với đúng trần 64 GB rồi đo mức ~16 nghìn token. Kết quả vẫn là 0,94 giây. Vậy trần RAM một mình không gây ra lượt chậm. Lượt kiểm này đo ngay sau khi khởi động, còn buổi sáng phép đọc dài chạy sau phép thông lượng, nên có thể thứ tự đo, hoặc trạng thái bộ nhớ đệm lúc đó, mới là nguyên nhân. Chúng tôi **chưa tách được**. Chúng tôi dùng số buổi tối vì nó khớp với lượt 20/12 và với số tác giả engine công bố (14.565 token/giây ở 16 nghìn token), nhưng người chạy thật có thể gặp cả hai trạng thái.

**Bộ nhớ và điện.** Chỉ có số của lượt buổi sáng, nên cột Mistral là lúc nó chạy chậm; khi nhanh lên, điện mỗi token có thể thấp hơn. Qwen3.8 chưa đo phần này. VRAM là số cả card. RAM còn trống là của cả máy 125 GiB. Công suất chỉ tính GPU, lấy mẫu mỗi giây trong những giây GPU bận từ 90 % trở lên.

| | Muse | Qwen4 | Mistral |
|---|---|---|---|
| VRAM sau khi nạp | 18,6 GiB | 22,1 GiB | 26,5 GiB |
| VRAM sau mức 32 luồng | 21,4 GiB | 24,9 GiB | 31,0 GiB |
| RAM còn trống | 100 GiB | 80 GiB | 73 GiB |
| Công suất GPU ở 1 luồng | 508 W | 335 W (3 mẫu) | 312 W |
| Công suất GPU ở 32 luồng | 527 W | 558 W | 301 W |
| Điện GPU mỗi token, 1 luồng | 2,8 J | 0,9 J | 1,7 J |
| Điện GPU mỗi token, 32 luồng | 0,28 J | 0,20 J | 0,43 J |

Mỗi ô công suất chỉ có từ 3 tới 70 mẫu, và chưa tính CPU, RAM, nguồn. Mistral dùng cả RAM máy chủ, nên phần chưa tính của nó có thể lớn hơn. Một điều đáng nhớ hơn cả kiến trúc: gom 32 yêu cầu chạy cùng lúc giảm điện mỗi token của Muse khoảng 10 lần.

**Bật và tắt model phụ (đoán trước token).** Mistral và Qwen3.8 chưa đo phần này.

| Yêu cầu cùng lúc | Muse: bật / tắt | Qwen4: bật / tắt |
|---|---|---|
| 1 | 179 / 102 tok/s (1,8 lần) | 412 / 315 tok/s (1,3 lần) |
| 8 | 698 / 726 tok/s (không lợi) | 1.472 / 927 tok/s (1,6 lần) |
| 32 | 1.895 / 1.898 tok/s (như nhau) | 2.831 / 1.386 tok/s (2,0 lần) |

Với Muse, model phụ chỉ có ích khi ít người dùng. Tài liệu engine giải thích được: từ 16 luồng trở lên, engine tự ngừng đoán trước cho Muse. Với Qwen4, đừng đọc con số 2,0 lần là công của việc đoán trước: khi tắt, thời gian chờ chữ đầu nhảy lên 6 giây ở 32 luồng (lúc bật là 0,3 giây), còn tốc độ chữ chảy ra của từng yêu cầu chỉ kém khoảng 8 %. Chúng tôi chưa biết vì sao chờ lâu như vậy.

**Đối chiếu với dự đoán ghi trước khi đo**

| Dự đoán | Kết quả |
|---|---|
| (a) Một luồng, MoE vừa card nhanh hơn dense ít nhất 2 lần | Đúng với cặp này: 2,3 lần |
| (b) Từ 8 lên 32 luồng, dense tăng sản lượng nhiều hơn MoE | Chưa rõ. Muse tăng 2,7 lần, nhưng Qwen3.8, cũng là dense, chỉ 2,0 lần, gần bằng Qwen4 (1,9 lần). Buổi sáng, khi mới có một model dense, chúng tôi đã tưởng dự đoán này đúng |
| (c) MoE để bớt ở RAM chậm đi rõ nhất khi nhiều luồng | Đúng về hướng: Mistral chỉ tăng 1,4 lần từ 8 lên 32 luồng, thấp nhất trong bốn model |
| (d) MoE vừa card tốn ít điện nhất cho mỗi token | Đúng so với Muse và Mistral ở mọi mức đã đo buổi sáng, chỉ tính GPU |

**So với lượt ngày 20/12** (Basalt 0.10.0, cũng trả lời 512 token):

| Model | 1 luồng: 20/12, 29/12 | 8 luồng: 20/12, 29/12 | Đọc ~16 nghìn token: 20/12, 29/12 |
|---|---|---|---|
| Muse | 185, 179 tok/s | 615, 698 tok/s | 13.041, 13.391 tok/s |
| Qwen4 | 437, 412 tok/s | 1.731, 1.472 tok/s | 40.379, 38.469 tok/s |
| Mistral, sáng 29/12 | 231, 187 tok/s | 733, 453 tok/s | 16.271, **1.130** tok/s |
| Mistral, tối 29/12 | 231, 291 tok/s | 733, 773 tok/s | 16.271, 16.389 tok/s |

Muse và Qwen4 lặp lại được trong khoảng 15 %. Mistral lượt tối cũng gần lượt 20/12, trừ mức một luồng nhanh hơn 26 %. Lượt sáng thì lệch hẳn. Bài học cho người đo: một lượt trông hợp lý vẫn có thể sai, nên đối chiếu với một lượt khác ngày trước khi kết luận.

**Tốc độ chưa phải thời gian xong việc.** Trên bộ 60 bài, cùng 8 yêu cầu một lúc, Qwen4 sinh chữ nhanh gấp 2,2 lần Muse (304 so với 137 token/giây) nhưng trả lời dài gấp 2,8 lần. Kết quả là bài điển hình Qwen4 xong sớm hơn (trung vị 5,1 so với 6,4 giây), còn tính trung bình thì lâu hơn (11,0 so với 8,4 giây), vì có những bài nó trả lời rất dài: 5 % lượt chậm nhất của Qwen4 mất từ 47 giây, của Muse từ 21 giây. Thời gian này tính cả lượt trượt. Và nó đạt ít bài hơn.

### 6.3. Khi nào dùng loại nào

| Tình huống | Nghiêng về | Lý do |
|---|---|---|
| Một người, cần phản hồi nhanh | MoE vừa card | đo được 412 so với 179 token/giây |
| Đọc nhiều tài liệu dài | MoE | Qwen4 đọc nhanh hơn Muse 1,8–2,6 lần (4 tới 64 nghìn token); Mistral nhanh hơn Muse 2,2 lần ở mức 125 nghìn token. Nhớ kiểm trần ngữ cảnh theo cách đếm token của chính model đó |
| Nhiều người cùng lúc | model nằm gọn trong card, rồi đo | ở 32 yêu cầu, Qwen4 nhanh nhất, Muse thứ hai; Mistral để một phần ở RAM tụt xuống gần bằng Qwen3.8, hai model chậm nhất |
| Card vừa khít một model, không có RAM dư | dense | trong lượt đo, model dense 30 tỉ chiếm ít VRAM và RAM nhất |
| Card nhỏ, RAM nhiều, muốn model lớn hơn card | MoE để bớt ở RAM | chạy được model 95 tỉ trên card 32 GB, và với ít yêu cầu thì không chậm hơn model 30 tỉ; phải tự đo vài lượt vì tốc độ của chúng tôi dao động lớn |
| Sai thì tốn công sửa | model đạt điểm cao nhất trên việc của bạn, loại nào cũng được | ở đây Muse (dense) hơn Qwen4 (MoE) và Qwen3.8 (dense), còn Mistral (MoE) và Muse chưa phân biệt được trên bộ này |
| Máy còn phải đọc ảnh hoặc chạy dịch vụ khác | loại nào chừa được nhiều VRAM hơn | bài học ở mục 5 |

Nói gọn lại lợi và hại, trong phạm vi những gì chúng tôi đo. **Dense**: lợi ở chỗ gọn bộ nhớ, tốc độ dễ đoán; hại ở chỗ chậm và tốn điện khi chỉ có một người, và đọc văn bản dài chậm dần. **MoE vừa card**: lợi ở tốc độ và điện mỗi token; hại ở chỗ tốn thêm chỗ chứa. **MoE lớn hơn card**: lợi ở chỗ mở được model lớn mà vẫn nhanh khi ít người; hại ở chỗ tụt khi nhiều người và khó đoán.

Loại kiến trúc không quyết định chất lượng. Trong bảng của chúng tôi, model cao nhất và model thấp nhất đều là MoE. Hãy đo trên việc của mình trước, rồi mới nhìn tới kiến trúc.

## 7. Một năm trước, cùng card này

Trong một năm có hai thứ cùng thay đổi: **model** và **engine chạy model**. Trộn chúng lại thì dễ khen nhầm chỗ, nên chúng tôi tách làm hai mục.

### 7.1. Model thay đổi

Chúng tôi còn giữ nhật ký tháng 10/2025, trên cùng loại card RTX 5090 32 GB. Khi đó engine là Ollama, ba model dùng hằng ngày là Qwen2.5 14B, Qwen2.5-Coder 14B và gpt-oss 20B. Phép thử là dịch một tài liệu khoảng 2.200 token từ tiếng Anh sang tiếng Việt, chạy ba đợt trong hai ngày 26 và 27/10/2025.

| Model (10/2025) | Token/giây ở từng đợt | Ghi nhận về đầu ra |
|---|---|---|
| Qwen2.5 14B | 96 · 98 · 39 | dùng được; ở một phép thử khác ngày 25/10, 1 trong 3 đoạn bị lẫn chữ Hán |
| gpt-oss 20B | 84 · 170 · 128 | đợt đầu chỉ trả về 190 ký tự rồi dừng |
| Qwen2.5 32B | 21 · 19 (hai đợt) | một đợt trả lời bằng tiếng Anh dù được yêu cầu dịch sang tiếng Việt |
| Aya 35B | 3,9 · 3,9 · 3,9 | dịch đủ, nhưng mất gần 9 phút cho một tài liệu |

Đặt cạnh số cuối năm 2026:

| | Tháng 10/2025 | Tháng 12/2026 |
|---|---|---|
| Cỡ model dùng hằng ngày | 14–20 tỉ tham số | 30 tỉ; chạy thử được model 95 tỉ (MoE) |
| Điểm 60 bài viết code, chấm ngày 29/12/2026 | 9,2 % · 9,2 % · 44,2 % | 91,7 % (Muse 30B) |
| Tốc độ một luồng, model cỡ 30 tỉ | 19–21 token/giây (Qwen2.5 32B) | 179–185 token/giây (Muse 30B) |
| Ngữ cảnh | cấu hình ghi 8.192 token | đã xử lý một đầu vào ~399 nghìn token |
| Nhiều người cùng lúc | không có số đo | 32 yêu cầu, 0 lỗi trong bài thử |
| Đọc ảnh | không có trong ba model hằng ngày | có, còn lỗi ở mục 5 |
| Việc giao cho máy | dịch, soạn nháp ngắn | thêm viết và sửa mã có kiểm thử, đọc tài liệu dài |

Trừ dòng điểm 60 bài, hai thời điểm dùng phép thử khác nhau: độ dài đầu ra, công cụ đo và nội dung đều khác. Bảng này **không** tách được phần tiến bộ của model khỏi phần của engine và cách nén; mục 7.2 xem riêng engine.

**Cho model cũ làm bài hôm nay.** Năm 2025 chúng tôi không có bộ chấm viết code. Sáng 29/12/2026, chúng tôi cho ba model đó làm đúng 60 bài, mỗi model đủ 180 mẫu, không cuộc gọi nào lỗi:

| Model | Loại | Đạt đủ, nhiệt độ 0,2 (KTC 95 %) | Đạt đủ, nhiệt độ 0 | Ca kiểm thử đạt | Thời gian mỗi bài, trung vị |
|---|---|---|---|---|---|
| Qwen2.5 14B | dense | 9,2 % (3,3–16,7) | 10,0 % | 34 % | 3,9 s |
| Qwen2.5-Coder 14B | dense | 9,2 % (2,5–16,7) | 8,3 % | 38 % | 4,0 s |
| gpt-oss 20B, suy luận thấp | MoE | 44,2 % (32,5–55,8) | 46,7 % | 71 % | 6,0 s |
| *Muse 30B, để so* | dense | 91,7 % (85,8–96,7) | 90,0 % | 93 % | 6,4 s |

![Điểm 60 bài của model năm 2025 và 2026](hinh/1-diem-xua-va-nay.png)

Muse hơn gpt-oss 20B 47,5 điểm (KTC 95 % theo cặp: 35,0 đến 59,2). Khoảng cách này lớn hơn nhiều so với sai số của bộ bài. Giữa hai model Qwen2.5 thì không thấy khác biệt.

Bốn điều phải đọc kèm:

- **Đây không phải máy của năm 2025.** Model cũ chạy trên Ollama 0.40.21 của hôm nay, ngữ cảnh 16.384 token, 4 yêu cầu cùng lúc, bản nén của Ollama. Muse chạy trên Basalt, ngữ cảnh 131.072, 8 yêu cầu cùng lúc, bản nén NVFP4. Engine và cách nén có thể góp phần vào chênh lệch.
- Muse lớn hơn: 30 tỉ tham số so với 14 và 20 tỉ. Chúng tôi không tách được phần nào do cỡ model, phần nào do model mới hơn.
- Chấm «đạt đủ» rất gắt: sai một ca là trượt. Tính theo ca kiểm thử, model cũ đúng 34–71 %, không tệ như cột đầu gợi ra.
- Bài được soạn để phân loại các model chúng tôi đang cân nhắc bây giờ, nên có thể quá khó với model cũ. Nó không đo việc dịch và soạn nháp, là việc chúng tôi giao cho model cũ hồi đó.

Phép thử ngược lại, cho Muse dịch đúng tài liệu năm 2025, chúng tôi **chưa làm**.

### 7.2. Engine thay đổi

Muốn thấy phần của engine thì phải giữ nguyên model. Trên máy chính, chúng tôi có một cặp như vậy: Qwen4 35B-A3B trên Ollama 0.40 và trên Basalt 0.7.2, đo ngày 10 và 11/12/2026.

| Qwen4 35B-A3B | Ollama | Basalt |
|---|---|---|
| Đọc ~23 nghìn token | 3,2–3,5 s | 0,7–0,8 s (lượt đầu 6,0 s) |
| Đọc ~92 nghìn token | 13,2–14,3 s | 2,8–3,1 s |
| VRAM sau khi nạp | 31,1 GB, cấu hình 3 chỗ | ~21,5 GB |
| Nhiều hội thoại ~100 nghìn token | 3 cùng lúc: đúng 0/3 | 8 cùng lúc: đúng 8/8 |
| 11 bài sửa lỗi, 2 bài cùng lúc | đạt 11/11, 84 s mỗi bài | đạt 9/11, 26 s mỗi bài |

Ba điều cần đọc kèm. Hai bên dùng bản nén khác nhau (Q4_K_M và NVFP4), nên chênh lệch không hoàn toàn do engine. Basalt nhanh hơn nhưng số bài đạt **không** cao hơn, và mỗi ô chỉ một lượt. Chúng tôi cũng không tìm thấy ghi chép vì sao Ollama trả sai cả ba hội thoại dài.

Trên Mac Mini, cặp cùng trọng số là Qwen3.6 35B 4 bit, ngày 24/12/2026:

| Qwen3.6 35B | oMLX 0.8.7 | Splash 1.9.1 |
|---|---|---|
| Đọc 30 nghìn token | 604 tok/s | 730 tok/s |
| Sinh chữ sau đó | 80 tok/s | 132 tok/s (có model phụ) |
| 4 luồng, tổng | 147 tok/s | 224 tok/s |
| 4 luồng, chờ chữ đầu | 0,5 s | 4,5 s |

Splash nhanh hơn, nhưng khi đó không chạy được Gemma 4 là model chúng tôi đã chọn cho máy này. Chúng tôi giữ oMLX.

**Các engine đã thử trước khi chọn**

| Engine | Máy | Kết quả của chúng tôi | Lý do dừng |
|---|---|---|---|
| Ollama | chính | phục vụ từ 2025 tới giữa tháng 12/2026 | giới hạn 3 yêu cầu cùng lúc ở ngữ cảnh 131 nghìn token trên card này |
| llama.cpp | chính | nhanh hơn Ollama 1–3 % với cùng tệp model | không đủ lợi để đổi |
| vLLM | chính | 2/10 bài trên một model; model còn lại không nạp được | không thấy ghi lý do riêng; việc chọn Basalt đã thay cho nó |
| squid5090 | chính | nhanh nhất trên model nó hỗ trợ (286–524 tok/s), 3/10 bài | chỉ chạy một model, một yêu cầu mỗi lúc |
| Strata | chính | chạy được model lớn hơn card; 6/10 bài | tốn 30–41 GB RAM, tự dừng 2 lần |
| Magnitude | cả hai | ổn định: 500/500 yêu cầu trên Mac | đọc đầu vào chậm, không đặt được ngữ cảnh |
| mlx_lm.server | Mac | ~35 tok/s với model 9 tỉ | hỏng sau 23–26 lượt trả lời dài; oMLX chạy 360 lượt không lỗi |

Mỗi engine được thử với model và số bài khác nhau, nên bảng này kể quá trình chọn, **không phải bảng xếp hạng**. Các dự án đều đổi nhanh; kết quả của bản hôm nay có thể khác.

**Đo lại ngày 29/12, chỉ có chất lượng.** Qwen4 35B-A3B làm 60 bài trên hai engine, nhiệt độ 0, suy luận thấp:

| | Ollama 0.40.21 | Basalt 0.11.0 |
|---|---|---|
| Bản nén, ngữ cảnh | Q4_K_M, 16.384 | NVFP4, 131.072 |
| Yêu cầu cùng lúc | 1 | 8 |
| Đạt đủ (KTC 95 %) | 60,0 % (48,3–71,7) | 68,3 % (56,7–80,0) |
| Tốc độ mỗi yêu cầu, trung bình | 256 tok/s | 304 tok/s |
| Trả lời bị cắt vì chạm trần 14.000 token | 8 trong 61 mẫu | 0 trong 180 mẫu |

Chênh theo cặp là −8,3 điểm cho Ollama, KTC 95 % từ −21,7 đến +6,7, p = 0,36: **chưa** thấy khác biệt về chất lượng. Lượt Ollama hết giờ giữa chừng: 119 trong 180 mẫu không chạy, nên chỉ có đủ phần nhiệt độ 0. Tốc độ mỗi yêu cầu trên Basalt không thấp hơn dù phục vụ 8 yêu cầu cùng lúc thay vì 1. Phép so thông lượng 1 đến 32 luồng giữa hai engine như dự định thì chúng tôi **chưa đo**.

Điều chúng tôi rút ra: chúng tôi bắt đầu bằng engine dễ dùng và ổn định, và nó đủ cho giai đoạn một vài người. Chỉ khi nhiều người dùng cùng lúc với tài liệu dài, engine mới thành chỗ nghẽn. Ai mới bắt đầu không cần đi thẳng tới bước cuối.

### 7.3. Bài học về cách đo

Nhật ký cũ ghi «Success» cho cả đợt gpt-oss chỉ trả 190 ký tự và đợt Qwen2.5 32B trả lời sai ngôn ngữ, vì script chỉ kiểm yêu cầu có chạy xong hay không. Tốc độ không có nghĩa gì khi chưa kiểm nội dung.

## 8. Dùng được vào việc gì

Chúng tôi chia theo mức bằng chứng, để người đọc biết chỗ nào là đo và chỗ nào là suy ra.

| Việc | Doanh nghiệp | Cá nhân | Căn cứ |
|---|---|---|---|
| Viết và sửa mã nhỏ, có bộ kiểm thử | trợ lý cho đội dev, người đọc lại trước khi đưa vào | công cụ tự động, học lập trình | **đã đo**: 90,0 % và 91,7 % ở bộ 60 bài; 33/33 và 23/24 ở bài sửa lỗi, suy luận thấp |
| Tra và trích ý trong tài liệu dài | hợp đồng, quy trình, biên bản | sách, tài liệu học | **đo một phần**: máy xử lý được đầu vào tới ~399 nghìn token; khả năng tìm đúng chi tiết thì chưa đo được (mục 4.3) |
| Đọc chữ trong ảnh, hoá đơn, đơn hàng | nhập liệu nháp, có người đối chiếu | ghi chi tiêu, chép tài liệu | **đo một phần**: 64 lượt trên 6 ảnh tự tạo không có lỗi gọi; ảnh chụp thật và tỉ lệ đọc sai chưa đo, và còn lỗi bộ nhớ ở mục 5 |
| Tóm tắt, soạn nháp, dịch | thư, thông báo, biên bản | ghi chú, thư từ | **chưa đo chất lượng** bằng bộ chấm; cần người đọc lại |
| Xử lý hàng loạt ban đêm | phân loại, gắn nhãn, trích trường | dọn kho ghi chú | **suy ra** từ khoảng 1.000 token/giây ở 32 luồng với câu hỏi 3.000 token; điện mỗi token cũng thấp nhất khi gom nhiều việc |
| Hỏi đáp trên kho tài liệu riêng | quy trình, chính sách | kho ghi chú cá nhân | **suy ra**: cần thêm bước tìm kiếm, bài này không đo |

**Ước số người dùng.** Với câu hỏi khoảng 3.000 token, chờ 6 giây ở 4 yêu cầu cùng lúc và 10 giây ở 8. Trong một nhóm văn phòng, hiếm khi mọi người bấm cùng một giây, nên số người dùng được nhiều hơn số yêu cầu cùng lúc. Nhiều hơn bao nhiêu thì tuỳ cách làm việc; hãy đo đỉnh yêu cầu cùng lúc của nhóm mình thay vì đoán.

**Máy đỡ Mac Mini** đủ cho một người hoặc việc nền: đầu vào khoảng 8 nghìn token chờ 13 giây mới có chữ đầu, 32 nghìn token mất khoảng 67 giây. Ba việc dài cùng lúc có thể mất hơn hai phút.

**Khi nào nên chạy tại chỗ**

- Dữ liệu không muốn gửi ra ngoài.
- Việc lặp lại nhiều, đầu ra kiểm được bằng máy hoặc bằng mắt.
- Cần chạy cả khi mất mạng ra ngoài.

**Khi nào không nên**

- Việc khó, sai thì đắt, không có cách kiểm. Bộ bài của chúng tôi gần chạm trần nên không cho phép nói model tại chỗ ngang các model cloud mạnh nhất.
- Dùng ít. Khi đó trả theo lượt thường rẻ hơn mua card.
- Không có người trông máy. Sự cố ở mục 5 chỉ lộ ra vì có người theo dõi.

**Chạy tại chỗ không tự làm dữ liệu an toàn.** Vẫn cần khoá truy cập, phân quyền, sao lưu và cập nhật. Một cổng model mở nhầm ra internet có thể tệ hơn dùng cloud.

**Cách tính tiền.** Chi phí mỗi tháng ≈ (giá máy ÷ số tháng dùng) + (công suất trung bình × số giờ × giá điện) + giờ công người trông. So con số đó với tiền cloud cho cùng số việc **làm đạt**, không phải cùng số token.

## 9. Điều có thể làm sai lệch kết quả

- Bộ bài do chúng tôi soạn, nhỏ, và khoảng một nửa số bài (31 ở lượt 20/12, 32 ở lượt 29/12) cả Muse lẫn Qwen4 đều luôn đạt. Khi so Muse với Mistral, chỉ 12 bài có khả năng phân biệt.
- Chỉ có một máy cho mỗi cấu hình. Chưa đo trên card khác.
- Mỗi phép đo ngày 29/12 chỉ có 3 đợt mỗi mức. Muse và Qwen4 đo buổi sáng, Qwen3.8 và Mistral buổi tối, nên chênh lệch nhỏ giữa hai nhóm có thể do trạng thái máy. Lượt chạy lại Muse để kiểm độ trôi đã bị bỏ vì hết giờ.
- Qwen3.8 chỉ đo ở 1, 8 và 32 luồng, không đo mức 125 nghìn token, điện và bộ nhớ. Bản dựng của nó thêm một họ model so với bản dựng của ba model kia, cùng phiên bản engine.
- Các model chạy trên hai phiên bản engine ở bảng ngày 20/12; bảng ngày 29/12 thì cùng một phiên bản. Mức suy luận của Qwen4 khác nhau giữa hai ngày.
- Tốc độ đọc đầu vào của Mistral lệch 15 lần giữa sáng và tối cùng ngày. Đã loại trừ trần RAM một mình, chưa tìm ra nguyên nhân.
- Bộ chấm cấm một số thư viện. Chúng tôi chưa tách riêng số bài trượt vì luật này.
- Bản dựng của chúng tôi tự báo mã `8cc852895c`. Đó là commit gộp trong kho riêng của chúng tôi, nên không tra được trên kho gốc; mã nguồn engine giống tag v0.11.0 (`14a54d72`).
- Bài thử tải dùng văn bản lặp, dễ hơn việc thật. Phép tìm chi tiết ở mục 4.3 có lỗi thiết kế và chưa chạy lại.
- Trong lúc đo tải ở mục 4.2 và 4.3, máy vẫn phục vụ người dùng thật, nên thời gian có thể bị nhiễu.
- Tệp cấu hình ở mục 2.2 là bản rút gọn của cấu hình đang chạy; bản rút gọn này chưa được dựng thử từ đầu.

## 10. Làm lại

1. Dựng engine và tải model theo mục 2.2, kiểm `sha256`.
2. Lưu ý: `compose.yml` trong bài là bản rút gọn, chúng tôi chưa dựng thử từ đầu; hỏng ở đâu xin báo lại. Chạy `docker compose up -d`, đợi nhật ký báo đã nạp xong trọng số. Trạng thái «healthy» của container chưa đủ.
3. Chạy bộ đo trong thư mục kèm bài: `do-tai.py` cho mục 4.2, 4.3 và 5, `do-luong.py` cho mục 6.2.
4. Chạy `tinh-so-lieu.py` để ra lại mọi con số của lượt sáng 29/12 từ dòng thô, và `tinh-so-lieu.py du-lieu -29-12-toi` cho lượt tối. Tính lại các khoảng tin cậy từ `diem-60-bai.csv` bằng `tinh-cap.py`. Các khoảng này lấy mẫu ngẫu nhiên, nên đổi hạt giống có thể lệch vài phần mười điểm.
5. Soạn 20–30 bài từ việc của chính bạn rồi so hai model theo cặp. Bước này đáng giá hơn mọi bảng điểm, kể cả bảng của chúng tôi.

Muốn kiểm nhanh máy của mình, chạy mười bài mẫu theo `goi-thu/README.md`. Chỉ chấm trong container không mạng, vì đó là mã do model viết.

Bộ 60 bài gốc chưa công khai, vì chúng tôi còn dùng để chọn model lần sau.

## 11. Câu hỏi còn mở

- Giữ sẵn VRAM có hết lỗi đọc ảnh không, và mất bao nhiêu tốc độ?
- Với phép thử đã sửa ở mục 4.3, model tìm đúng chi tiết tới độ dài nào?
- `int8` và `nvfp4` cho bộ đệm khác nhau thật không? Với 60 bài, chúng tôi chưa đủ mẫu để kết luận.
- Trên 32 yêu cầu cùng lúc, hoặc với câu hỏi dài, Muse có đuổi kịp Qwen4 không? Ở 32 yêu cầu với câu hỏi ngắn thì chưa.
- Mistral đọc đầu vào chậm đi vì thứ tự đo hay vì bộ nhớ đệm? Cách thử: giữ trần 64 GB, chạy thông lượng trước rồi đo đọc dài.
- Vì sao hai model dense tăng sản lượng khác nhau khi thêm người (2,7 lần và 2,0 lần)?

Nếu bạn chạy lại và ra số khác, xin gửi kèm phần cứng, phiên bản engine và tham số. Số trái với chúng tôi có ích hơn số giống.

## Tài liệu

1. Shazeer và cộng sự, *Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer*, 2017. arXiv:1701.06538
2. Fedus và cộng sự, *Switch Transformers*, 2021. arXiv:2101.03961
3. Jiang và cộng sự, *Mixtral of Experts*, 2024. arXiv:2401.04088
4. DeepSeek-AI, *DeepSeek-V3 Technical Report*, 2024. arXiv:2412.19437
5. Basalt, mã nguồn và tài liệu: github.com/jesdga95/basalt (`docs/running.md`, `docs/models/museglimmer.md`, `docs/models/qwen4-35b-a3b.md`, `docs/models/mistral5.md`, bản v0.11.0)

*Với các bài 1–4, chúng tôi chỉ dựa vào phần tóm tắt. Truy cập 29/12/2026.*
