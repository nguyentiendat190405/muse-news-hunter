# Mascot animations — Đạt (spec)
BẢN NHÁP CHỜ OLIVIA DUYỆT.

- entrance: trượt từ dưới lên 0.5s (ffmpeg preset `motion.mascot_entrance` trong brand.json).
  Clip mẫu 1s: `mascot/animations/entrance_sample.mp4` (Đạt chao tay, nền navy).
- exit: trượt xuống + fade 0.4s: `overlay y=H-(t/0.4)*560, fade=t=out:st=0:d=0.4`.
- idle: nhấp nhẹ mắt cyan (không render clip — chỉ dùng frame tĩnh + hiệu ứng nhấp nháy mắt bằng drawbox khi cần).
- Không render clip dài cho mascot: chỉ dùng frame tĩnh trong video tin; entrance/exit tối đa 0.5s mỗi lần.
