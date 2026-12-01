#!/usr/bin/env python3
"""harvest_photos.py — MUSE NEWS HUNTER / NHỊP TIN 24H (V2 rebuild, 15/11/2026).

Thu thập ẢNH THẬT từ bài báo nguồn cho video V2. CẤM dùng AI sinh ảnh.
Chỉ dùng Python stdlib + requests + Pillow.

Cách dùng:
  # một bài:
  python3 harvest_photos.py --url URL --outdir DIR --prefix PREFIX --story STORY --source "Tên báo"
  # batch theo file jobs JSON:
  python3 harvest_photos.py --jobs jobs.json

jobs.json: [{"url":..., "outdir":..., "prefix":..., "story":..., "source":...}, ...]
Mỗi job tải tối đa --max (mặc định 6) ảnh ứng viên ≥600px vào outdir/raw/,
ghi kèm candidates.json (url ảnh, kích thước, lý do loại) để người kiểm
duyệt (vision-check) chọn ảnh dùng được.
"""
import argparse
import html
import json
import os
import re
import sys
from io import BytesIO
from urllib.parse import urljoin, urlparse

import requests
from PIL import Image

UA = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/*,*/*;q=0.8",
    "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7",
}

# Từ khóa trong URL ảnh → quảng cáo / icon / logo / avatar / tracking. Loại ngay.
BAD_SUBSTRINGS = [
    "logo", "icon", "avatar", "ads", "banner", "pixel", "tracking",
    "sprite", "favicon", "placeholder", "default", "no-image", "noimage",
    "qr", "share-", "social-", "button", "emoji", "gif",
]
BAD_DOMAINS = ["googlesyndication", "doubleclick", "facebook.com/tr",
               "google-analytics", "adsystem", "adnxs"]
GOOD_EXT = (".jpg", ".jpeg", ".png", ".webp")


def fetch_html(url, timeout=25):
    r = requests.get(url, headers=UA, timeout=timeout)
    r.raise_for_status()
    return r.text


def extract_img_urls(page_html, page_url):
    """Trích og:image + mọi <img src/data-src>, giữ thứ tự xuất hiện."""
    urls = []

    def add(u):
        if not u:
            return
        u = html.unescape(u).strip()
        if u.startswith("data:"):
            return
        u = urljoin(page_url, u)
        u = u.split("#")[0]
        if u not in urls:
            urls.append(u)

    for m in re.finditer(
            r'<meta[^>]+property=["\']og:image(?::secure_url)?["\'][^>]+content=["\']([^"\']+)["\']',
            page_html, re.I):
        add(m.group(1))
    for m in re.finditer(
            r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image(?::secure_url)?["\']',
            page_html, re.I):
        add(m.group(1))
    # Ưu tiên srcset: lấy URL có độ phân giải lớn nhất
    for m in re.finditer(r'<img[^>]+>', page_html, re.I):
        tag = m.group(0)
        srcset = re.search(r'srcset=["\']([^"\']+)["\']', tag, re.I)
        best = None
        if srcset:
            cands = []
            for part in srcset.group(1).split(","):
                p = part.strip().split()
                if not p:
                    continue
                w = 0
                if len(p) > 1 and p[1].endswith("w"):
                    try:
                        w = int(p[1][:-1])
                    except ValueError:
                        pass
                cands.append((w, p[0]))
            if cands:
                best = max(cands)[1]
        if best:
            add(best)
        for attr in ("data-src", "data-original", "data-lazy-src", "src"):
            sm = re.search(attr + r'=["\']([^"\']+)["\']', tag, re.I)
            if sm:
                add(sm.group(1))
                break
    return urls


def looks_like_ad_or_asset(u):
    low = u.lower()
    if any(b in low for b in BAD_SUBSTRINGS):
        return True
    if any(d in low for d in BAD_DOMAINS):
        return True
    path = urlparse(u).path.lower()
    if not path.endswith(GOOD_EXT):
        # URL ảnh CDN thường không có đuôi; chỉ loại khi rõ ràng là file khác
        if re.search(r"\.(svg|gif|ico|mp4|pdf)(\?|$)", path):
            return True
    return False


def download_image(url, timeout=30):
    r = requests.get(url, headers={**UA, "Referer": "https://www.google.com/"},
                     timeout=timeout, stream=True)
    r.raise_for_status()
    data = r.content
    if len(data) < 15_000:  # quá nhỏ → thumbnail/icon
        return None, len(data), "too small (<15KB)"
    try:
        im = Image.open(BytesIO(data))
        im.verify()
        im = Image.open(BytesIO(data))
        w, h = im.size
        fmt = (im.format or "").lower()
    except Exception as e:  # noqa: BLE001
        return None, len(data), f"not a readable image: {e}"
    if fmt not in ("jpeg", "png", "webp"):
        return None, len(data), f"unsupported format {fmt}"
    return (data, w, h, fmt), len(data), None


def harvest(url, outdir, prefix, story, source, max_imgs=6, min_width=600):
    rawdir = os.path.join(outdir, "raw")
    os.makedirs(rawdir, exist_ok=True)
    result = {"story": story, "article_url": url, "source_name": source,
              "status": "ok", "candidates": [], "saved": []}
    try:
        page_html = fetch_html(url)
    except requests.HTTPError as e:
        result["status"] = f"HTTP {e.response.status_code} — blocked/unreachable"
        return result
    except Exception as e:  # noqa: BLE001
        result["status"] = f"fetch failed: {e}"
        return result

    img_urls = extract_img_urls(page_html, url)
    seen = set()
    saved_n = 0
    for iu in img_urls:
        if saved_n >= max_imgs:
            break
        if iu in seen:
            continue
        seen.add(iu)
        cand = {"img_url": iu}
        if looks_like_ad_or_asset(iu):
            cand["rejected"] = "ad/icon/logo/asset pattern"
            result["candidates"].append(cand)
            continue
        try:
            got, size, err = download_image(iu)
        except requests.HTTPError as e:
            cand["rejected"] = f"HTTP {e.response.status_code}"
            result["candidates"].append(cand)
            continue
        except Exception as e:  # noqa: BLE001
            cand["rejected"] = f"download failed: {e}"
            result["candidates"].append(cand)
            continue
        if err:
            cand["rejected"] = err
            result["candidates"].append(cand)
            continue
        data, w, h, fmt = got
        cand.update({"width": w, "height": h, "bytes": size, "format": fmt})
        if w < min_width:
            cand["rejected"] = f"width {w}px < {min_width}px"
            result["candidates"].append(cand)
            continue
        ext = "jpg" if fmt == "jpeg" else fmt
        fname = f"{prefix}_{saved_n + 1}.{ext}"
        path = os.path.join(rawdir, fname)
        with open(path, "wb") as f:
            f.write(data)
        cand["saved_as"] = path
        result["saved"].append(cand)
        result["candidates"].append(cand)
        saved_n += 1
    if not result["saved"]:
        result["status"] = "no usable image >= 600px found"
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--url")
    ap.add_argument("--outdir")
    ap.add_argument("--prefix", default="photo")
    ap.add_argument("--story", default="")
    ap.add_argument("--source", default="")
    ap.add_argument("--jobs")
    ap.add_argument("--max", type=int, default=6)
    ap.add_argument("--min-width", type=int, default=600)
    args = ap.parse_args()

    jobs = []
    if args.jobs:
        with open(args.jobs, encoding="utf-8") as f:
            jobs = json.load(f)
    elif args.url and args.outdir:
        jobs = [{"url": args.url, "outdir": args.outdir, "prefix": args.prefix,
                 "story": args.story, "source": args.source}]
    else:
        ap.error("cần --jobs hoặc --url + --outdir")

    all_results = []
    for job in jobs:
        res = harvest(job["url"], job["outdir"], job.get("prefix", "photo"),
                      job.get("story", ""), job.get("source", ""),
                      max_imgs=args.max, min_width=args.min_width)
        all_results.append(res)
        print(f"[{res['story'] or job['url']}] {res['source_name']}: "
              f"{res['status']} — saved {len(res['saved'])}")
        for c in res["candidates"]:
            tag = c.get("saved_as", "REJECT: " + c.get("rejected", "?"))
            print(f"    {c.get('width', '?')}x{c.get('height', '?')}  {tag}")
            print(f"      {c['img_url'][:160]}")
        # ghi candidates.json vào thư mục raw của job
        rawdir = os.path.join(job["outdir"], "raw")
        os.makedirs(rawdir, exist_ok=True)
        with open(os.path.join(rawdir, "candidates.json"), "w",
                  encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)

    summary_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "harvest_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    print("Summary:", summary_path)


if __name__ == "__main__":
    main()
