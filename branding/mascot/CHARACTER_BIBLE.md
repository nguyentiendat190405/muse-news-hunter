# CHARACTER BIBLE — Đạt (người đưa tin NHỊP TIN 24H)

**BẢN NHÁP CHỜ OLIVIA DUYỆT** — chưa khóa Brand Kit V1.0.

**Đổi tên 16/11/2026 theo yêu cầu Olivia: nhân vật trước đây tên TÍN, nay tên Đạt. Hình ảnh robot trên màn hình giữ nguyên (đã dựng trong video V3.4); chỉ đổi tên gọi.**

## 1. Đạt là ai

Đạt là người đưa tin của NHỊP TIN 24H: nhanh, chuẩn xác, thân thiện.
Đạt là "người bạn đưa tin": chào mở đầu,
chỉ tiêu đề, giải thích nhanh, cầm bảng số liệu, chào kết thúc. Đạt không bao giờ
đọc tin thay giọng đọc chính và không bao giờ che hình sự kiện.

## 2. Tỷ lệ cố định (KHÔNG được đổi)

- Tổng chiều cao ~ 1,4× chiều rộng thân. Đầu hơi lớn: đầu chiếm ~45% chiều cao toàn thân.
- Đầu: hình tròn/bo tròn lớn, viền trắng dày, màn hình mặt tối màu navy #0B1736.
- Thân: hình tròn/oval trắng, nhỏ hơn đầu, có yếm navy trước ngực.
- Tay: nhỏ, trắng, 2 tay. Chân: ngắn, trắng phối navy/blue, giày trắng viền blue.
- Mắt: 2 hình oval dọc, phát sáng cyan #23D2DB, luôn là nguồn sáng duy nhất trên mặt.
- Miệng: nụ cười cong nhỏ cyan; chỉ đổi hình dạng theo biểu cảm (xem mục 4).

## 3. Màu (chỉ dùng mã này)

| Vùng | Màu |
|---|---|
| Thân, đầu viền, tay, chân | Trắng #FFFFFF |
| Màn hình mặt, yếm ngực, chi tiết tối | Navy #0B1736 |
| Điểm nhấn thân, viền yếm | Blue #168BFF |
| Mắt, miệng, biểu tượng sóng | Cyan #23D2DB |
| Chỉ dùng cho trạng thái TIN NÓNG | Đỏ #F42F45 (không sơn lên thân) |

## 4. Mặt và biểu cảm (10 biểu cảm chuẩn)

| File | Biểu cảm | Mắt / miệng / tay |
|---|---|---|
| `exp01_chao.png` | Chào | Mắt oval, cười, tay phải vẫy |
| `exp02_tin_nong.png` | Tin nóng | Mắt to tròn, miệng mở cười, tay chỉ về trước |
| `exp03_bat_ngo.png` | Bất ngờ | Mắt tròn lớn, miệng tròn nhỏ, 2 tay ôm má |
| `exp04_giai_thich.png` | Giải thích | Mắt bình thường, cười nhẹ, 1 ngón tay giơ lên |
| `exp05_suy_nghi.png` | Suy nghĩ | Mắt nhìn lên, tay chống cằm |
| `exp06_vui_ve.png` | Vui vẻ | Mắt cong hình cung, 2 tay giơ cao |
| `exp07_nghiem_tuc.png` | Nghiêm túc | Miệng thẳng, tay khoanh trước ngực |
| `exp08_chi_tieu_de.png` | Chỉ tiêu đề | Nhìn lên, tay phải chỉ lên trên |
| `exp09_bang_so_lieu.png` | Cầm bảng số liệu | 2 tay cầm bảng trắng trống trước thân |
| `exp10_ket_thuc.png` | Kết thúc | Vẫy tay chào, hơi cúi chào |

Biểu cảm chỉ đổi mắt/miệng/tay. Không đổi đầu, thân, màu, biểu tượng ngực.

## 5. Biểu tượng ngực — KHÔNG được đổi

Sóng tin tức cyan trên yếm navy: 3 vòng cung đối xứng + 1 chấm tròn ở giữa
(hình sóng phát thanh). Luôn ở giữa ngực, luôn màu cyan #23D2DB, không thay
bằng chữ, logo khác hay hình khác.

## 6. Ảnh tham chiếu (gốc, đã tách nền xanh lá thành PNG trong suốt)

- `reference/ref_front.png` — chính diện (chuẩn nhất, dùng khi cần 1 ảnh duy nhất)
- `reference/ref_left.png` — nghiêng trái 3/4
- `reference/ref_right.png` — nghiêng phải 3/4
- `reference/ref_half.png` — nửa thân (dùng khi khung hẹp)
- `reference/ref_full.png` — toàn thân, có khoảng trống xung quanh
- `contact_sheet.jpg` — bảng đối chiếu 15 ảnh (5 tham chiếu + 10 biểu cảm)

## 7. Quy tắc xuất hiện (bắt buộc)

1. Mascot chỉ xuất hiện khi có giá trị trình bày: intro/outro, giải thích,
   điểm nhấn số liệu. KHÔNG xuất hiện toàn video.
2. KHÔNG che hình sự kiện: chỉ đặt ở góc/vùng trống đã định trong template
   (`mascot_box` trong brand.json), không đè lên mặt người, chữ headline, nguồn tin.
3. Tối đa 1 lần xuất hiện mỗi đoạn (intro 1 lần, outro 1 lần).
4. Kích thước trong khung 1080×1920: cao 260–320px, không lớn hơn 1/3 chiều cao khung.
5. Không đặt mascot trong vùng Facebook che: lề phải ≥170px, đáy ≥300px.
6. Không thêm phụ kiện (mũ, kính, cờ...), không đổi màu, không bóp méo tỷ lệ.
7. Khi cần biểu cảm chưa có: dùng lại biểu cảm gần nhất, ghi rõ vào báo cáo —
   KHÔNG tự vẽ thêm, KHÔNG bịa là đã đủ.

## 8. Nhất quán (đánh giá 15/11/2026)

15/15 ảnh cùng nhân vật: đầu lớn, mặt tối, mắt cyan, thân trắng phối navy/blue,
sóng tin tức trên ngực. Xem `contact_sheet.jpg`.
Lưu ý nhỏ: `exp09_bang_so_lieu.png` — bảng số liệu che chân robot (đúng mục đích
của pose, không phải lỗi). Các ảnh nghiêng trái/phải có góc xoay nhẹ khác nhau
vì generate AI — chấp nhận được ở bản nháp, cần Olivia duyệt trước khi khóa.
