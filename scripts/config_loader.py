"""Shared feed list (single source of truth for scripts)."""
FEEDS = {
    "VnExpress": "https://vnexpress.net/rss/tin-moi-nhat.rss",
    "TuoiTre": "https://tuoitre.vn/rss/tin-moi-nhat.rss",
    "DanTri": "https://dantri.com.vn/rss/home.rss",
    "ThanhNien": "https://thanhnien.vn/rss/home.rss",
    "VTV": "https://vtv.vn/rss/home.rss",  # fixed 15/11/2026: was /rss/trang-chu.rss (404); verified 200, 60 items
    "GoogleNewsVN": "https://news.google.com/rss?hl=vi&gl=VN&ceid=VN:vi",
    "VTCNews": "https://vtcnews.vn/rss/tin-moi-nhat.rss",  # added 15/11/2026 (V3.5): verified 200, 100 items; homepage RSS autodiscovery confirms this URL. NOTE: vtc.vn/rss/home.rss is NOT the news feed (serves corporate HTML, 0 items); the news site is vtcnews.vn.
}
# VietnamNet REMOVED 15/11/2026: https://vietnamnet.vn/rss/tin-moi-nhat.rss returns 404
# and the homepage carries no RSS autodiscovery link — no public RSS found. Re-add only if a
# working feed URL is verified.
# Reuters EXCLUDED 15/11/2026 (V3.5): https://www.reuters.com/rssFeed/topNews (and
# /worldNews, /businessNews, /news/rss) all return HTTP 401; feeds.reuters.com unreachable.
# Public Reuters RSS is no longer openly accessible — re-add only if a working feed is verified.
# AP EXCLUDED 15/11/2026 (V3.5): https://apnews.com/rss and /rss/top-news return HTTP 403
# (Cloudflare "Just a moment..." block); no public AP RSS accessible. Re-add only if verified.
