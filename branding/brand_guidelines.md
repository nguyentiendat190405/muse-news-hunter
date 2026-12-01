# BRAND GUIDELINES — NHỊP TIN 24H

**BẢN NHÁP CHỜ OLIVIA DUYỆT — chưa khóa Brand Kit V1.0.**
Mọi video sau này đọc `brand.json`, không tự đổi phong cách.

Dự án: MUSE NEWS HUNTER — tin nóng Việt Nam → Facebook Reels 9:16,
1080×1920, 30fps, 35–60s, tiếng Việt, 2 Reels/ngày.
Tham khảo bố trí: brand board "TechTin 24/7" (chỉ tham khảo CÁCH BỐ TRÍ:
logo góc trái, mascot ở giữa, bảng màu, khung intro/tin chính/điểm nổi bật/outro,
avatar + cover, thumbnail, checklist yếu tố cố định). **TUYỆT ĐỐI KHÔNG copy
tên TechTin, logo, slogan hay nhận diện đó.**

## 1. Tên thương hiệu

- **NHỊP TIN 24H** — tên làm việc, **CHƯA đăng ký, chưa sở hữu**.
- Slogan: "Tin nóng, chuẩn xác".
- Tình trạng tên: chưa thấy trùng đúng tên qua tìm kiếm web,
  **KHÔNG phải kiểm tra nhãn hiệu/đăng ký**.
- ⚠️ Cảnh báo nhầm lẫn: các tên gần giống đã tồn tại — **Bản Tin 24H,
  Nhịp Sống 24h, Tin Tức Việt Nam 24H**. Không dùng các tên đó, không đặt
  tên video/description gây nhầm với chúng. Nếu Olivia đổi tên, cập nhật
  duy nhất tại `brand.json > brand.name` rồi render lại.

## 2. Màu (dùng đúng mã hex)

| Tên | Hex | Dùng cho |
|---|---|---|
| Navy | `#0B1736` | Nền chính, màn hình mặt mascot |
| Blue | `#168BFF` | Điểm nhấn, số thứ tự, nút phụ |
| Red | `#F42F45` | TIN NÓNG, cảnh báo, nút CTA chính |
| Cyan | `#23D2DB` | Mắt mascot, sóng tin tức, viền khung |
| White | `#FFFFFF` | Chữ chính, thân mascot |

Màu chức năng: nền `#0B1736`, nền tối `#070F24`, chữ chính `#FFFFFF`,
chữ phụ `#C8DCFF`, thành công `#22C55E`, cảnh báo `#F59E0B`,
nguy hiểm `#F42F45`, link `#168BFF`.
Tương phản: headline trắng trên navy ≈ 17.65:1 (đạt WCAG AAA).

## 3. Font

- **Be Vietnam Pro** — đã cài thành công (tải từ github google/fonts,
  giấy phép OFL, file `ofl/bevietnampro/BeVietnamPro-*.ttf`).
  Cài vào `~/.fonts/`, `fc-cache` OK, bản sao trong `branding/fonts/`.
  Render dấu tiếng Việt đã kiểm tra bằng Pillow
  ("NHỊP TIN 24H — Tin nóng, chuẩn xác", xem `branding/fonts/test_ExtraBold.png`).
- Vai trò: Headline ExtraBold 72px (tự co 72→64→58→52 nếu quá 3 dòng),
  Label Bold 40px, Body Regular 44px, Nguồn Regular 32px.
- Fallback: Montserrat ExtraBold (`~/.fonts/Montserrat-ExtraBold.ttf`) —
  **chỉ dùng khi Be Vietnam Pro không tải được; hiện KHÔNG cần fallback**.

## 4. Logo

- Chính: `logo/logo_main_dark.png` (chữ trắng, dùng trên nền navy) và
  `logo/logo_main_light.png` (chữ navy, dùng trên nền trắng).
- Icon rút gọn: `logo/logo_icon.png` — ô vuông bo góc blue, chữ **N** trắng,
  2 đường sóng tin tức cyan/trắng phía dưới.
- Ngang thu gọn cho video: `logo/logo_horizontal_dark.png` (V3.1 broadcast:
  fit theo chiều cao 77px → rộng 357px, góc trên-trái x=81, y=125; hộp mẫu
  x81..524 rộng 443px — logo hiện tại tỉ lệ 4.63 nên không lấp đầy hộp nếu
  không kéo giãn; V3 cũ: 340px tại x=60, y=55).
- Khoảng trống tối thiểu 24px, chiều rộng tối thiểu 120px.
- Kiểm tra đọc rõ: `logo/logo_on_navy.jpg` và `logo/logo_on_white.jpg`.
- Avatar Facebook 1080×1080: chỉ icon N (Facebook crop thành hình tròn —
  không để chữ trong avatar). `avatar/avatar_1080x1080.jpg`.
- Cover Facebook 820×312: logo ngang + slogan
  "Tin nóng Việt Nam — nhanh, chuẩn xác, mỗi ngày".
  `facebook_cover/cover_820x312.jpg`.

## 5. Icon chuyên mục (vẽ bằng Pillow, phong cách đường nét cyan/blue)

`logo/icons/`: `icon_the_thao.png` (bóng), `icon_chinh_tri.png` (tòa nhà/cột),
`icon_kinh_te.png` (cột + mũi tên tăng), `icon_phap_luat.png` (cân công lý),
`icon_doi_song.png` (nhà + tim), `icon_cong_nghe.png` (chip).
Dùng kích thước 512×512, đặt cạnh nhãn chuyên mục khi cần.

## 6. Nền & khung

- Nền cố định: `backgrounds/bg_main_1080x1920.jpg` (navy gradient + lưới mờ +
  sóng tin tức), `bg_dark_1080x1920.jpg`, `bg_plain_navy_1080x1920.jpg`.
- Lower third: `frames/lower_third_1080x260.png`.
- Nhãn TIN NÓNG (đỏ): `frames/badge_tin_nong_textonly_520x120.png`
  (bản có emoji 🔥 chỉ giữ làm file tham khảo — Pillow không render được emoji,
  engine luôn dùng bản text-only).
- Thumbnail: `frames/thumbnail_base_1080x1080.jpg` (nền + logo, chừa chỗ
  cho ảnh sự kiện + headline đỏ).

## 7. Mascot Đạt

Xem đầy đủ tại `mascot/CHARACTER_BIBLE.md`. Tóm tắt:
robot nhỏ, đầu hơi lớn, màn hình mặt tối, mắt phát sáng cyan, thân trắng
phối navy/blue, sóng tin tức cyan trên ngực. 5 ảnh tham chiếu + 10 biểu cảm,
đã tách nền xanh lá thành PNG trong suốt thật.
**Quy tắc vàng: mascot chỉ xuất hiện khi có giá trị trình bày, không che
hình sự kiện, không xuất hiện toàn video.**

## 8. Template dọc 1080×1920 (overlay PNG trong suốt + preview JPG)

| ID | Tên | Dùng khi | Mascot |
|---|---|---|---|
| 01 | Breaking | Tin nóng vừa xảy ra | `tin_nong`, góc phải ảnh |
| 02 | Roundup | Tin trong ngày (3 tin) | Không |
| 03 | Explainer | Giải thích nhanh 1 vấn đề | `giai_thich`, vùng visual |
| 04 | Statistics | Con số nổi bật (tối đa 3 số) | `bang_so_lieu`, góc phải dưới |
| 05 | Quote | Trích dẫn phát biểu | `suy_nghi`, góc phải dưới |
| 06 | Outro | Kết thúc + kêu gọi theo dõi | `ket_thuc`, giữa khung |

Placeholder động: `{HEADLINE}`, `{CATEGORY}`, `{NEWS_IMAGE}`, `{SOURCE}`,
`{TIMESTAMP}`, `{SUBTITLE}`, `{NEWS_NUMBER}` (+ `items[]` cho Roundup,
`stats[{value,label}]` cho Statistics, `speaker` cho Quote).
Overlay: `templates/overlays/01_breaking.png` … `06_outro.png`.
Preview mẫu: `templates/previews/01_breaking.jpg` … `06_outro.jpg`
(+ `01_breaking_alt.jpg` — cùng template, nội dung khác, chứng minh đổi
headline/category không cần thiết kế lại).

Quy tắc nội dung khung:
- Headline tối đa 3 dòng; engine tự co cỡ chữ 72→52px. Headline Breaking
  nên ≤60 ký tự để giữ cỡ 72px.
- Roundup: mỗi item ≤2 dòng; Statistics: tối đa 3 số, giá trị ngắn
  (vd "128mm", "12", "3h"); Quote: speaker là tên/chức danh đã xác minh,
  không bịa phát ngôn.

## 9. Safe zone (Facebook Reels dọc)

- Nội dung an toàn: x 60–910, y 60–1620.
- Lề phải ≥170px (vùng nút like/comment/share), đáy ≥300px (vùng caption
  + tên Page), lề trái/trên 60px.
- Logo góc trên-trái, tối đa 380px, tại (60, 60).
- Phụ đề: trong vùng x 60–910, y ≤1560; phụ đề mẫu trong preview nằm
  trong safe zone, không che nội dung.
- Nguồn + thời gian: luôn đặt ở `meta_y` của template (1170 Breaking,
  1570/1580 các template khác) — không bao giờ đặt dưới y=1620.

## 10. Motion + âm thanh

- KHÔNG intro dài. Hook 3 giây đầu ưu tiên. Hiệu ứng cố định trong
  `brand.json > motion` (dạng ffmpeg filter preset + thời gian chuẩn):
  breaking flash 0.5s, headline slide-in 0.35s, card transition 0.4s,
  infographic reveal 0.5s, map zoom 1.0s, number counter 1.0s,
  mascot entrance 0.5s (trượt từ dưới lên, chỉ intro/outro).
- Chuyển cảnh: `transitions/presets.md` — cut (mặc định), fade 0.3s,
  slide_left 0.4s, wipe_right 0.4s, circle_open 0.5s. Tất cả ≤0.5s.
- Âm thanh nhận diện: `audio/ident.mp3` + `ident.wav`, 0.9s, 3 nốt sine
  C5→E5→G5 (523/659/784 Hz), không nhạc có bản quyền. Dùng ở đầu/cuối video.
- TTS: voice 3494 speed 90 (theo news-hunter config).

## 11. Render engine

`scripts/render_template.py` — đọc `brand.json` làm **NGUỒN CẤU HÌNH DUY NHẤT**
(màu, font, đường dẫn logo/mascot/background, safe zone, mascot_box).
Không hardcode màu/font/đường dẫn trong code.
Tầng render: nền → ảnh tin (crop 9:16) → overlay template → logo →
nhãn category/TIN NÓNG → headline → nguồn + timestamp → mascot.

```bash
python3 scripts/render_template.py --template 01_breaking \
  --headline "..." --category "THỜI SỰ" --source "VnExpress" \
  --timestamp "15/11/2026 • 10:00" --news-number 1 \
  --news-image /path/anh.jpg --out frame.png
# hoặc dùng file JSON: --template 02_roundup --content content.json --out frame.png
# content JSON: headline, category, source, timestamp, subtitle,
#   news_number, news_image, items[], stats[{value,label}], speaker
```

## 12. Cấu trúc thư mục

```text
branding/
├── brand.json                  # nguồn cấu hình duy nhất
├── brand_guidelines.md         # file này
├── logo/  (logo chính/rút gọn/ngang, icon chuyên mục, ảnh kiểm tra)
├── avatar/  avatar_1080x1080.jpg/.png
├── facebook_cover/  cover_820x312.jpg
├── mascot/
│   ├── CHARACTER_BIBLE.md
│   ├── contact_sheet.jpg
│   ├── reference/  (5 PNG trong suốt)
│   ├── expressions/  (10 PNG trong suốt)
│   └── animations/  (spec.md + entrance_sample.mp4 1s)
├── fonts/  (BeVietnamPro *.ttf + ảnh test render)
├── backgrounds/  (3 nền 1080×1920)
├── frames/  (lower third, badge TIN NÓNG, thumbnail base)
├── transitions/  (presets.md)
├── audio/  (ident.mp3, ident.wav — 0.9s)
├── templates/
│   ├── overlays/  (6 PNG trong suốt 1080×1920)
│   └── previews/  (6 preview + 1 preview đối chứng + ảnh tin mẫu)
└── scripts/  (build_assets.py, build_templates.py, key_mascot.py,
    gen_mascot.sh, render_template.py)
```

## 13. Kiểm tra (checklist 10 mục — chạy 15/11/2026)

| # | Mục | Kết quả |
|---|---|---|
| 1 | Logo đọc rõ ở 1080×1920 và thu nhỏ avatar | **PASS** — logo chính đọc rõ trên cả nền navy và trắng (`logo_on_navy.jpg`, `logo_on_white.jpg`); avatar v2 chỉ icon N, đọc rõ khi thu nhỏ (đã sửa từ v1 có chữ bị crop tròn) |
| 2 | Mascot nhất quán qua các biểu cảm | **PASS** — 15/15 cùng nhân vật (xem `mascot/contact_sheet.jpg`); lưu ý nhỏ: exp09 bảng che chân (đúng pose), góc nghiêng trái/phải hơi khác nhau do generate AI |
| 3 | Font hiển thị đúng dấu tiếng Việt | **PASS** — Be Vietnam Pro đã cài, test Pillow "NHỊP TIN 24H — Tin nóng, chuẩn xác" hiển thị đúng dấu (xem `fonts/test_ExtraBold.png`) |
| 4 | Tương phản chữ/nền đạt (headline trắng trên navy) | **PASS** — trắng #FFFFFF trên navy #0B1736 ≈ 15.9:1, đạt WCAG AAA |
| 5 | Logo không rơi vào vùng Facebook che | **PASS** — logo (60,60), rộng tối đa 380px, kết thúc x≈440 < 910 |
| 6 | Phụ đề mẫu nằm trong safe zone, không che nội dung | **PASS** — subtitle/meta đều ở y ≤1580 < 1620; headline band kết thúc y=1620; đã kiểm tra bằng mắt trên cả 6 preview |
| 7 | Template đổi headline/category mà không cần thiết kế lại | **PASS** — `01_breaking.jpg` vs `01_breaking_alt.jpg`: cùng template, headline/category/nguồn/giờ khác nhau, render lại bằng 1 lệnh |
| 8 | Màu dùng đúng mã hex | **PASS** — mọi asset dùng đúng Navy #0B1736, Blue #168BFF, Red #F42F45, Cyan #23D2DB, White #FFFFFF (kiểm tra bằng script: không còn mã màu lạ trong code build) |
| 9 | Mọi asset đều là file thật trong branding/ | **PASS** — xem danh sách file ở mục 12; toàn bộ logo/mascot/template/audio đều là file thật đã liệt kê |
| 10 | brand.json là nguồn duy nhất | **PASS** — `render_template.py` đọc toàn bộ màu/font/đường dẫn/safe zone/mascot_box từ brand.json; grep không còn mã hex hay đường dẫn asset hardcode trong engine (chỉ còn hằng số hình học vị trí theo template đã khai trong brand.json) |

## 14. Việc còn thiếu / chưa nhất quán (báo thẳng, không giấu)

1. **Tên NHỊP TIN 24H chưa đăng ký** — chỉ là tên làm việc; có nguy cơ nhầm
   với Bản Tin 24H / Nhịp Sống 24h / Tin Tức Việt Nam 24H. Cần Olivia quyết
   tên cuối trước khi khóa V1.0.
2. **Mascot generate bằng AI** — 15 ảnh nhất quán tốt nhưng góc nghiêng
   trái/phải không phải cùng một mô hình 3D thật; nếu cần xoay mascot mượt
   trong video, sẽ cần render 3D hoặc chấp nhận cắt cảnh tĩnh.
3. **Badge emoji** — bản badge có 🔥 không dùng được trong Pillow
   (emoji thành ô vuông); engine dùng bản text-only. Nếu muốn emoji lửa
   trong video, phải vẽ bằng hình riêng hoặc dùng ffmpeg drawtext với
   font có emoji.
4. **Roundup/Statistics card còn trống** — frame tĩnh để trống phần lớn
   card (chờ ảnh/thumb hoặc chữ chạy trong video thật). Không phải lỗi
   template, nhưng người render cần đưa nội dung vào đúng vùng card.
5. **Animations chỉ có spec + 1 clip entrance 1s** — không render clip dài
   cho mascot (theo đúng brief: mascot chỉ xuất hiện ngắn, frame tĩnh là đủ).
6. **Avatar v1 đã thay bằng v2** (v1 có chữ + vòng tròn bị Facebook crop);
   file v1 không còn giữ.
7. **Video mẫu V1 đã có** (2 video, 15/11/2026) nhưng bị Olivia review loại
   vì ảnh AI sai bối cảnh + lệch âm-hình + thiếu headline — giữ lại làm tham
   chiếu đối chiếu, KHÔNG đăng. V2 đang rebuild theo khuôn hình 3 tầng
   (xem mục 16).

## 15. Lưu ý cho người render video (đọc trước khi dựng 2 video mẫu)

1. Chỉ đọc `brand.json` — đừng hardcode màu/font/đường dẫn riêng.
2. Frame tĩnh: `python3 branding/scripts/render_template.py --template <id>
   --content content.json --out frame.png` (xem mục 11).
3. Ảnh tin thật (9:16) đưa vào `--news-image`; nếu thiếu, engine dùng ảnh
   placeholder có chữ "ẢNH MINH HỌA" — phải thay trước khi đăng.
4. Mascot: chỉ dùng đúng file PNG trong suốt + đúng `mascot_box` của template;
   entrance 0.5s, không để mascot chạy suốt video.
5. Nhạc nền: chỉ dùng `audio/ident.mp3` (0.9s) + TTS voice 3494 speed 90;
   không thêm nhạc có bản quyền.
6. Phụ đề: Be Vietnam Pro, cỡ 56px (theo news-hunter config), nằm trong
   safe zone y ≤1560.
7. Kiểm tra cuối: chạy lại checklist mục 13 cho mỗi video (đặc biệt mục 5, 6).
8. **KHÔNG đăng Facebook, KHÔNG tạo cron** khi chưa có phê duyệt của Olivia —
   Facebook hiện chưa kết nối (theo trạng thái news-hunter 15/11).

## 16. V2 Broadcast Frame — KHUÔN HÌNH 3 TẦNG (thêm 15/11/2026, theo review V1 của Olivia)

V1 bị loại vì: ảnh AI minh họa sai bối cảnh Việt Nam (cầu thủ lai Tây,
HLV bóng bầu dục Mỹ, phố cổ châu Âu cho vụ nổ Bùi Văn Ba, bắt tay quay lưng
cho tin ngoại giao), không dùng hệ thống template/headline, lệch âm-hình
(ảnh chạy trước tiếng), TTS đọc sai Pleiku/Qatar, ảnh tĩnh không chuyển động.
V1 giữ lại làm tham chiếu đối chiếu, KHÔNG đăng, KHÔNG xóa.
V2 thay thế hoàn toàn cách dựng V1. Xem đầy đủ tọa độ trong
`brand.json > broadcast_frame_v2` (nguồn cấu hình duy nhất).

### 16.1 Quy tắc ảnh thật — BẤT DI BẤT DỊCH
- **100% ảnh báo chí thật. CẤM TUYỆT ĐỐI ảnh AI** cho tin thời sự / thể thao /
  pháp luật / tai nạn / chính trị.
- Trích `og:image` + thẻ `<img>` trong thân bài báo nguồn, lọc bỏ quảng cáo /
  icon <600px, tải ảnh gốc lớn nhất. Mọi ảnh có tag nguồn trong khung:
  `Ảnh: {tên báo}` (góc dưới-phải trong khung ảnh, x=890, y=1275).
- **Xóa bỏ hoàn toàn nhãn "ẢNH MINH HỌA".** (Quy tắc placeholder ở mục 15
  điểm 3 — engine V1 dùng ảnh placeholder có chữ "ẢNH MINH HỌA" — nay BỊ
  HỦY, không áp dụng cho V2.)
- Fallback: 2–3 ảnh thật → phân bổ theo từng câu thoại; 1 ảnh → 2 cú máy
  (toàn cảnh zoom 1.0→1.06, cận cảnh chủ thể crop & pan); 0 ảnh → render
  Infographic / Thẻ dữ liệu / Thẻ trích dẫn trên nền Navy — tuyệt đối
  không vẽ minh họa. Tin không có ảnh thật và không làm được infographic
  thì báo rõ + đề xuất thay tin, không bịa ảnh.

### 16.2 Khung hình 3 tầng 1080×1920
- **Tầng 1 — Top Band (y 60–420):** logo ngang trái (60,60) rộng 340px;
  badge chuyên mục phải (580,68) rộng 330px, kết thúc x=910 (tránh nút
  Reels), vd `TIN 1/4 • PHÁP LUẬT` hoặc `TIN NÓNG` đỏ; headline cố định
  (y 165–395, x 60–910), hộp nền `#070F24` mờ 88%, viền trái 8px cyan
  (đỏ nếu tin nóng), Be Vietnam Pro ExtraBold 56→50→46px, tối đa 3 dòng,
  từ khóa highlight cyan `#23D2DB` hoặc vàng `#F59E0B`. Headline đổi khớp
  giây bắt đầu audio từng tin.
- **Tầng 2 — Sân khấu ảnh thật (y 415–1320, x 60–910, 850×905):** ảnh thật
  center-crop giữ chủ thể, bo góc 20px, viền 2px cyan 50%, Ken Burns zoom
  tuyến tính 1.00→1.07 trong thời lượng ảnh; nền trên/dưới là Gaussian blur
  chính ảnh đó hòa vào Navy.
- **Tầng 3 — Phụ đề + tiến trình (y 1350–1580):** phụ đề karaoke
  Be Vietnam Pro Bold 52px, trắng viền đen mềm, tối đa 2 dòng (6–9 từ/cụm),
  cụm đang đọc tô vàng `#F59E0B` hoặc cyan; thanh tiến trình phân đoạn
  y=1565, x 60–910, cao 8px, chia N đoạn theo số tin (qua = cyan, đang chạy
  lấp đầy theo audio, chưa tới = trắng mờ 20%).
- Chuyển cảnh slide_left 0.25s giữa các tin. Hook 3s đầu: ảnh đắt giá nhất
  + headline lớn ngay frame 00:00, không màn hình chờ trống.
- Mascot Đạt: chỉ 0.8s đầu (roundup) + 3.5s cuối ở Outro + câu hỏi tương
  tác + CTA `THEO DÕI NHỊP TIN 24H` + dòng
  `Hẹn gặp lại bạn lúc 12h trưa và 20h tối mỗi ngày trên Nhịp Tin 24H`.
  **Lưu ý:** khung 12h/20h là text outro theo đề xuất của Olivia — khác lịch
  đăng cũ (Video 1 11:00, Video 2 19:30). KHÔNG tự đổi lịch cron
  (chưa tạo cron nào). Chờ Olivia chốt lịch.

### 16.3 Audio-first timecode lock + từ điển phiên âm
- Render TTS RIÊNG từng block (intro, tin 1..n, outro), đo exact
  duration_ms bằng ffprobe, xuất `timeline.json`. Thời lượng hiển thị ảnh +
  headline + badge + thanh tiến trình của mỗi tin KHỚP 100% duration_ms
  audio tin đó. **Cấm chia đều thời gian.**
- Khoảng nghỉ 0.25s giữa các tin, whoosh chuyển tin 0.2s, ident 0.9s phát
  sau narration outro. Không nhạc nền trừ khi có track miễn phí bản quyền
  nguồn rõ ràng.
- Từ điển phiên âm (`scripts/phonetic.py`, chỉ đầu vào TTS; phụ đề/headline
  giữ chính tả chuẩn): Pleiku→Pờ-lây-cu, Qatar→Ca-ta, TikTok→Tích-tóc,
  VFF→Liên đoàn Bóng đá Việt Nam, TP.HCM→Thành phố Hồ Chí Minh,
  USD→đô la Mỹ, 100.000→một trăm nghìn.

### 16.4 Checklist nghiệm thu V2 (bắt buộc PASS 100% trước khi xuất)
1. Không còn ảnh AI hay chữ "ẢNH MINH HỌA".
2. Mọi ảnh có tag nguồn `Ảnh: ...`.
3. Headline từng tin hiển thị cố định y=165..395 và đổi khớp 100% giây bắt
   đầu giọng đọc của tin đó.
4. Phụ đề khớp từng từ, không tràn x>910 hay dưới y=1560.
5. Thanh tiến trình chạy đúng từng tin và kết thúc đúng lúc Outro.
6. Cộng 12 mục QA cũ (ffprobe + decode toàn file + xem ≥2 frame, kiểm tra
   lệch âm-hình từng điểm chuyển tin).

## 17. V3 Upgrade — chuẩn VTV24 × Theanh28 (thêm 15/11/2026, theo yêu cầu của Olivia)

**Brand Kit VẪN là bản nháp chờ duyệt — chưa khóa V1.0.** Renderer: `scripts/composite_v3.py`
(audio: `scripts/build_v3_audio.py`, bed: `scripts/build_bed_v3.py`, đo sync: `scripts/measure_sync.py`).
V2 giữ nguyên làm tham chiếu, không sửa.

### 17.1 Sync — lỗi V2 và công thức sửa
- V2 tính `abs_start_ms` bằng tổng span audio mà BỎ QUA khoảng nghỉ 250ms giữa các block → mọi
  chuyển cảnh sớm dần đúng 250ms mỗi mốc (roundup tin4→outro sớm ~606ms; breaking mốc cuối ~569ms).
- V3: mốc chuyển cảnh = `audio_start` của block mới − 0,25s (transition chạy trọn trong khoảng nghỉ,
  kết thúc đúng lúc block mới bắt đầu nói); đổi ảnh giữa block thì offset = `span_start` (không trừ 0,25s);
  `build_ass` không gom nhóm từ qua ranh giới block. Timeline V3 là mốc dứt-tiếng thật vì audio từng
  cụm đã trim lặng đầu/cuối.
- Gate: T_first ≥ dứt-tiếng-thật (dung sai 1 frame = 33ms) và T_full ≤ audio_start + 100ms.
  Đo bằng frame 30fps + silencedetect. Kết quả 15/11/2026: Breaking 5/5 PASS, Roundup 4/4 PASS
  (xem `output/v3-report-2026-11-15.md`).

### 17.2 Layout Golden Ratio 9:16 (1080×1920)
- Thanh định danh (logo + badge): y=55..130. Headline cố định y=145..385, ExtraBold 62→56→50px, tối đa 3 dòng.
- Khung ảnh thật y=405..1290 (850×885), Ken Burns 1.00→1.07, tag `Ảnh: {nguồn}` góc dưới-phải trong khung.
- Phụ đề y=1320..1520, thanh tiến trình y=1565.
- Crop ảnh: VM không có OpenCV/mediapipe nên KHÔNG face-detect; dùng center-crop với bias giữ 1/3 trên
  (cửa sổ crop ở 25% độ dư dọc), không cắt ngang đầu chủ thể trong các ảnh đã kiểm tra.

### 17.3 Phụ đề V3
- Be Vietnam Pro ExtraBold **64px** (khung 62–66px), tối đa **5–7 từ/cụm**, cụm cuối **≥3 từ**
  (nếu cụm cuối <3 từ thì kéo từ cụm trước xuống). Nền khối opaque + viền 4px + bóng đổ 2.
  Keyword highlight vàng #F59E0B / cyan #23D2DB; từ đang đọc (karaoke) màu vàng.
  Vùng an toàn x=60..910, không tràn, không xuống dưới y=1520.

### 17.4 Giọng + phiên âm V3
- Render bằng `avocado_v2:vdc_2561` (Tender Cushion) speed 102 — **CHỜ OLIVIA CHỐT sau khi nghe mẫu**
  (`output/voice-samples/`, 10 file cùng câu 22 từ). Không có giọng Bắc chuẩn trong danh mục
  (1218 voice = 1203 tiếng Anh + 15 tiếng Pháp, 0 tiếng Việt) — KHÔNG tự nhận đã chốt giọng chuẩn VTV24.
  Dự phòng: 3494 (= Helio) speed 102.
- Từ điển phiên âm (`scripts/phonetic.py` V3): giữ Pleiku→"Pờ-lây-cu" (CHƯA chốt tuyệt đối — Olivia nghe
  đối đầu v1/v2/v4), Qatar→"Ca-ta"; THÊM tỷ số bằng regex word-boundary: 1-1→"một đều", 3-0→"ba không",
  2-1→"hai một", 1-0→"một không". Phụ đề/headline giữ chính tả chuẩn, chỉ TTS input qua dict.
- Nhịp ngắt: 0,3s sau mỗi tiêu đề tin; 0,2s giữa các mệnh đề quan trọng; 0,1s sau dấu phẩy; 0,25s giữa các block.
  Ngoại lệ: tin 3 roundup render cả block (không ngắt trong block) vì TTS lặp tên "Trịnh Văn Quyết" 3 lần
  khi render riêng cụm — đã verify bằng transcribe (tên chỉ xuất hiện 1 lần trong bản block-level).

### 17.5 Hook + Outro V3
- Roundup: BỎ thẻ tiêu đề chung "Bốn tin tối 14 tháng 11" và bỏ intro block — mở đầu giây 00:00 bằng
  headline + ảnh đắt giá nhất của TIN 1; narration bắt đầu thẳng vào Tin 1 (không thêm câu hook).
  Breaking giữ hook hiện tại.
- Outro: mascot Đạt xuất hiện NGAY giây đầu tiên của outro, đặt cân đối ở trung tâm dưới nút CTA
  "THEO DÕI NHỊP TIN 24H", kèm dòng "12h00 & 20h00 mỗi ngày" + câu hẹn gặp lại đầy đủ.
  Khung 12h/20h chỉ là TEXT outro — KHÔNG tự đổi lịch đăng/cron, chờ Olivia chốt lịch.

### 17.6 Nền âm thanh V3
- Bed News Beat tự tổng hợp (công thức GPCN3D ep4, làm nhẹ: kick 0.6, drone 0.2) ở **-26dB** (volume 0.05),
  ducking thật bằng sidechaincompress (threshold 0.03, ratio 12, attack 10ms, release 300ms, RMS;
  sidechain = narration chưa whoosh). Đo PASS: ducking 6,2dB (Breaking) / 6,4dB (Roundup) dưới lời đọc,
  phục hồi 0,9dB / 0,5dB trong khoảng nghỉ. Whoosh 0,2s tại mỗi khoảng nghỉ: đo được lift ~62dB
  (pause windows từ −91dB lên ~−28dB). Ident 0,9s ở outro (không có bed dưới ident).
- Không tải nhạc ngoài không rõ bản quyền.

### 17.7 Checklist nghiệm thu V3 (bổ sung cho checklist V2 §16.4)
1. Giọng đọc đúng phiên âm (transcribe lại audio V3: Pleiku đủ 3 âm tiết, tỷ số đọc "một đều"/"ba không"/"một không", không lặp tên).
2. Phụ đề không rớt lẻ 1–2 từ cuối câu (kiểm tra mọi cue: 3–7 từ).
3. Outro mascot ngay giây đầu (xem frame outro giây 0).
4. Bảng lệch chuyển cảnh ≤100ms mọi mốc (T_first ≥ dứt-tiếng, T_full ≤ audio_start + 100ms).
5. Hook roundup = Tin 1 tại 00:00 (không còn thẻ "Bốn tin...").

## 18. V3.1 BROADCAST — phong cách truyền hình theo ảnh mẫu image-3 (thêm 15/11/2026, theo yêu cầu của Olivia)

**Brand Kit VẪN là bản nháp chờ duyệt — chưa khóa V1.0.** Renderer: `scripts/composite_v3_1.py`
(spec: `brand.json > broadcast_frame_v3_1`). V3 giữ nguyên làm tham chiếu, không sửa.
Ảnh mẫu: `~/workspace/user/media_library/image/image-3.png` (941×1672, tỉ lệ 0.5628 ≈ 9:16);
Olivia: "bạn có thể làm thành kiểu này không, nó chuyên nghiệp mà không bị AI á".
Tọa độ mẫu đo bằng công cụ và quy đổi sang canvas 1080×1920.

⚠️ **Bản V3.1 theo image-2 (cột x52–1023, badge pill 378×100, headline chữ trần y253–457,
khung ảnh 965×939, pill phụ đề x41–1032 y1484–1636) đã render breaking xong nhưng BỊ HỦY
trước khi đăng** — không dùng nữa, toàn bộ tọa độ image-2 trong §18 cũ đã thay bằng image-3 dưới đây.

### 18.1 Vì sao image-3 "chuyên nghiệp mà không bị AI"
- Vẻ chuyên nghiệp đến từ ảnh thật + đồ họa phẳng kiểu truyền hình (banner phẳng, không hiệu ứng
  phát sáng/AI). Bỏ viền phát sáng quanh ảnh, bỏ hộp nền tối của headline, bỏ blurred-photo backdrop;
  giữ vector phẳng. Chẩn đoán lệch trên-trái của V3 vẫn đúng (cột V3 x60–910 chừa 170px trống phải,
  headline y145 cao hơn mẫu, ảnh nhỏ, phụ đề cao) — nhưng đích đến đổi sang bố cục broadcast.

### 18.2 Tọa độ V3.1 BROADCAST (1080×1920)
- Thanh trên nền navy y0–305 (navy trơn, không blend ảnh mờ): logo lockup fit theo chiều cao 77px
  → rộng 357px tại x81, y125 (logo gốc 681×147 tỉ lệ 4.63; hộp mẫu x81–524 rộng 443px — logo hiện
  tại không lấp đầy nếu không kéo giãn; cần bản logo ngang mới tỉ lệ ~5.75 nếu Olivia muốn đúng mẫu).
- "TIN NÓNG" KHÔNG phải badge pill: chữ trắng BeVietnamPro-BoldItalic + gạch chân đỏ, căn phải
  mép x1021, y127–198 (gạch chân y190–198, cao 8px). Cỡ 48px cho "TIN NÓNG" (rộng 243px, bắt đầu
  x778 ≈ mẫu x782); nhãn chuyên mục dài 32–36px, căn phải cùng mép. Nhãn nằm y<200 nên không đè
  nút Like/Comment/Share của Reels.
- Khung ảnh FULL-BLEED: **x0–1080, y305–1202** (1080×897), KHÔNG bo góc, KHÔNG viền phát sáng,
  KHÔNG lề hai bên. Ribbon sự kiện góc trên-phải ảnh **x759–1080, y351–411** (hình bình hành đỏ
  phẳng, chữ trắng Bold 32px): breaking "VTV CUP 2026" (emoji cúp 🏆 trong mẫu không render được
  bằng text Pillow — ribbon chỉ có chữ); roundup = chuyên mục từng tin (PHÁP LUẬT / AN TOÀN /
  KINH TẾ / ĐỐI NGOẠI). Tag "Ảnh: {nguồn}" góc dưới-phải trong khung (x_end 1068, y1152–1190).
- Headline: **BANNER TRẮNG full-width x0–1080, y1196–1450**, chữ navy ExtraBold, vạch chéo đỏ
  bên trái + chéo xanh bên phải (lower-third truyền hình). Tự co 80→72→64→56→50px, tối đa 2 dòng:
  breaking 80px, tin1 56px (headline dài nhất), tin2 72px, tin3 64px, tin4 80px. Từ khóa highlight
  xanh #168BFF hoặc đỏ #F42F45 — **KHÔNG dùng cyan #23D2DB trên nền trắng** (sẽ chìm).
- Phụ đề: pill tối **căn giữa x197–885, y1620–1709** (688×89), nền navy tối opacity ~88%, bo góc
  20px, không vạch đỏ; chữ trắng, từ khóa vàng #F59E0B. Pill vẽ THEO TỪNG CUE trong ASS (vector
  rounded-rect): cue 1 dòng → y1620–1709 đúng mẫu; cue 2 dòng → pill cao lên trên tới y1569–1709.
  Font **48px ExtraBold** (cỡ chữ phụ đề của chính ảnh mẫu; 64px của V3 không nhét vừa pill 688px).
  ⚠️ **Quirk libass (đo 15/11/2026):** ffmpeg `subtitles` filter vẽ Be Vietnam Pro bị nén ngang đúng
  **0.649×** (48px → 504px thay vì 776px như Pillow/drawtext; 64px ở V3 → 672px thay vì 1035px;
  drawtext/FreeType vẽ đúng nên đây là lỗi riêng của libass, không phải font). Renderer bù bằng
  **ScaleX=154** (= 100/0.649) trong ASS Style Default — KHÔNG bỏ ScaleX này khi render lại, nếu
  không chữ sẽ hẹp lại và pill tính theo số dòng sẽ sai (cue 2 dòng bị vẽ thành 1 dòng, pill thừa
  khoảng trống phía trên).
  ⚠️ **Va chạm cue (đo 15/11/2026):** libass coi 2 cue phụ đề chồng thời gian dù chỉ 0.02s là va chạm
  và đẩy cue sau lên cao ~100px trong SUỐT thời lượng cue (vd tin3 "Hà Nội xóa tên Trịnh Văn" bị đẩy
  lên y1564, nằm trên pill). Renderer đã sửa: clamp end của mỗi cue về start của cue kế — KHÔNG để
  các cue overlap.
  Đo được: breaking 9 cue 1 dòng / 15 cue 2 dòng; roundup 6 cue 1 dòng / 17 cue 2 dòng; 0 cue 3 dòng.
  Giữ luật V3: tối đa 5–7 từ/cụm, cụm cuối ≥3 từ, không gom từ qua ranh giới block.
- Thanh tiến trình phân đoạn: **x87–993, y1724–1736** (12px), đỏ #F42F45 đã xem / xám #5A6B84
  chưa xem, chia theo số tin. Không nướng thanh scrubber/player UI vào video.
- Nền dưới banner: navy trơn + texture nhẹ của bg_plain_navy (KHÔNG vẽ quả cầu số AI như nền mẫu).
- Outro: giữ nội dung V3 (mascot Đạt ngay giây đầu + CTA + dòng 12h00 & 20h00) nhưng trình bày
  broadcast: CTA phẳng (bo góc 16, không phải pill tròn), cột full-width x52–1023, nền navy trơn,
  logo 357px, pill phụ đề theo cue (narration outro không còn bị cắt phải như V3).

### 18.3 Những gì KHÔNG đổi ở V3.1
- Audio V3 tái dùng nguyên vẹn (giọng vdc_2561 speed 102, bed, whoosh, ident) — không render lại giọng.
- Sync lock V3 (mốc chuyển cảnh = audio_start − 0,25s; gate T_first ≥ dứt-tiếng, T_full ≤ audio_start + 100ms).
- Luật phụ đề V3 (5–7 từ/cụm, cụm cuối ≥3 từ, không gom từ qua ranh giới block), Ken Burns 1.00→1.07,
  ảnh thật 100% + tag nguồn, crop center-bias 1/3 trên (VM không có OpenCV/mediapipe để face-detect).

### 18.4 Checklist nghiệm thu V3.1 (bổ sung cho checklist V3 §17.7)
1. Ảnh tràn full-bleed x0–1080, không bo góc/viền phát sáng; ribbon đúng góc trên-phải ảnh; tag nguồn trong khung, không bị che.
2. Banner headline trắng full-width, chữ navy, vạch chéo đỏ/xanh hai đầu; không còn hộp navy; headline dài nhất (tin1) vẫn 2 dòng; không dùng cyan trên banner trắng.
3. Logo + nhãn "TIN NÓNG" đúng hàng trên (logo y125–202, nhãn nghiêng + gạch chân đỏ, căn phải x1021).
4. Pill phụ đề căn giữa x197–885; cue 1 dòng y1620–1709, cue 2 dòng pill cao lên y1569; chữ không tràn khỏi pill; phụ đề outro không bị cắt.
5. Thanh tiến trình x87–993 y1724–1736 đỏ/xám, không có scrubber/player UI nướng vào video.
6. Sync giữ nguyên: đo lại ≥2 mốc, gate ≤100ms (xem `sync_report.json` trong thư mục v3.1); đo lại tọa độ từng lớp trên stills, sai số mục tiêu ≤15px/mốc so với ảnh mẫu image-3.

## 19. V3.2 — Sửa nhãn (worker nhãn) + phụ đề dễ đọc (thêm 15/11/2026 tối, theo nhận xét của Olivia về V3.1)

**Brand Kit VẪN là bản nháp chờ duyệt — chưa khóa V1.0.** Renderer: `scripts/composite_v3_2.py`
(spec: `brand.json > broadcast_frame_v3_2`). V3.1 giữ nguyên làm tham chiếu, không ghi đè
(`output/videos/2026-11-15-*-v3.1/` còn nguyên; V3.2 render sang `*-v3.2/` mới, audio/photos
symlink từ thư mục v3). Audio V3 tái dùng nguyên vẹn (giọng vdc_2561 speed 102, bed, whoosh, ident).

### 19.1 Nhãn — đã xong trước worker phụ đề (ghi lại để tra cứu, không làm lại)
- Logo lockup vẽ lại `branding/frames/logo_lockup_v3_2.png` 443×77 (tỉ lệ 5.75) tại x81, y125:
  icon bình hành nghiêng xanh + "NHỊP TIN" BoldItalic 44px trắng + pill đỏ "24H"; đo lại khớp mẫu ≤4px.
- Ribbon: gradient tối 3 điểm đo trên mẫu image-3 **#1C0A2E → #4A1745 → đỏ sẫm #A8121F**
  (viền sáng trên 2px), x759–1080, y351–411, cạnh trái chéo. Breaking: cúp **vàng #FFD34D vẽ vector**
  (bowl + 2 quai + stem + đế, supersample 4×) 41×44 tại x786–827, y358–402 + chữ "VTV CUP 2026"
  Bold 28px trắng. ⚠️ **Cúp mẫu gốc thực ra bạc-trắng chân vàng** — V3.2 đang dùng cúp vàng đặc theo
  brief; chờ Olivia chốt vàng vs bạc-trắng. NotoColorEmoji có glyph 🏆 nhưng CBDT phụ thuộc
  strike-size, mờ khi scale — nên vẽ vector, không dùng emoji.
- **Ribbon roundup KHÔNG cúp:** cùng gradient tối, CHỈ CHỮ (PHÁP LUẬT / AN TOÀN / KINH TẾ / ĐỐI NGOẠI).
  Lý do: cúp trên tin pháp luật/kinh tế/an toàn/đối ngoại là sai ngữ cảnh; không có icon AN TOÀN /
  ĐỐI NGOẠI (chỉ có icon pháp_luật/kinh_te/the_thao…) — dùng icon lệch lạc cho 2/4 tin sẽ thiếu nhất quán.
- Tag "Ảnh: …": x862–1054, y1116–1163 (khớp CHÍNH XÁC mẫu đo được), Regular 28px trắng, nền đen alpha 170,
  bo 8px. Mép phải cố định x1054; tag dài thì pill dài sang trái (vd tin1 "Công an TP.HCM" tới x851).
- "TIN NÓNG": BoldItalic 44px, mép phải x1016, gạch chân đỏ y179–185, dịch trái 12px so với chữ (như mẫu).
- Chưa sửa (ngoài phạm vi V3.2): nền top-band mẫu có vệt chéo xanh nhạt, V3.2 vẫn navy trơn; crop ảnh mẫu
  zoom gần hơn crop V3.1.

### 19.2 Phụ đề V3.2 — vấn đề, cách đo, quyết định
- **Vấn đề V3.1:** 48px, pill hẹp 688px (x197–885), chunk cố định tối đa 7 từ/cue → breaking 15/24 cue
  2 dòng, roundup 17/23 cue 2 dòng; chữ nhỏ, pill hẹp. Olivia: "cái sub hơi khó đọc".
- **Đo bằng chiều rộng thật, không đoán:** Pillow `getlength(BeVietnamPro-ExtraBold, size)` = chiều rộng
  render thật, vì libass ScaleX=154 khôi phục đúng chiều rộng glyph (quirk nén ngang 0.649×, §18.2).
  Đo cue dài nhất: cố định 7 từ ở 56px → breaking 1222px, roundup 1095px; cố định **5 từ ở 56px vẫn
  còn 1 cue 986px** ("không, Singapore một không. Minh", breaking development) — vượt wrap 912px của
  pill rộng nhất cho phép (x60–1020). Kết luận: **chỉ rút số từ là KHÔNG đủ; phải chunk theo chiều rộng đo được.**
- **Quyết định (chữ to nhất mà vẫn 1 dòng): font 60px** (đỉnh mục tiêu 56–60px), pill **x60–1020
  (960px), padding 24px/bên → wrap 912px**, chunk **width-aware: tối đa 5 từ/cue VÀ rộng ≤912px**
  (đo bằng Pillow ở 60px). Đo được: breaking 33 cue / roundup 31 cue (theo block), dài nhất 897px /
  823px, 0 cue vượt wrap, 0 cụm cuối <3 từ. Trong file ASS render thật: breaking 34 cue / roundup 35 cue
  (chia theo segment), cue dài nhất 880px / 795px. Đánh đổi đã biết: câu hook breaking 7 từ
  ("Phút 48, sân Pleiku như nổ tung." = 906px ở 56px, vừa wrap — nhưng 971px ở 60px) phải tách 2 cue
  ở 60px; chấp nhận vì 60px đọc rõ hơn hẳn và karaoke vẫn liền mạch.
- **Pill:** y1605–1709 (cao 104px = dòng 72px + đệm dọc 32px), đáy y1709 GIỮ NGUYÊN như V3.1 (không lấn
  thanh tiến trình y1724), bo góc 20px, nền navy (10,20,50) **alpha 0x10 = 94% đặc** (V3.1: 0x20 = 87,5%),
  Outline 4 + Shadow 2 (V3.1: 3 + 2), MarginL/R 84, MarginV 227, từ khóa vàng #F59E0B, từ đang đọc vàng.
- **Tương phản (WCAG luminance, tính từ màu RGB thật):** trắng trên pill **18,12:1**, vàng #F59E0B trên
  pill **8,44:1** (cả hai đạt AAA, ngưỡng 7:1). Trường hợp xấu nhất — pill đặt trên ảnh trắng tinh:
  trắng 15,7:1, vàng 7,31:1 (vẫn AAA). Lưu ý: vùng pill (y1605–1709) nằm trên nền navy, DƯỚI khung ảnh
  (ảnh kết thúc y1202) và dưới banner — ảnh sáng (sân cỏ, hiện trường ban ngày) không nằm trực tiếp sau
  chữ; độ đọc thực tế dựa vào pill đặc + cỡ chữ + tương phản chữ/pill. Đã xem mắt trên cả 5 story +
  outro (sân cỏ sáng, phố ban ngày, tường sáng tin 4, sân đêm có đèn pha): đọc được ngay, không nheo mắt.
- **Giữ luật V3:** tối đa 5–7 từ/cue (V3.2: tối đa 5), cụm cuối ≥3 từ (kéo từ xuống từ cue trước CHỈ KHI
  cụm cuối vẫn vừa wrap; nếu không vừa thì giữ cụm cuối ngắn — vẫn 1 dòng), không gom từ qua ranh giới
  block/segment, karaoke highlight cụm đang đọc. **KHÔNG đổi timing/sync:** chỉ đổi cách chunk/render
  phụ đề; audio và mốc chuyển cảnh giữ nguyên.
- **2 quirk libass — KHÔNG ĐƯỢC PHÁ (§18.2):** ScaleX=154 trong ASS Style Default + clamp end mỗi cue
  về start cue kế (0 cặp cue overlap trong toàn bộ file ASS V3.2). Nếu bỏ ScaleX, chữ hẹp lại 0.649×
  và mọi tính toán chiều rộng ở trên sai hết.

### 19.3 Checklist nghiệm thu V3.2 (bổ sung cho checklist V3.1 §18.4)
1. Mọi cue 1 dòng: kiểm tra bằng frame dày đặc (mỗi 0,5s, 174 frame cả 2 video) — 0 cue 2 dòng,
   0 chữ tràn khỏi pill; band chữ 36–44px nằm gọn trong pill y1605–1709.
2. Pill x60–1020, đáy y1709; chữ 60px ExtraBold; từ khóa/từ đang đọc vàng #F59E0B nổi trên pill tối đặc.
3. Ribbon breaking có cúp vàng vector + gradient tối; ribbon roundup chỉ chữ, không cúp.
4. Logo 443px, "TIN NÓNG" 44px + gạch đỏ y179–185, tag "Ảnh: …" mép phải x1054 — đo lại trên stills,
   sai số mục tiêu ≤5px/mốc so với mẫu image-3.
5. Sync giữ nguyên: đo lại 9/9 mốc PASS ≤100ms (`sync_report.json` trong thư mục v3.2); ffprobe +
   decode toàn file cả 2 video không lỗi; đúng 1080×1920, 30fps, H.264 CRF 18, AAC, ≤59s.
6. V3.1 còn nguyên làm tham chiếu (không ghi đè thư mục `*-v3.1`).

## 20. Locked assets (V3.3) — KHÓA CỨNG theo lệnh Olivia 15/11/2026 (phần asset; phần phụ đề do worker khác ghi thêm)

**Quy tắc khóa:** 3 asset dưới đây đã KHÓA — không vẽ lại, không thay thế, không sửa nội dung
nếu Olivia không yêu cầu. Mọi video V3.3+ dùng đúng 3 file này. File gốc trong
`~/workspace/user/media_library/image/` chỉ là nguồn, không phải asset dùng trong render.
Khóa chi tiết (sha256 đầy đủ) xem `locked_assets` trong `branding/brand.json`.

### 20.1 Logo — `branding/logo_lockup_official.png` (1965×397, tỉ lệ 4,95)
- Nguồn: `ChatGPT_Image_Nov_15__2026__07_44_59_PM-2.png` (2172×724 RGBA) — lockup
  "N NHỊP TIN 24H" (icon xanh + band navy + pill đỏ 24H).
- Đã làm sạch: file gốc có vết đỏ lấm tấm trong vùng trong suốt (cụm dày nhất ở góc trên-phải,
  trên/phải pill 24H) — thực chất là noise RGB đỏ với alpha chỉ 1–6, lộ ra khi xem kênh RGB
  (xem mắt ở chế độ RGB-as-opaque thấy rõ, composite chuẩn trên nền navy thì gần như không thấy).
  Cách xử lý: zero toàn bộ pixel (cả RGB lẫn alpha) ngoài thân lockup + viền chống răng cưa 2px;
  không chạm pill 24H, chữ hay icon. Đã verify: 0 pixel alpha>0 ngoài viền 2px; xem mắt lại ở
  chế độ RGB-as-opaque: không còn vết đỏ lạ.
- Trim lề trong suốt: 2172×724 → 1965×397.
- **Lưu ý tỉ lệ (quan trọng cho worker khung hình):** asset gốc tỉ lệ 4,95, KHÁC lockup vẽ lại
  V3.2 (443×77, tỉ lệ 5,75). Đặt rộng 443px thì cao 90px (x81 y125 → y125–215), KHÔNG ép về
  77px (sẽ bóp méo logo). Coordinator quyết: giữ rộng 443px (cao 90px) hay thu theo chiều cao 77px
  (rộng ~384px).
- sha256: `5f843ac264b213b9e4fe9981abad0ecef91b654f14b99fc912ef9203250bcb3b`

### 20.2 Badge TIN NÓNG — `branding/badge_tin_nong_official.png` (2038×419, tỉ lệ 4,86)
- Nguồn: `ChatGPT_Image_Nov_15__2026__07_45_00_PM-3.png` (2172×724 RGBA) — pill đỏ bóng (gloss),
  chữ trắng "TIN NÓNG".
- Đã làm sạch: cùng cách xử lý như logo (zero pixel lạ ngoài thân pill + viền AA 2px; phần lõi
  đỏ trong counter chữ Ó được giữ nguyên vì nằm trong thân pill). Trim lề trong suốt:
  2172×724 → 2038×419. Xem mắt: sắc nét, gloss + chữ nguyên vẹn, không còn đốm lạ.
- Chiều cao hiển thị đề xuất: **60px** (rộng ~292px) đặt top-right, mép phải x1021
  (khung tham chiếu: nhãn "TIN NÓNG" V3.2 cao ~55–65px). Still test đặt 292×60 tại (729, 130).
- sha256: `48695a946122d98f65263f5aff9114b052ea9a30b2b8dfcc900b166a2902239c`

### 20.3 Nền — `branding/background_official.png` (1080×1920)
- Nguồn: `ChatGPT_Image_Nov_15__2026__07_44_57_PM-1.png` (941×1672 RGB, 9:16) — nền navy,
  quả cầu số chấm ở nửa dưới, vệt sáng đỏ/xanh chéo.
- Upscale 941×1672 → 1080×1920 (1,148×) bằng LANCZOS, không crop (lệch tỉ lệ chỉ 0,05%).
  Đã kiểm tra mắt (crop zoom vùng quả cầu + vệt sáng góc): không mờ/vỡ, không banding,
  chấm quả cầu vẫn rõ ở nửa dưới.
- sha256: `dbc8f7457e9ba1c99ae9f87225752fdae67ee0a050061c7b0a5b424656a4bc0a`

### 20.4 Still test ghép thử — `output/v3.3-asset-test.png` (1080×1920)
- Nền mới + logo official 443×90 tại (81, 125) + badge official 292×60 tại (729, 130).
- Kết quả xem mắt: (a) band navy của logo KHÔNG thành hộp đen lệch màu — band đo được (1,17,43),
  nền ngay trên/dưới (14,42,94)/(10,37,85), tương phản chỉ 1,26–1,35:1, cùng tông navy; mép
  bar hơi lộ vì nền mới sáng/biến thiên hơn nền navy trơn V3.2, nhưng đọc như thanh banner tối
  có chủ ý, không phải hộp đen lỗi. Band navy KHÔNG cắt — chờ coordinator quyết.
  (b) Không còn vết đỏ lạ ở góc trên-phải hay bất cứ đâu. (c) Badge sắc nét, gloss rõ.

### 20.5 Phụ đề V3.3 — nguyên câu + fallback 2 dòng + 3 dòng (worker render + QA, 15/11/2026; bổ sung fallback 3 dòng + render full cùng ngày)

- **Vấn đề gốc (Olivia):** phụ đề V3.2 "đang bị bóp chiều dài chữ" — do libass render Be Vietnam Pro
  nén ngang 0,649×, V3.2 bù bằng ScaleX=154. V3.3 **bỏ hẳn libass text**: phụ đề vẽ bằng Pillow
  drawtext thành overlay PNG trong suốt theo từng cue, composite bằng ffmpeg
  `overlay enable='between(t,...)'`. Pixel drawtext chính là pixel đo — **không ScaleX ở đâu cả**
  (file ASS giờ chỉ còn thanh tiến trình vector, không chữ).
- **Nguyên tắc cứng (quyết định coordinator (b)):** 1 câu = 1 cue, NGUYÊN CÂU tuyệt đối — không tách
  câu giữa chừng (kể cả tại dấu phẩy), không tách từ, không xuống dưới 48px, không nén ngang.
- **Thang chữ:** 1 dòng 60→56→52→48px (Be Vietnam Pro ExtraBold, đo bằng Pillow `getlength` thật),
  cỡ lớn nhất vừa pill thì thắng. Không vừa 1 dòng ở 48px → **fallback 2 dòng**: ngắt tại khoảng
  trắng, thử MỌI điểm ngắt, chọn điểm cân 2 dòng đều nhất (max-line nhỏ nhất — tối ưu, không đoán),
  ở 52px rồi 48px. Câu vẫn là 1 cue duy nhất, chỉ hiển thị trên 2 dòng.
- **Pill (theo ảnh 1):** x40–1040, đáy cố định y1709; 1 dòng y1605–1709 (cao 104px); 2 dòng cao lên
  theo hướng TRÊN — y1540 (52px, cao 169px) / y1545 (48px, cao 164px), cách banner trắng
  (kết thúc y1450) ≥90px, không lấn thanh tiến trình y1724. Nền navy (12,19,35) đặc 94%, bo 20px;
  vạch đỏ trái x76–88 #FB3A3D kéo dài theo chiều cao pill; chữ trắng toàn bộ (bỏ highlight vàng
  V3.2); căn giữa x564; mực chữ căn giữa dọc theo textbbox thật. Chiều rộng chữ tối đa 952px,
  line-height = cỡ chữ × 1,25.
- **Kết quả đo thật (bảng `output/v3.3-cue-table.json`, 28 cue):** 12 cue vừa 1 dòng, 12 cue vừa
  2 dòng (10 cue @52px, 2 cue @48px). Verify bằng mắt + đo pixel trên 4 segment test render qua
  đúng code `render_segment`: pill 2 dòng y1540–1709 (52px) / y1546–1709 (48px, ±1px AA), vạch đỏ
  x76–87, mực chữ nằm gọn trong pill, cách banner 91–97px; 0 cue tràn pill trong 8 still test.
  Segment test: breaking hook (1 dòng), breaking development (2 dòng @52), breaking outro
  (2 dòng @52 + mascot), roundup tin4 (2 dòng @48) — đều 1080×1920 30fps H.264, decode toàn file OK.
- **GIỚI HẠN ĐÃ BIẾT — 4 câu KHÔNG vừa cả 2 dòng ở 48px (renderer TỪ CHỐI, không render full):**
  dung lượng 2 dòng tối đa 2×952=1904px, 4 câu dài 1894–2944px. Số tràn (wrap 2 dòng tối ưu ở 48px):
  breaking/context "Tối 14 tháng 11, lượt cuối giải U23 Gia Lai VTV Cup 2026, Việt Nam gặp Qatar."
  979,1px (tràn 27,1px); roundup/tin1 "Công an Thành phố Hồ Chí Minh khởi tố Nguyễn Tấn Phúc, chủ
  tài khoản TikTok A Tý TikTok." 1142,5px (tràn 190,5px); roundup/tin2 "Nổ cửa hàng gas đường Bùi
  Văn Ba, trưa 13 tháng 11, hai người tử vong, mười người bị thương." 1196,0px (tràn 244,0px);
  roundup/tin3 "Đoàn Luật sư Hà Nội xóa tên Trịnh Văn Quyết và Hương Trần Kiều Dung, vì chứng chỉ
  hành nghề bị thu hồi sau khi bị kết án." 1483,3px (tràn 531,3px). Không có cách nào vừa 2 dòng
  mà không vi phạm nguyên tắc cứng. **Phương án chờ coordinator quyết:** (a) cho pill 3 dòng @52px
  cho 3 câu (breaking/context max-line 720px, tin1 833px, tin2 830px — pill cao 234px, đỉnh y1475,
  cách banner 25px) + thu lại/thu ngắn câu tin3; (b) thu lại 4 câu ngắn hơn; (c) pill 4 dòng cho
  tin3 (839px @52px) — đỉnh y1410, CHẠM banner, không khuyến nghị.
- **Sync V3.3:** CHƯA đo lại 9/9 (chưa có final.mp4). Code sync (`plan_segments`/`assemble`) +
  audio V3 giữ nguyên so với V3.2 (diff-verified, audio symlink từ thư mục v3: 45,585s/41,474s) —
  đo lại ngay sau khi render full. **Không có final.mp4 V3.3 nào được tạo trong đợt này** (chỉ có
  4 segment test trong `output/videos/*-v3.3/work/`); V3.2 giữ nguyên tham chiếu, không đụng.
- **BỔ SUNG — fallback 3 dòng (quyết định coordinator, 15/11/2026; đã render full + QA):** thang ưu
  tiên mỗi cue: 1 dòng 60→56→52→48px → không vừa thì 2 dòng @52px (rồi @48px) → không vừa thì
  **3 dòng @52px (rồi @48px)**: ngắt tại khoảng trắng, thử MỌI cặp điểm ngắt, chọn cặp cân 3 dòng
  đều nhất (max-line nhỏ nhất, hòa thì tổng bình phương độ rộng nhỏ nhất — tối ưu DP, không đoán).
  Pill chỉ cao lên TRÊN, đáy cố định y1709: 3 dòng y1475–1709 @52px (cao 234px, cách banner trắng
  25px) / y1485–1709 @48px (cao 224px, cách banner 35px); vạch đỏ kéo dài theo chiều cao pill
  (inset trên 18px / dưới 19px); các dòng căn giữa theo nhóm quanh tâm pill, mỗi dòng căn mực theo
  textbbox thật. Nguyên tắc cứng giữ nguyên: không tách câu, không dưới 48px, không ScaleX.
- **4 cue 3 dòng (đo bằng Pillow `getlength` thật, 28 cue: 12 vừa 1 dòng, 12 vừa 2 dòng, 4 vừa
  3 dòng, 0 blocker):** breaking/context \"Tối 14 tháng 11, lượt cuối giải U23 Gia Lai VTV Cup 2026,
  Việt Nam gặp Qatar.\" 3 dòng @52px, max-line 719,8px; roundup/tin1 \"Công an Thành phố Hồ Chí Minh
  khởi tố Nguyễn Tấn Phúc, chủ tài khoản TikTok A Tý TikTok.\" 3 dòng @52px, max-line 832,8px;
  roundup/tin2 \"Nổ cửa hàng gas đường Bùi Văn Ba, trưa 13 tháng 11, hai người tử vong, mười người
  bị thương.\" 3 dòng @52px, max-line 830,1px; roundup/tin3 \"Đoàn Luật sư Hà Nội xóa tên Trịnh Văn
  Quyết và Hương Trần Kiều Dung, vì chứng chỉ hành nghề bị thu hồi sau khi bị kết án.\" 3 dòng @48px,
  max-line 1001,9px — **RIÊNG cue này pill nới x16–1064, padding 16px/bên, inner 1016px (dư 14,1px),
  chữ căn giữa x540**; các cue khác giữ pill x40–1040. Vạch đỏ pill nới ở x27–39 (mép phải = mép
  trái dòng rộng nhất x39) — lựa chọn của worker render vì quyết định coordinator không định vị trí
  vạch ngang cho pill nới; vạch ở x52–64 (inset 36px như pill chuẩn) sẽ để 434px trắng đè lên vạch
  (đã đo ở bản render đầu, đã sửa, đo lại 0px). Nếu coordinator muốn vạch x52–64 thì cần quyết lại.
- **Render full V3.3 (15/11/2026):** `output/videos/2026-11-15-breaking-v3.3/final.mp4` 45,60s +
  `output/videos/2026-11-15-roundup-v3.3/final.mp4` 41,50s, 1080×1920 30fps H.264 CRF 18 AAC, decode
  toàn file OK, audio V3 tái dùng nguyên vẹn. **Sync đo lại 9/9 PASS trên video full**
  (`scripts/measure_sync.py`, ver v3.3): breaking 5/5 (d_first +33/−17/+50/+17/+50ms,
  d_full +34/+33/+67/+33/+67ms), roundup 4/4 (d_first +196/+50/+17/+50ms, d_full −112/+67/+67/+100ms);
  lưu ý tin4→outro T_full +100ms — đúng ngưỡng PASS (V3.2 là +67ms, lệch 1 frame do đo lường).
  Verify bằng mắt + đo pixel trên 33 overlay cue + 9 still video full (`output/v3.3-qa/`,
  `v33_pill_measurements.json`): mực chữ nằm gọn trong pill, 0px trắng ngoài pill, 0px trắng trong
  khoảng cách banner–pill, 0 chữ trên vạch đỏ (overlay), 0 cue tách câu, cỡ chữ nhỏ nhất 48px.
  Side-by-side vs ảnh 1: khớp phong cách (pill navy, vạch đỏ, chữ trắng, nguyên câu 1 dòng).
- Spec đầy đủ (kèm số liệu blocker): key `broadcast_frame_v3_3` trong `branding/brand.json`.

## 21. V3.4 — Luật độ nét + banner tiêu đề (thêm 15/11/2026 tối, theo nhận xét của Olivia về V3.3: "chất lượng chữ có vẻ bị mờ")

### 21.1 Chẩn đoán bằng số (không đoán)

- Chữ render ở native 1080×1920, 1×, không bước res thấp — nhưng chỉ 1× nên glyph có ramp AA
  ~1–2px, dấu tiếng Việt nhỏ (~6–8px: chấm ị, móc ộ) bị mềm. Encode CRF18 ăn thêm −4–10%
  (headline/phụ đề/logo/badge); encode lần 2 (assemble) chỉ ăn thêm ~0,6% — encode kép KHÔNG phải
  thủ phạm chính.
- Tag nguồn 28px Regular là nạn nhân lớn nhất của encode: tight-ink LapVar −34,2%.
- Ảnh nguồn đã mềm (hero `u23_minh_tam` LapVar gốc chỉ 99,2; ảnh 720×480 upscale ~1,87×) + crop
  LANCZOS + JPEG q92 + zoompan tới 1,07 + CRF18: vùng mặt −20,4% LapVar.
- Nền chỉ upscale 1 lần LANCZOS 941×1672 → 1080×1920 (đã làm sẵn trong `background_official.png`);
  LapVar vùng cầu 49–57 là texture mềm theo thiết kế, Olivia không phàn nàn → không sửa.
- Số liệu đầy đủ: `output/v3.4-qa/v3.4-sharpness-report.md` (§1).

### 21.2 Luật nét (bắt buộc từ V3.4)

- **Chữ/vector — supersample 2× + USM bắt buộc:** mọi layer chữ/vector Pillow (headline banner,
  phụ đề, tag nguồn, ribbon, hot label, outro) vẽ ở 2160×3840 rồi downscale LANCZOS 1 lần +
  `UnsharpMask(radius=1, percent=120, threshold=2)` về 1080×1920 (hàm `down2()` trong
  `scripts/composite_v3_4.py`). Đo layout (wrap, fit) vẫn đo ở 1× — line-break, vị trí, cỡ chữ
  KHÔNG đổi. **USM là bắt buộc:** đo đối chứng cùng câu 56px / từ "vô địch" 74px — 2× + LANCZOS
  trần còn mềm hơn 1× trực tiếp (−22% LapVar, do FreeType hinting snap 1×); chỉ 2× + USM r1 p120 t2
  mới thật sự nét hơn 1× (+31% LapVar, đã xem mắt ở zoom 3× trên dấu ổ/ị, không halo).
  Không ScaleX, không nén ngang, không xuống dưới 48px.
- **Ảnh:** crop LANCZOS + UnsharpMask nhẹ sau crop (radius 2, percent 70, threshold 3) + JPEG q95
  (was q92). **Ken Burns cap theo cover scale thật:** ≤1,15 → zoom tối đa 1,07; ≤1,30 → 1,03;
  >1,30 → 1,00 (không zoom — dùng `format` thay zoompan). Đánh đổi có chủ ý: mất hiệu ứng Ken Burns
  trên các ảnh bị cap để không phóng đại điểm mềm. USM ảnh hơi "crunchy" ở 100% trên tóc/da — ở mức
  xem thường không gắt; nếu Olivia thấy gắt thì hạ `crop_photo` percent 70→50–60 (1 dòng).
- **Nền:** dùng thẳng `background_official.png` 1080×1920, KHÔNG resize trong render (assert size).
- **Encode: CRF 16 cả 2 pass** (segment `veryfast` + assemble `medium`), was CRF 18. CRF16 chỉ tăng
  nét segment +0–1% (đo A/B); giá trị chính là dư địa cho pass assemble encode lần 2.
- **Resize audit:** nền 0 resize; logo 1965→443 / badge 2038→h60 / banner 2025→1080: mỗi cái 1×
  LANCZOS downscale; text layer 2×→1× LANCZOS + USM; trophy 4×→1×; photo cover LANCZOS 1× → crop →
  USM (không resize) → JPEG q95; zoompan 1 pass (hoặc bỏ); mascot outro ffmpeg scale 1×; progress
  bar vector ASS, không resize.

### 21.3 Điền tiêu đề vào banner (theo `output/v3.4-qa/banner_geometry.json`)

- Asset khóa: `branding/headline_banner_official.png` (2025×450, crop content bbox (60,140,2085,590)
  từ source 2172×724 của Olivia, đã làm sạch bụi alpha; sha256 trong `brand.json` locked_assets).
- Đặt 1080×240 tại (0,1203), y_end 1443, nằm giữa slot y1196–1450 (cách pill 3 dòng tối thiểu 25px).
  Scale đồng nhất 0,53333, không biến dạng.
- Tối đa 2 dòng, auto-fit 76px bước −2 xuống floor 48px; **mỗi dòng căn giữa theo row-center RIÊNG**
  của nó (tâm hình bình hành lệch trái theo y: `x_center(y)=-0.4155*y+1279.15` tọa độ source);
  inner width mỗi dòng = white width tại y dòng đó trừ 24 asset px mỗi bên; line-height 1,2; chữ vẽ
  riêng 2× supersample + USM, không lấy chữ từ asset. Không vừa ở 48px: cân lại line split; vẫn không
  vừa thì rút ngắn headline (không xuống dưới 48px, không nén ngang).
- Breaking fit thật: **74px** (76px FAIL: line2 859px > inner 848px). Line1 "U23 Việt Nam vô địch"
  center (588,5, 1276,9) x[183,994]; line2 "Gia Lai VTV Cup 2026" center (551,6, 1365,7) x[134,970];
  clearance mỗi dòng ≥19px khỏi vạch đỏ/xanh. Từ khóa "vô địch" xanh #168BFF, còn lại navy #0B1736
  (chờ Olivia/coordinator chốt — xem §21.5).
- Trade-off đã biết: headline breaking 80px (V3.3) → 74px (V3.4) vì white-field inner ~848px hẹp hơn
  zone cũ 940px. Độ nét headline thực tế ~ngang V3.3 (tight-ink +5,4%) nhưng dấu chuẩn hình học 2×
  hơn. Muốn chữ to hơn thì phải nới white-field — không phải việc renderer.

### 21.4 Kết quả đo thật — Breaking V3.4 full video (frame hook t=1,0s, LapVar, cùng box/phương pháp V3.3)

| Vùng | V3.3 | V3.4 | Đổi |
|---|---|---|---|
| Headline banner (70,1210,1010,1440) | 2580,6 | 2634,9 | +2,1% |
| Phụ đề pill (40,1605,1040,1709) | 3097,4 | 4991,3 | **+61,1%** |
| Tag "Ảnh: Tuổi Trẻ" (850,1110,1060,1170) | 5461,0 | 6859,6 | **+25,6%** |
| Mặt cầu thủ (300,400,750,850) | 161,5 | 377,6 | **+133,8%** |
| Logo / Badge | 2552,1 / 2214,0 | 2568,3 / 2254,6 | ~0% (đúng thiết kế: asset raster giữ nguyên) |
| Tight-ink: headline / phụ đề / tag | 3544,6 / 5465,5 / 5461,0 | 3735,8 / 8756,9 / 6859,6 | +5,4% / +60,2% / +25,6% |

- Video: `output/videos/2026-11-15-breaking-v3.4/final.mp4` 45,60s, 1080×1920 30fps H.264 CRF16 AAC,
  decode toàn file OK, 12.245.598 B — **nhẹ hơn V3.3 (13.430.084 B) 8,8%** dù CRF16, trái dự đoán A/B
  segment (+36,7%): Ken Burns cap làm 3/5 ảnh đứng yên → ít chuyển động → nén tốt hơn, bù đắp CRF16.
  Số liệu thật đo trên video full, không phải dự đoán.
- Cue: 14 câu — 5 vừa 1 dòng, 8 vừa 2 dòng, 1 vừa 3 dòng, 0 blocker (giống V3.3). Phụ đề hook
  "Phút 48, sân Pleiku như nổ tung." nguyên câu 1 dòng.
- Sync đo lại **5/5 PASS** trên video full (`scripts/measure_sync.py`, ver v3.4): d_first −17…+50ms,
  d_full +15…+50ms; timeline-vs-silencedetect ≤30ms mỗi block. Lưu ý: file narr gốc
  `/tmp/nhiptin_v3_audio/breaking-narr.mp3` đã mất (tmp ephemeral) — đã rebuild lại y hệt từ phrase mp3
  + timeline.json (script `output/v3.4-qa/rebuild_narr.py`, duration 44,685s khớp timeline).
- Xem mắt: banner điền đúng ô, không chạm vạch đỏ/xanh, không tràn ô trắng, không lệch dọc, dấu tiếng
  Việt sắc; logo/badge/nền khóa còn nguyên; outro mascot Đạt ngay giây đầu.
- Crop so sánh 100%: `output/v3.4-qa/crop_compare_{headline,subtitle,face}_v33_vs_v34.png`
  (V3.3 trên / V3.4 dưới). Số liệu JSON: `output/v3.4-qa/v3.4-vs-v3.3-sharpness.json`.
- **CHỈ render Breaking** — Olivia duyệt bản test trước, roundup V3.4 CHƯA render.
- Spec đầy đủ: key `broadcast_frame_v3_4` trong `branding/brand.json`.

### 21.5 Mục mở (vẫn chờ Olivia — không tự quyết)

- Cúp vàng vs bạc-trắng (ribbon vẫn cúp vàng V3.2).
- Từ khóa xanh trong banner ("vô địch") — chờ chốt.
- Giọng vdc_2561 (vẫn chờ Olivia chọn sau khi nghe mẫu); phát âm Pleiku.
- Lịch đăng 12h/20h (outro) vs 11:00/19:30 (kế hoạch cũ) — chưa phê duyệt đổi lịch.
- Facebook chưa kết nối — chưa đăng, chưa tạo cron.

### §22 V3.5 — BGM + Gate kiểm duyệt + RSS mới (15/11/2026, TEST ONLY)

- **BGM:** 3 track Incompetech CC BY 4.0 trong `branding/audio/bgm/` (xem key `audio.bgm` trong
  brand.json — có đủ sha256, URL, loudness, BPM). Pixabay bị chặn trong môi trường này, không lách.
  Khi đăng phải ghi credit Kevin MacLeod trong caption. Bed V3.5: −24 LUFS, duck −31dB, swell −18dB
  (đo thật: ducking 6.9dB, swell +5.1dB, TP −3.59 dBTP, sync breaking 5/5). Mặc định sản xuất vẫn
  là bed tổng hợp V3.4 (`--bgm synth`); BGM chỉ khi gọi explicit `--bgm breaking|roundup|sport|auto`.
  Video test BGM: `output/videos/2026-11-15-breaking-v3.5-bgm-test/final.mp4` (remux video V3.4,
  chỉ thay audio). Roundup/sport chưa có video test.
- **Gate:** `scripts/moderation_gate.py` — 3 luồng (ĐỎ hold / XANH khẩn ≥85 / ROUNDUP 50–84),
  DRY-RUN, `--live` bị chặn cứng. Audit `data/moderation_audit.jsonl`, queue
  `data/verified_queue.json`, registry `data/published_registry.json`. Khớp từ khóa theo ranh giới từ
  Unicode (tránh "sân bay" trúng "bay", "ma túy" trúng "ma"). Test 15/11: 3 ĐỎ / 0 khẩn / 17 roundup
  / 181 chưa xác minh. **Lỗ hổng đã biết: `select_stories.py` chưa đọc gate** (cluster 16 Tô Lâm
  HOLD vẫn lọt vào select) — cần follow-up có duyệt mới sửa.
- **RSS:** thêm VTCNews (`vtcnews.vn/rss/tin-moi-nhat.rss`); Reuters (401) và AP (403) loại.
  HotScore giữ nguyên công thức V3.4. Prompt kịch bản: câu 10–15 từ + động từ mạnh. Phonetic:
  `Gia Lai → Dza Lai` (TTS only). Mẫu speed 106 chỉ để nghe đối đầu, chuẩn vẫn 102.
- **Không có:** TikTok cross-post, Telegram/Zalo preview, FB Pages/Trends realtime, giọng Bắc chuẩn.
  Người duyệt là Olivia (spec ghi "Admin (Đạt)" — chưa xác nhận). Lịch vẫn 11:00/19:30.
