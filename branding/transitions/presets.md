# Chuyển cảnh — NHỊP TIN 24H (ffmpeg xfade presets)
BẢN NHÁP CHỜ OLIVIA DUYỆT — xem brand.json > transitions.presets.

| Tên | Lệnh xfade | Dùng khi |
|---|---|---|
| cut | (không hiệu ứng) | Mặc định cho tin nhanh, Breaking |
| fade | xfade=transition=fade:duration=0.3 | Chuyển nhẹ giữa các phần |
| slide_left | xfade=transition=slideleft:duration=0.4 | Chuyển card/tin trong Roundup |
| wipe_right | xfade=transition=wiperight:duration=0.4 | Chuyển sang phần giải thích |
| circle_open | xfade=transition=circleopen:duration=0.5 | Mở đầu Outro |

Ví dụ nối 2 clip: `ffmpeg -i a.mp4 -i b.mp4 -filter_complex "xfade=transition=slideleft:duration=0.4:offset=9.6" out.mp4`
(offset = độ dài clip A − duration. Tất cả preset ≤0.5s, không làm chậm nhịp tin.)
