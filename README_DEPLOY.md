# Triển khai Muse News Hunter v3.6.1

## Muse Web

Tải ZIP của repository lên [Muse Web](https://muse.ai/thread/new) và yêu cầu Muse đọc `SKILL.md` ở gốc gói. Muse cần quyền đọc/ghi tệp, chạy lệnh, truy cập nguồn tin và tạo nội dung. Với chức năng đăng Reels, kết nối Facebook trong Muse và chọn Page bạn quản trị. Với chạy định kỳ, giao Muse lịch chạy và quyền cần thiết. Dựng và duyệt bản đầu tiên trước khi giao Muse đăng thật.

Gói đặt Facebook ở trạng thái chưa kết nối. Điền ID Page đích theo kết quả từ Facebook connector và dùng quyền của tài khoản của bạn. ID Page trong tích hợp có thể khác ID xuất hiện trên link công khai. Chỉ lưu thông tin xác thực qua kết nối của Muse.

## Chạy các bước Python

Cần Python 3.12, FFmpeg/FFprobe, fontconfig và các gói trong `requirements.txt`. Các bước TTS và Facebook cần CLI tương ứng trong môi trường Hatch/Muse.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

mkdir -p ~/.fonts
cp branding/fonts/*.ttf ~/.fonts/
fc-cache -f

python scripts/daily_runner.py --stage all
```

Lệnh cuối thu thập RSS, gom nhóm và chấm điểm, đối chiếu danh sách nguồn, chạy báo cáo kiểm duyệt dry-run rồi chọn tin. Kết quả nằm trong `data/`. Bước chọn tin chưa dùng kết quả của cổng kiểm duyệt để loại tin HOLD, nên hãy kiểm tra báo cáo trước khi giao tin sang bước sản xuất. Việc có hai tên báo trong một nhóm chỉ là tín hiệu sơ bộ. Kiểm tra bài gốc để loại trường hợp cùng sao chép một nguồn.

### Dựng và xuất video

1. Chuẩn bị lời dẫn dựa theo [prompt kịch bản](prompts/news_script.md), duyệt nội dung và nguồn. `create_script.py` hỗ trợ cắt văn bản theo giới hạn từ.
2. Chuẩn bị cấu hình từng bản tin trong `build_v3_audio.py` và dữ liệu cho renderer theo `SKILL.md`. Các lượt dựng có sẵn chứa tham số của bản tin mẫu. Thay chúng bằng kịch bản, manifest và phân đoạn của bản tin mới trước khi chạy. Dùng `harvest_photos.py --help` để xem cách cấp URL và thư mục ảnh.
3. Dùng `build_v3_audio.py --video breaking` để tạo giọng đọc và phụ đề, sau đó `composite_v3_4.py --video breaking` để dựng. Dùng `--video roundup` cho bản tổng hợp.
4. Kiểm tra với `measure_sync.py` và `quality_check.py --video /duong-dan/final.mp4 --srt /duong-dan/subs.vi.srt`. Kiểm tra nguồn, khớp hình và nội dung trước khi duyệt.
5. Qua Muse, đăng MP4 và caption lên đúng Page đã kết nối. Đối chiếu kết quả trước khi thử lại nếu gặp timeout. `publish_facebook.py` kiểm tra điều kiện ban đầu và hiện chưa gọi đăng thật.

Mẫu dựng sản xuất là V3.4. V3.5 có nhạc nền thử nghiệm. V3.6 bổ sung báo cáo Page và soạn nháp phản hồi, các script này nhận ID Page qua `--page-id`. Xem thêm `SKILL.md` cho mẫu tài sản và thuật ngữ nội bộ của pipeline.
