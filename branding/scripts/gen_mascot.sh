#!/bin/bash
# Generate remaining Đạt mascot images SEQUENTIALLY, one at a time.
# Base character block is identical in every prompt for consistency.
BASE_CHAR="Đạt, a small friendly news robot mascot, 2D/3D modern style: slightly oversized round white head with a dark navy face screen, two glowing cyan oval eyes and a small cyan smile, white rounded body with navy blue and bright blue accents, a small cyan news-wave emblem on its chest, small white arms, cute and trustworthy"
GREEN="standing on a pure solid green screen background, flat green background, no shadows, no text, no watermark"
B=~/workspace/custom-skills/news-hunter/branding/mascot

gen() { # $1=outdir $2=target_name $3=prompt
  local dir="$1" name="$2" prompt="$3"
  echo "=== GEN $name ==="
  /opt/hatch/bin/media-generation --media-subagent-output-type image --orientation square \
    --output-dir "$dir" --conversation-json "[{\"text\": \"$prompt\"}]" 2>&1 | tail -n 2
  # newest webp in dir -> target
  local newest
  newest=$(ls -t "$dir"/*.webp 2>/dev/null | head -n 1)
  if [ -n "$newest" ]; then mv "$newest" "$dir/$name.webp"; echo "SAVED $dir/$name.webp"; else echo "FAILED $name"; fi
  sleep 2
}

gen "$B/reference" ref_left   "$BASE_CHAR, three-quarter view turned to its left, full body, $GREEN"
gen "$B/reference" ref_right  "$BASE_CHAR, three-quarter view turned to its right, full body, $GREEN"
gen "$B/reference" ref_half   "$BASE_CHAR, front view, half body close-up from waist up, head and chest large in frame, $GREEN"
gen "$B/reference" ref_full   "$BASE_CHAR, front view, full body with space around, standing straight, arms at sides, $GREEN"

gen "$B/expressions" exp01_chao        "$BASE_CHAR, waving hello with right hand raised, friendly smile, full body, $GREEN"
gen "$B/expressions" exp02_tin_nong    "$BASE_CHAR, excited breaking-news pose, wide glowing cyan eyes, open smile, one arm pointing forward urgently, full body, $GREEN"
gen "$B/expressions" exp03_bat_ngo     "$BASE_CHAR, surprised expression, wide round glowing cyan eyes, small round open mouth, both hands on cheeks, full body, $GREEN"
gen "$B/expressions" exp04_giai_thich  "$BASE_CHAR, explaining pose, one hand raised with index finger up, head tilted slightly, calm smile, full body, $GREEN"
gen "$B/expressions" exp05_suy_nghi    "$BASE_CHAR, thinking pose, one hand on chin, eyes looking up to the side, thoughtful, full body, $GREEN"
gen "$B/expressions" exp06_vui_ve      "$BASE_CHAR, very happy laughing, both arms raised up in joy, eyes curved like happy arcs, full body, $GREEN"
gen "$B/expressions" exp07_nghiem_tuc  "$BASE_CHAR, serious expression, straight flat cyan mouth line, arms crossed, upright posture, full body, $GREEN"
gen "$B/expressions" exp08_chi_tieu_de "$BASE_CHAR, pointing up with right arm toward the top of the frame as if pointing at a headline, looking up, full body, $GREEN"
gen "$B/expressions" exp09_bang_so_lieu "$BASE_CHAR, holding a large blank white rectangular data board with both hands in front of its body, board empty white, full body, $GREEN"
gen "$B/expressions" exp10_ket_thuc    "$BASE_CHAR, waving goodbye with right hand, gentle smile, slight bow, full body, $GREEN"
echo "=== ALL DONE ==="
ls -lh "$B/reference" "$B/expressions"
