# News Hunter — MUSE NEWS HUNTER

Hệ thống săn tin nóng Việt Nam → 2 Facebook Reels/ngày (9:16, 1080×1920, 35–60s, tiếng Việt, Asia/Ho_Chi_Minh).

## CHUẨN SẢN XUẤT ĐÃ KHÓA — V3.4, 15/11/2026

Chuẩn này đã được Olivia duyệt trên video test Breaking V3.4 (45.60s, 1080×1920, 30fps, CRF 16).
Mọi video sản xuất sau này DÙNG ĐÚNG chuẩn này. Không tự ý đổi layout, asset, giọng, phụ đề hay nhịp sync.

- **Khung hình broadcast** (`branding/brand.json`, key `broadcast_frame_v3_4`): ảnh thật full-bleed
  tràn viền x0–1080 y305–1202; banner tiêu đề trắng khóa y1203–1443; pill phụ đề navy y1605–1709;
  thanh tiến trình phân đoạn y1724–1736; logo top-left, badge TIN NÓNG top-right; outro mascot Đạt
  xuất hiện ngay giây đầu, CTA "THEO DÕI NHỊP TIN 24H" + "12h00 & 20h00 mỗi ngày".
- **4 asset đã KHÓA** (`branding/brand.json`, key `locked_assets` — kèm sha256, ngày khóa, locked_by Olivia):
  `logo_lockup_official.png`, `badge_tin_nong_official.png`, `background_official.png`,
  `headline_banner_official.png`. KHÔNG vẽ lại / thay thế / sửa 4 asset này nếu Olivia không yêu cầu.
- **Ảnh 100% thật từ bài báo** (xem `real_photo_policy` trong brand.json): harvest og:image + `<img>`
  ≥600px, ghi tag nguồn "Ảnh: {SOURCE}" trong khung, KHÔNG ảnh AI, KHÔNG nhãn "ẢNH MINH HỌA".
  Nếu không có ảnh → infographic/data card, không bao giờ dùng ảnh minh họa.
- **Giọng đọc:** TTS `avocado_v2:vdc_2561` (Tender Cushion, nam trầm ấm), speed 102. CHỜ Olivia chốt cuối —
  hệ thống KHÔNG có giọng tiếng Việt/Bắc nào trong danh mục (1218 voice = 1203 Anh + 15 Pháp, 0 Việt),
  nên không được tự nhận đây là giọng "chuẩn VTV24". Dự phòng nếu Olivia không chọn: 3494 speed 102.
- **Phụ đề:** Pillow overlay (KHÔNG dùng libass — libass nén ngang chữ 0.656×, đã xác nhận bằng control),
  cue = NGUYÊN CÂU, 1 câu = 1 lần hiện, không tách câu giữa chừng, không nén ngang chữ; co cỡ chữ theo
  độ dài câu 60→56→52→48px (đo bằng Pillow getlength thật), không hạ dưới 48px; chữ 2× supersample +
  UnsharpMask; pill navy đặc 94%, vạch đỏ trái, chữ trắng toàn bộ.
- **Độ nét:** ảnh LANCZOS + UnsharpMask + JPEG q95, Ken Burns cap theo cover scale (≤1.15→1.07;
  ≤1.30→1.03; >1.30→1.00), nền 0 resize, encode H.264 CRF 16.
- **Đồng bộ:** khóa cứng mốc chuyển cảnh = audio_end + 0.25s; đo lại bằng `measure_sync.py`, yêu cầu
  9/9 mốc ≤100ms (breaking 5/5, roundup 4/4). Không đo bằng mắt/stills.
- **Nhạc nền:** bed News Beat tự tổng hợp ở −26dB, sidechain ducking thật ≥6dB; whoosh 0.2s mỗi lần
  chuyển tin; ident 0.9s sau narration.

## V3.5 — Nâng cấp 15/11/2026 (TEST ONLY — chuẩn sản xuất vẫn là V3.4)

Theo spec Olivia gửi 23:22 15/11 (tự gọi là "V3.0" nhưng là nâng cấp trên V3.4 → đặt tên V3.5).
Phần lớn mục chất lượng trong spec (hook 3s, câu ngắn, phiên âm, ảnh thật, Ken Burns, mascot outro)
ĐÃ CÓ trong V3.4 — V3.5 chỉ bổ sung phần thiếu. KHÔNG dựng lại video, KHÔNG đổi layout/asset/phụ đề/giọng.

- **Nhạc nền BGM 3 track — TEST, chưa phải chuẩn mới** (`branding/audio/bgm/`, key `audio.bgm`
  trong brand.json): `bgm_breaking_urgent.mp3` (Feral Chase — Kevin MacLeod, 66.98s, 134 BPM),
  `bgm_daily_roundup.mp3` (Deliberate Thought, 177.46s, 138 BPM — vượt target 105–115, nghe half-time
  ~69 BPM), `bgm_sport_epic.mp3` (Heroic Age, 97.46s, 129 BPM). **Nguồn thực tế là Incompetech,
  giấy phép CC BY 4.0 — BẮT BUỘC ghi credit trong caption khi đăng** ("Tên track — Kevin MacLeod
  (incompetech.com), CC BY 4.0"), KHÔNG phải Pixabay như spec: Pixabay bị chặn policy/Cloudflare
  trong môi trường này, không lách. Olivia quyết: giữ CC-BY + ghi credit, hoặc tải tay track Pixabay
  sau rồi thay file + cập nhật brand.json. `build_bed_v3.py` thêm `--bgm breaking|roundup|sport|auto`
  (mặc định `--bgm synth` = bed V3.4, fallback tự động nếu file BGM thiếu); ducking sidechaincompress
  −24 LUFS → −31dB dưới narration → swell −18dB ở chuyển cảnh/outro. Đo thật trên video test
  breaking: ducking 6.9dB, swell +5.1dB, speech −30.9dB, pause −19.4dB, true peak −3.59 dBTP
  (không clipping), sync breaking 5/5 PASS. Video test:
  `output/videos/2026-11-15-breaking-v3.5-bgm-test/final.mp4` (45.59s, remux video V3.4 nguyên vẹn,
  chỉ thay audio — roundup/sport chưa có video test, chỉ verify ở mức file).
- **Gate kiểm duyệt 3 luồng — DRY-RUN** (`scripts/moderation_gate.py`, key `moderation_gate` trong
  brand.json; stage `moderate` trong `daily_runner.py`, chạy sau verify, trước select): ĐỎ
  `HOLD_FOR_HUMAN_REVIEW` (chính trị VN / anti-slop — render draft, KHÔNG đăng, Olivia duyệt TRONG
  CHAT Muse, không Telegram/Zalo vì không có connector); XANH KHẨN `AUTO_PUBLISH_IMMEDIATE`
  (HotScore ≥85 + ≥1 báo lớn + không chạm chính trị VN — chỉ ghi log, KHÔNG đăng thật; `--live`
  luôn bị từ chối trong code); XANH ĐỊNH KỲ `SCHEDULED_ROUNDUP` (50–84đ → `data/verified_queue.json`).
  Mọi quyết định ghi `data/moderation_audit.jsonl`; dedup bằng `data/published_registry.json`
  (không làm lại event đã đăng trong 24h). Test trên dữ liệu thật 15/11 (201 cluster): 3 ĐỎ
  (Tô Lâm–Hun Sen + 2 tin Thủ tướng), 0 xanh khẩn (cao nhất 82.8 < 85), 17 roundup, 181 chưa xác minh
  bị loại. Review packet: `data/reports/moderation_review_2026-11-15.md`.
  **⚠️ LỖ HỔNG ĐÃ BIẾT (chưa sửa): `select_stories.py` CHƯA đọc gate** — test 15/11 cluster 16
  (Tô Lâm, HOLD) vẫn bị chọn vào Video 2 Roundup. Cần follow-up (có duyệt mới sửa): select đọc
  `verified_queue.json` / loại event HOLD trước khi chạy thật.
- **RSS mới:** thêm VTCNews (`https://vtcnews.vn/rss/tin-moi-nhat.rss`, verify 200, 100 items; nay 7
  nguồn; collect thử 445 bài, 0 lỗi). Reuters LOẠI (rssFeed/* toàn 401), AP LOẠI (403 Cloudflare,
  không có RSS công khai). VTC qua `vtc.vn/rss/home.rss` là HTML corporate, không phải feed.
- **Retention:** `prompts/news_script.md` bổ sung quy tắc câu 10–15 từ + động từ mạnh; `phonetic.py`
  thêm `Gia Lai → Dza Lai` (TTS only, test 13/13); mẫu giọng speed 106
  (`output/voice-samples/vdc_2561__speed106_hook.mp3`, 3.62s, hook U23) — MẪU THỬ, speed chuẩn vẫn 102.
- **HotScore GIỮ NGUYÊN** 0.25V+0.20E+0.20F+0.15C+0.10R+0.10T (E cố định 50). Công thức +30/+30/+40
  trong spec không áp dụng được vì thiếu dữ liệu FB/Trends thật.
- **KHÔNG làm được (ghi rõ, không giả vờ có):** cross-post TikTok (không có connector), preview qua
  Telegram/Zalo (không có connector — duyệt trong chat Muse), quét Facebook Pages + Google Trends
  realtime (không có nguồn dữ liệu thật — không bịa số tương tác), giọng Nam trầm miền Bắc chuẩn
  (hệ thống 0 giọng Việt; thực tế chỉ có vdc_2561 nam trầm ấm đang dùng hoặc 3494). "Admin (Đạt)"
  trong spec → người duyệt là **Olivia** (chưa xác nhận có Đạt). Lịch đăng vẫn 11:00/19:30 —
  "12h/20h" trong spec trùng text outro, CHƯA duyệt đổi lịch.

## V3.6 — Page Growth 16/11/2026 (hệ thống phát triển Page — chuẩn video vẫn là V3.4)

Theo chỉ đạo của Olivia 01:44 16/11: tập trung xây Page mới NHỊP TIN 24H — cào data, phân tích Page
để tăng trưởng nhanh mà bền, xây hệ thống rep comment, lâu lâu đăng bài thu hút theo cách VTV24 và
Theanh28 xây kênh. KHÔNG tự đăng, KHÔNG tự gửi reply, KHÔNG tạo cron khi chưa có duyệt của Olivia.

- **Page:** NHỊP TIN 24H, page_id `<PAGE_ID>`, profile_id `61596744924631`,
  https://www.facebook.com/profile.php?id=61596744924631, hạng mục Trang web tin tức và truyền thông.
  Tạo 01:13 16/11/2026. Tài khoản Facebook Nguyễn Đạt đã nối (facebook-cli `me` OK, `pages list` OK).
  Page "AI comics" đã xóa theo yêu cầu Olivia (đang trong 30 ngày chờ của Facebook, còn ~29 ngày,
  khôi phục được bằng "Kích hoạt") — KHÔNG đụng tới nữa. Trang cá nhân Nguyễn Đạt TUYỆT ĐỐI KHÔNG đụng.
- **Baseline thật 16/11/2026 (LAST_28D):** 0 follower, 0 views, 0 engagement, 0 profile visits,
  0 follower mới, 0 bài đăng công khai — Page mới nên số 0 là đúng. Snapshot:
  `data/page_insights_baseline_2026-11-16.json`. Script theo dõi tuần:
  `scripts/collect_page_insights.py` (mỗi lần chạy append 1 dòng vào
  `data/page_insights_weekly.jsonl` kèm timestamp +07:00; đã chạy thử 01:47 16/11, 1 dòng, khớp baseline).
  Lưu ý kỹ thuật: API trả `value: null` cho mọi metric nhưng `rendered_text` là "0" — snapshot lưu cả
  hai để đối chiếu. Tỉ lệ hoàn thành video KHÔNG đo được qua facebook-cli — xem trong Meta Business Suite.
- **Playbook tăng trưởng:** `GROWTH_PLAYBOOK.md` (V1.0, 16/11/2026, chờ Olivia duyệt) — nghiên cứu
  công khai VTV24 + Theanh28 Entertainment (có link nguồn từng nhận định; 7 chỗ đánh dấu [SUY LUẬN]
  vì không có live browser để đọc trực tiếp feed 2 Page). Copy được: Reel ngắn ~60s 1 tin = 1 video dọc,
  caption ngắn 1 câu tin + 1 câu hỏi mở, bắt trend trong ngày (chỉ trend có tin thật đã xác minh),
  chuyện người thật cảm xúc 1 slot/tuần, kêu gọi khán giả gửi tin + nhận diện nhất quán. KHÔNG copy
  được: quy mô đội ngũ (~200 người Theanh28), độ phủ sẵn có (VTV24 ~10M, Theanh28 13M + 7 Page vệ tinh),
  seeding bằng tài khoản ảo (CẤM tuyệt đối). Giai đoạn 0–1K → 1K–10K → 10K+; KPI tuần: follower mới,
  reach/view Reel, engagement rate (tham chiếu fanpage báo chí 1–3%), lưu/chia sẻ, comment thật/Reel.
  KHÔNG làm: mua follow, clickbait sai sự thật, đăng tin chưa xác minh, spam.
- **Hệ thống rep comment — CHỈ SOẠN NHÁP, KHÔNG TỰ GỬI** (`scripts/engagement_replies.py`):
  đọc comment mới trên post của Page (`pages posts list` → `post comments read`), phân 6 loại
  (câu hỏi / khen / chê-góp ý / spam-quảng cáo / nhạy cảm-chính trị / ngoài lề), soạn reply nháp theo
  giọng NHỊP TIN 24H (ngắn, ấm, đúng sự thật, không bịa tin; câu hỏi thì hẹn kiểm chứng 2 nguồn).
  Spam → đề xuất ẩn/bỏ qua (không soạn reply); nhạy cảm-chính trị → HOLD cho Olivia tự xử.
  Hàng đợi `data/engagement_queue.json` + audit `data/engagement_audit.jsonl`. Script CHỈ chứa lệnh đọc,
  không có lệnh write nào của facebook-cli (unit test 8/8 kiểm tra điều này). Auto-send chỉ bật khi
  Olivia duyệt riêng từng nhóm an toàn — hiện tại KHÔNG bật. Test: chạy thật 16/11 → 0 bài, 0 comment
  (đúng vì Page chưa có bài đăng); test mẫu 6 comment tự viết → phân loại đúng 6/6, 4 reply nháp,
  1 HOLD, 1 đề xuất ẩn (dữ liệu mẫu, ghi rõ trong file + audit, không phải comment thật). Đường đọc
  comment thật (`post comments read`) chưa được kiểm chứng trên dữ liệu thật — chạy lại khi Page có
  comment đầu tiên.
- **Inbox tin nhắn Page — KHÔNG đọc được qua facebook-cli** (không có lệnh inbox/conversations;
  đã grep toàn bộ connector docs). Tin nhắn riêng của Page phải rep tay trong Meta Business Suite.
  Messenger connector CHỈ làm việc với tài khoản Messenger CÁ NHÂN — KHÔNG dùng cho Page.
- **Content thu hút — 5 bài NHÁP, chưa đăng** (`output/growth-posts/`, template
  `templates/engagement_post.md`): 2 poll (giờ xem tin, chủ đề tin), 1 hậu trường kiểm chứng 2 nguồn,
  1 tin nóng dạng câu hỏi (U23 phút 48 Pleiku — sự kiện thật đã kiểm chứng, khớp video V3.4),
  1 bài kêu gọi theo dõi. Giờ gợi ý 15:30 (cách đều 2 Reel ≥4h; giờ 10:30/18:30 cũ đã sửa vì chỉ cách
  Reel 30 phút — vi phạm quy tắc giãn cách, xem §9 playbook).
- **Bộ kéo follower đầu tiên — 3 file NHÁP thêm ngày 16/11 (Olivia duyệt rồi mới dùng):**
  `output/growth-posts/06-bai-ghim-chao-san.md` (bài ghim chào sân — đăng sau khi Page có 3–5 bài,
  rồi ghim lên đầu Page), `07-quang-ba-youtube.md` (bình luận ghim + bài cộng đồng kéo khán giả từ
  2 kênh YouTube Truyện Ma ~89 sub / Tâm Thức ~52 sub sang Page — OLIVIA TỰ ĐĂNG, Muse không đụng
  tài khoản YouTube), `08-ke-hoach-100-follower-dau-tien.md` (kế hoạch 100 follower thật đầu tiên
  trong 2 tuần: tuần 1 kéo từ người đã biết, tuần 2 mở rộng nhóm + collab; đo cuối mỗi tuần bằng
  `collect_page_insights.py`). KHÔNG mua follower, KHÔNG farm thiết bị (Meta cấm — xem ghi chú
  16/11 trong MEMORY.md: farm làm sập engagement rate và cắt kiếm tiền CMP).
- **Tần suất đăng — QUYẾT ĐỊNH CỦA MUSE theo ủy quyền của Olivia (16/11/2026):** tối đa
  **3 bài/ngày = 2 Reels (11:00 + 19:30) + tối đa 1 bài tương tác (15:30), bài tương tác chỉ 3–4
  ngày/tuần** → tối đa 17–18 bài/tuần. Giãn cách ≥3h giữa các bài (thực tế 4–4,5h), không đăng 2 bài
  cùng lúc, không đăng lại nội dung giống hệt, không engagement bait, tối đa 3 hashtag, không gắn link
  ngoài, không lên lịch trước quá 3 ngày khi Page còn mới. Giai đoạn 1 (0–1K): giữ đúng nhịp này, đều
  mỗi ngày là ưu tiên số 1. Giai đoạn 2 (1K–10K): giữ 2 Reels/ngày, bài tương tác lên 5 ngày/tuần nếu
  engagement rate giữ được. Giai đoạn 3 (10K+, tăng nhanh): chỉ thêm Reel thứ 3 khi có tin nóng thật
  ≥85đ (gate V3.5), trần tuyệt đối 4 bài/ngày. Nếu reach/bài giảm 2 tuần liên tiếp → cắt bài tương tác
  xuống 2 ngày/tuần trước, không cắt Reels. Căn cứ: Meta không công bố mức phạt theo tần suất; giới hạn
  cứng là 25 bài/ngày/Page và 30 Reels API/24h; hướng dẫn của Meta: bắt đầu vài Reels/tuần, tăng tới
  2–3 Reels/ngày; rủi ro spam thật là đăng 5–6+ bài/ngày dồn trong 1 khung giờ, đăng lại nội dung giống
  hệt, engagement bait. Xem chi tiết + lộ trình kiếm tiền trong `GROWTH_PLAYBOOK.md` §8.
  (Lịch 11:00/19:30 là lịch đã duyệt — không đổi sang 12h/20h khi chưa có duyệt của Olivia.)
- **Avatar/cover Page — ĐÃ LÊN PAGE (Olivia tự tạo, KHÔNG phải file brand kit):** avatar là logo
  tròn xanh dương chữ "N" trắng + vệt đỏ, chữ "NHỊP TIN 24H" với huy hiệu đỏ "24H"; cover là
  banner studio tin tức xanh/đỏ "NHỊP TIN 24H", "TIN NHANH • DỄ HIỂU • CẬP NHẬT LIÊN TỤC", tag
  "XÃ HỘI • GIẢI TRÍ • XU HƯỚNG • CÔNG NGHỆ", quả địa cầu số, huy hiệu "LIVE"/"BREAKING". Cả hai đã
  có trên Page (kiểm tra 02:26 16/11). File avatar/cover trong `branding/` (mascot Đạt) KHÔNG được
  dùng — brand kit vẫn chưa duyệt, Olivia dùng thiết kế riêng của cô.
- **Đổi tên nhân vật TÍN → Đạt (16/11/2026, theo yêu cầu Olivia):** Olivia dùng tên Đạt ở Việt Nam, Olivia quốc tế. Nhân vật/linh vật trước đây tên TÍN nay tên Đạt trong toàn bộ skill: brand.json, brand_guidelines, CHARACTER_BIBLE, growth-posts, engagement_replies.py, bio/mô tả Page. Hình ảnh robot trên màn hình giữ nguyên (đã dựng trong video V3.4); chỉ đổi tên gọi. Báo cáo cũ (output/v3*.md, storyboard) giữ tên TÍN vì là hồ sơ lịch sử. Video V3.4 không có chữ TÍN trong lời thoại/phụ đề nên không cần dựng lại.
- **Bio + mô tả đã lưu (02:26 16/11, đã verify sau khi lưu):** bio ngắn "Cập nhật tin nóng Việt Nam
  nhanh chóng, chính xác mỗi ngày. Mọi tin kiểm chứng từ 2 nguồn chính thống. 🎥 2 video/ngày:
  11:00 & 19:30."; mô tả dài "NHỊP TIN 24H — Cập nhật tin nóng Việt Nam nhanh chóng, chính xác
  mỗi ngày. Mọi tin đều được kiểm chứng từ ít nhất 2 nguồn chính thống trước khi đăng. 🎥 2 video
  tin tức mỗi ngày lúc 11:00 và 19:30, do Đạt đưa tin. Có tin hay, gửi cho
  Page nhé!".
- **Username CHƯA đặt được (02:26 16/11):** "NhipTin24H" đã có người dùng; "NhipTin24HVn" bị chặn
  vì Page quá mới (0 follower) — Facebook báo "Bạn chưa thể chọn tên người dùng", đã thử tên ngẫu
  nhiên để xác nhận đây là lỗi đủ điều kiện, không phải tên bị lấy. Page vẫn dùng link
  facebook.com/profile.php?id=61596744924631. Thử lại sau khi Page có follower + hoạt động một thời
  gian (Facebook không công bố mốc cụ thể). Nút hành động đã là "Gửi tin nhắn" từ trước; hạng mục
  "Trang web tin tức và truyền thông" đúng, giữ nguyên.

## Trạng thái (16/11/2026)

- MVP Phase 2+3: skill + scripts + thu thập/chấm điểm/kiểm chứng + video mẫu V1→V3.4 đã dựng và QA.
- Facebook ĐÃ kết nối (tài khoản quản trị viên của Page, `facebook-cli me` OK từ 01:37 16/11) + Page NHỊP TIN 24H
  đã tạo (page_id <PAGE_ID>). Bản nháp video V3.4 Breaking U23 đã lên Page
  (draft_id <DRAFT_ID>, state draft — CHƯA đăng công khai, chờ Olivia duyệt).
- KHÔNG bật xuất bản tự động khi chưa có phê duyệt của Olivia. KHÔNG tự tạo cron trong skill này.
- Không bịa tin/số liệu: thiếu tín hiệu thì ghi rõ, không bịa lượt xem/tìm kiếm/tương tác.
- Lịch đăng đã duyệt: Video 1 lúc 11:00, Video 2 lúc 19:30 (xem `config.json`). Dòng "12h00 & 20h00 mỗi
  ngày" chỉ là text trong outro — CHƯA duyệt đổi lịch, không tự đổi.

## Pipeline (V3.4)

1. `collect_news.py` — RSS (VnExpress, Tuổi Trẻ, Dân Trí, Thanh Niên, VTV, Google News VN) → SQLite
   `data/news.db`, dedup theo URL, gom cluster theo tiêu đề/thực thể. Parser RSS dùng
   `xml.etree.ElementTree` chuẩn (feedparser không có, pip bị PEP 668 chặn — không cài thêm).
   VietnamNet đã gỡ (404, homepage không có RSS); VTV dùng `https://vtv.vn/rss/home.rss`.
2. `cluster_news.py` — gom bài cùng sự kiện thành cluster (xem giới hạn: cluster có thể tách 1 sự kiện
   thành 3–4 cluster — kiểm tra tay trước khi chọn).
3. `score_news.py` — HotScore = 0.25V + 0.20E + 0.20F + 0.15C + 0.10R + 0.10T, thang 0–100.
   Thiếu tín hiệu → ghi rõ, hạ độ tin cậy, không bịa số. Engagement chưa có nguồn dữ liệu → cố định 50
   và ghi rõ, không bịa.
4. `verify_news.py` — hồ sơ chứng cứ: breaking cần ≥2 nguồn độc lập, lưu URL + thời gian kiểm tra.
   Tin chưa xác minh KHÔNG sang sản xuất.
4b. `moderation_gate.py` — V3.5 GATE (dry-run): đọc `clusters` đã verify trong
   `data/news.db`, phân 3 luồng — ĐỎ `HOLD_FOR_HUMAN_REVIEW` (chính trị VN /
   anti-slop, chờ Olivia duyệt trong chat), XANH KHẨN `AUTO_PUBLISH_IMMEDIATE`
   (≥85đ + báo lớn + từ khóa khẩn cấp — CHỈ ghi log, không đăng thật),
   XANH ĐỊNH KỲ `SCHEDULED_ROUNDUP` (50–84đ → `data/verified_queue.json`).
   Dedup 24h qua `data/published_registry.json`; mọi quyết định ghi
   `data/moderation_audit.jsonl`. `--live` luôn bị từ chối cho tới khi Olivia
   duyệt auto-publish + Facebook kết nối.
5. `select_stories.py` — Video 1 Breaking = điểm cao nhất đã kiểm chứng; Video 2 Roundup = 3–5 tin khác,
   đa chủ đề, không trùng Video 1, không lặp tin đã đăng.
6. `create_script.py` — kịch bản tiếng Việt theo cấu trúc chuẩn (xem `prompts/news_script.md`), áp dụng
   từ điển phiên âm `phonetic.py` cho TTS (Pleiku→"Pờ-lây-cu" — CHƯA chốt tuyệt đối, Olivia nghe đối đầu;
   Qatar→"Ca-ta"; tỷ số 1-1→"một đều", 3-0→"ba không", 2-1→"hai một", 1-0→"một không"). Phụ đề/headline
   giữ chính tả chuẩn, chỉ phiên âm trong input TTS. Đạth thời lượng theo giọng đọc thật (kiểm tra bằng
   duration mp3 TTS thật; >59s thì cắt chữ, KHÔNG tăng tốc quá 105).
7. `build_v3_audio.py` — TTS từng cụm (phrase) bằng voice vdc_2561 speed 102, trim lặng đầu/cuối bằng
   silencedetect, chèn ngắt thật: 0.3s sau tiêu đề tin, 0.2s giữa mệnh đề, 0.25s giữa các block; whoosh
   0.2s mỗi lần chuyển tin; ident 0.9s cuối. Cần word-timing từ `scripts/_vendor/build_subs.py` (bản
   vendor của `~/workspace/youtube/tam-thuc-an-nhien/build_subs.py`, chỉ lấy phần definitions —
   xem header file đó). Tổng (narration + ident) phải ≤59s.
8. `harvest_photos.py` — tải ảnh thật từ bài báo nguồn (og:image + `<img>` ≥600px), lưu manifest kèm
   URL + nguồn từng ảnh. Ảnh gốc từ báo bị chặn thì không thu lại được bản lớn hơn — không lách.
9. `composite_v3_4.py` — renderer chuẩn V3.4 (xem mục CHUẨN SẢN XUẤT ĐÃ KHÓA ở trên): asset khóa,
   banner tiêu đề khóa (đo vùng trắng thật, chữ navy tối đa 2 dòng, từ khóa xanh #168BFF, cách vạch
   đỏ/xanh ≥19px), Pillow overlay phụ đề nguyên câu, Ken Burns cap theo cover scale, encode CRF 16,
   1080×1920 30fps, ≤59s. Render từng segment TUẦN TỰ (song song từng bị OOM-kill; RAM trống ~700MB).
10. `quality_check.py` — QA: file tồn tại, phát được, đúng kích thước/tỷ lệ, thời lượng hợp lệ, có âm
    thanh, không đoạn đen bất thường (lưu ý: nền navy tối có thể khiến blackdetect báo nhầm — kiểm tra
    bằng mắt trước khi kết luận), không im lặng dài, phụ đề trong khung, lời đọc khớp hình, nội dung khớp
    nguồn đã xác minh, tài nguyên có quyền sử dụng, không trùng video đã xuất bản. Không đạt → không đăng.
11. `measure_sync.py` — đo lệch chuyển cảnh bằng timestamp thật (audio_end vs thời điểm đổi headline),
    yêu cầu 9/9 mốc ≤100ms. Chạy sau mỗi lần render.
12. `publish_facebook.py` — phương thức đã xác nhận (chưa kết nối): `pages posts create` với 1 file MP4
    = Reel; `pages drafts create` để lưu nháp. KHÔNG thử đăng khi chưa có quyền/Page.
13. `collect_metrics.py` — lưu views/reach/reaction/comment/share khi API có dữ liệu thật; không tự tạo
    số liệu.
14. `daily_runner.py` — chạy các stage collect → cluster → score → verify → moderate (V3.5 gate, dry-run) → select theo lệnh
    (`--stage collect|score|moderate|select|all`). Các bước build video (audio → ảnh → composite → QA → publish)
    chạy theo từng lệnh riêng (xem README_DEPLOY.md). Cron do Olivia tạo sau khi duyệt.

## Quy tắc biên tập

- Tiếng Việt tự nhiên, câu ngắn, tên/số/thời gian chính xác theo nguồn.
- Phân biệt dữ kiện vs nhận định. Không thêm phát ngôn giả, không tạo trích dẫn không có nguồn, không
  cường điệu sai bản chất, không CTA dài.
- Tin rủi ro cao (thiên tai, sức khỏe, cáo buộc cá nhân, bạo lực, chính trị nhạy cảm) kiểm chứng kỹ hơn
  và chuyển duyệt khi cần.
- Nếu ngày đó không đủ nội dung đáng tin cậy: không bịa tin, không đăng nội dung kém chất lượng để đạt
  chỉ tiêu.
- Badge TIN NÓNG đỏ bóng chỉ dùng cho tin nóng/breaking; tin thường trong roundup giữ nhãn chữ như cũ.
- Ribbon sự kiện: gradient tối + chỉ chữ, không cúp — cúp vàng chỉ dùng cho tin thể thao/giải đấu
  (cúp mẫu là bạc-trắng chân vàng; V3.4 đang dùng cúp vàng đặc — chờ Olivia chốt màu cúp).

## Lịch sử ngắn (để khỏi đọc nhầm bản cũ)

- V1 (15/11 sáng): ảnh AI minh họa, chia đều thời gian, voice 3494 speed 90 — đã bỏ.
- V2 (15/11 trưa): ảnh thật + khung 3 tầng + audio-first lock — đã thay bằng V3.
- V3 (15/11 chiều): giọng vdc_2561 speed 102, phụ đề 64px, sync lock audio_end + 0.25s — đã thay bằng V3.1–V3.4.
- V3.1: layout broadcast theo ảnh mẫu (ảnh full-bleed, banner trắng). V3.2: nhãn + phụ đề 60px.
  V3.3: phụ đề nguyên câu (Pillow overlay, bỏ libass) + khóa 3 asset. V3.4: độ nét + khóa banner tiêu đề.
- V3.5 (15/11 tối): BGM 3 track Incompetech CC BY 4.0 (test) + gate kiểm duyệt 3 luồng (dry-run) +
  RSS VTC News. V3.6 (16/11): hệ thống phát triển Page — baseline insights 0, playbook tăng trưởng,
  rep comment (chỉ soạn nháp), 5 bài nháp thu hút. Chuẩn video sản xuất vẫn V3.4.
- Các file `composite_v2.py`, `composite_v3.py`, `composite_v3_1.py`, `composite_v3_2.py`,
  `composite_v3_3.py`, `build_v2_audio.py`, `make_video.py` giữ lại làm tham chiếu lịch sử —
  KHÔNG dùng để sản xuất. Sản xuất chỉ dùng `composite_v3_4.py` + `build_v3_audio.py`.

## Cấu trúc

```text
news-hunter/
├── SKILL.md
├── README_DEPLOY.md
├── GROWTH_PLAYBOOK.md (V1.0, 16/11/2026 — chiến lược tăng trưởng Page)
├── config.json
├── scripts/ (collect_news, cluster_news, score_news, verify_news, select_stories,
│   create_script, phonetic, build_v3_audio, build_bed_v3, harvest_photos,
│   composite_v3_4, measure_sync, quality_check, publish_facebook,
│   collect_metrics, daily_runner, moderation_gate, collect_page_insights,
│   engagement_replies (+ test_engagement_replies), _vendor/build_subs.py)
├── prompts/ (fact_check.md, news_script.md, visual_director.md, quality_check.md)
├── templates/ (breaking_news.json, daily_roundup.json, engagement_post.md)
├── branding/ (brand.json, brand_guidelines.md, logo_lockup_official.png,
│   badge_tin_nong_official.png, background_official.png,
│   headline_banner_official.png, fonts/, mascot/, templates/, audio/bgm/, ...)
├── data/ (news.db, state.json, reports/, page_insights_baseline_2026-11-16.json,
│   page_insights_weekly.jsonl, engagement_queue.json, engagement_audit.jsonl)
├── output/ (scripts/, assets/, videos/, growth-posts/ — 5 bài nháp, chưa đăng)
├── reference/ (video mẫu V3.4 + still mẫu)
└── logs/
```

## Vận hành

- Thu thập mỗi 30 phút (khi cron được duyệt).
- Báo cáo hằng ngày trong chat theo mẫu MUSE NEWS HUNTER — DAILY REPORT (xem prompt gốc, Phần XIII).
- Mỗi video có ID duy nhất; lưu ngày, suất đăng, event ID, script hash, video hash, Facebook video ID,
  trạng thái, số lần thử đăng. Kiểm tra trạng thái trước khi retry — không đăng trùng vì timeout.
