# Muse News Hunter

**Muse News Hunter** là tool mã nguồn mở mình xây cho fanpage **NHỊP TIN 24H**. Mục tiêu là tự động hóa 100% quy trình vận hành một page tổng hợp tin tức bằng Muse AI, từ cào tin công khai và chọn sự kiện đến dựng video dọc có giọng đọc, phụ đề và đăng lên Facebook Reels.

👉 **[Theo dõi NHỊP TIN 24H trên Facebook](https://www.facebook.com/profile.php?id=61596744924631)**

## Dùng ngay trên Muse Web

1. Trên GitHub, chọn **Code → Download ZIP** để tải gói tool.
2. Mở [Muse Web](https://muse.ai/thread/new), tải ZIP lên và yêu cầu Muse đọc `SKILL.md` trong gói.
3. Cấp cho Muse quyền chạy tool, đọc và ghi tệp, truy cập nguồn tin, dùng TTS và render video. Kết nối Facebook trong Muse, chọn Page bạn quản trị và cấp quyền đăng bài nếu muốn Muse đăng Reels. Bật quyền chạy theo lịch nếu muốn giao Muse vận hành định kỳ.
4. Gửi lệnh bên dưới. Khi đã xem bản dựng thử và muốn bật đăng định kỳ, hãy giao Muse lịch đăng cùng tên hoặc ID của Page đích.

> Đọc SKILL.md trong gói Muse News Hunter. Thu thập tin mới, gộp các bài cùng sự kiện, đối chiếu ít nhất hai nguồn độc lập rồi dựng một bản tin Reels tiếng Việt. Gửi MP4, caption và link nguồn để tôi duyệt. Chỉ đăng lên Page tôi chỉ định sau khi tôi đồng ý.

## Tool làm được gì?

| Bước | Công việc |
| --- | --- |
| Thu thập | Lấy dữ liệu từ RSS của các báo, lưu vào SQLite, loại URL trùng và gom bài theo sự kiện. |
| Biên tập | Chấm điểm độ nóng, ghi danh sách nguồn để đối chiếu, phân luồng tin cần duyệt và chọn bản tin nóng hoặc bản tin tổng hợp. |
| Sản xuất | Hỗ trợ chuẩn bị kịch bản, thu ảnh minh họa, tạo giọng đọc và phụ đề, dựng MP4 dọc 1080 × 1920 với FFmpeg. |
| Xuất bản | Kiểm tra đầu ra, chuẩn bị video và caption để Muse đăng lên Facebook Reels qua kết nối Page. |

**Trạng thái v3.6.1.** Lệnh `daily_runner.py` chạy tới bước chọn tin. Muse điều phối những bước sản xuất còn lại. `publish_facebook.py` hiện là khung tích hợp. Việc đăng thật cần kết nối Facebook có quyền xuất bản và được Muse gọi trực tiếp. Báo cáo kiểm duyệt chạy ở chế độ dry-run. Kiểm tra lại nguồn độc lập và quyền dùng ảnh trước khi xuất bản.

Xem [hướng dẫn triển khai](README_DEPLOY.md) nếu bạn muốn chạy từng bước hoặc [tài liệu vận hành Muse](SKILL.md) để xem chi tiết về mẫu dựng.

## ⭐ Cho mình xin một sao

Nếu tool này có ích hoặc bạn muốn theo dõi các bản cập nhật, cho mình xin **một ⭐ Star** trên GitHub nha. Có lỗi hoặc ý tưởng cải tiến thì mở Issue giúp mình nhé!

## ☕ Donate – Cà phê

Ai muốn mời mình một ly cà phê để có thêm động lực làm tool thì quét mã MoMo bên dưới nha :v. Cảm ơn bạn đã ủng hộ!

<img src="docs/images/donate-momo.webp" width="310" alt="Mã QR MoMo mời tác giả Muse News Hunter một ly cà phê">

## Giấy phép

Mã nguồn của dự án dùng [MIT](LICENSE). Font Be Vietnam Pro dùng [SIL Open Font License 1.1](branding/fonts/OFL.txt). Ba bản nhạc nền của Kevin MacLeod dùng [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), xem [ghi công](branding/audio/bgm/CREDITS.md). Logo, nhận diện NHỊP TIN 24H và ảnh QR đi kèm để minh họa dự án và hỗ trợ quyên góp.
