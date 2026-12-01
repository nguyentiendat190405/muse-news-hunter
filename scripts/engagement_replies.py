#!/usr/bin/env python3
"""engagement_replies.py — HE THONG REP COMMENT (CHI SOAN NHAP, KHONG TU GUI).

Thuoc du an MUSE NEWS HUNTER / Page NHIP TIN 24H.

CHE DO MAC DINH: CHI SOAN NHAP DE OLIVIA DUYET TRONG CHAT.
  - Script chi DOC comment (facebook-cli `pages posts list` + `post comments read`).
  - Moi comment duoc phan loai + soan san 1 cau tra loi nhap theo giong NHIP TIN 24H
    (ngan, am, dung su that, khong bia tin, khong tranh cai chinh tri).
  - Hang doi luu vao `data/engagement_queue.json` (trang thai `pending_review`);
    moi lan chay ghi 1 dong vao `data/engagement_audit.jsonl`.
  - KHONG GOI BAT KY LENH WRITE NAO cua facebook-cli (`pages comments reply`,
    `pages comments hide`, `pages comments delete` deu KHONG co trong file nay).
  - Auto-send CHI BAT khi Olivia duyet RIENG tung nhom an toan (vi du chi nhom
    cam on/khen) — hien tai KHONG BAT, va khong co code gui that de bat nham.
  - Spam/quang cao -> KHONG soan reply, de xuat an/bo qua (Olivia duyet moi an).
  - Nhay cam/chinh tri -> KHONG soan reply tu dong, chuyen HOLD de Olivia tu xu.

PHAN LOAI (6 nhom, uu tien theo thu tu):
  1. spam_quang_cao       — link/quang cao/vay tien/ca cuoc/kiem tien...
  2. nhay_cam_chinh_tri   — chinh tri VN, lanh tho, thu tuc/chui the, kich dong
  3. cau_hoi              — co "?" hoac tu hoi (tai sao, khi nao, co phai...)
  4. che_gop_y            — che bai, bao sai, gop y sua (sai, nham, cau view...)
  5. khen                 — khen, cam on, ung ho, theo doi
  6. ngoai_le             — con lai (khong thuoc 5 nhom tren)

LUU Y:
  - Khop tu khoa theo RANH GIOI TU (regex unicode word-boundary), khong substring,
    va bo dau tieng Viet khi khop de giam false negative ("cam on" ~ "cảm ơn").
  - Reply nhap cho cau hoi KHONG bia cau tra loi: neu cau hoi can so lieu/nguon,
    nhap se hen kiem chung 2 nguon roi cap nhat sau (dung quy tac skill).
  - Chi dung cho Page NHIP TIN 24H. Trang ca nhan Nguyen Dat TUYET DOI KHONG dung.
    Page "AI comics" da xoa — KHONG dung.
  - Khong tu tao cron. Khong dang bai. Khong gui tin nhan.

Usage:
  python3 scripts/engagement_replies.py [--page-id ID] [--limit N]
      [--sample FILE]   # che do TEST: phan loai comment MAU trong FILE (JSON),
                        # KHONG ghi vao queue that, chi ghi audit dong source=sample
                        # + in bang ket qua ra stdout. FILE mau phai ghi ro la
                        # du lieu mau, khong phai comment that.
  python3 scripts/test_engagement_replies.py   # unit test 6 comment mau (1 moi loai)
"""
import argparse
import json
import re
import subprocess
import sys
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
QUEUE_FILE = DATA / "engagement_queue.json"
AUDIT_FILE = DATA / "engagement_audit.jsonl"
VN_TZ = timezone(timedelta(hours=7))

FB_CLI = "/opt/hatch/bin/facebook-cli"

CATEGORIES = [
    "spam_quang_cao",
    "nhay_cam_chinh_tri",
    "cau_hoi",
    "che_gop_y",
    "khen",
    "ngoai_le",
]

# ---------------------------------------------------------------------------
# Chuan hoa tieng Viet: bo dau + ve chu thuong de khop tu khoa on dinh.
# ---------------------------------------------------------------------------
def _strip_accents(text: str) -> str:
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    text = text.replace("đ", "d").replace("Đ", "D")
    return text.lower()


def _word_re(phrase: str) -> "re.Pattern":
    """Regex khop dung cum tu theo ranh gioi tu (khong substring)."""
    words = _strip_accents(phrase).split()
    pattern = r"\b" + r"\s+".join(re.escape(w) for w in words) + r"\b"
    return re.compile(pattern)


def _any_match(text_norm: str, phrases) -> str | None:
    for phrase in phrases:
        if _word_re(phrase).search(text_norm):
            return phrase
    return None


# ---------------------------------------------------------------------------
# Tu khoa phan loai (tieng Viet co dau — tu dong bo dau khi khop).
# ---------------------------------------------------------------------------
SPAM_PHRASES = [
    "http", "https", "www.", ".com", ".vn", ".net",
    "inbox", "ib ngay", "ib em", "ib chi", "ib anh", "nhan tin",
    "zalo", "telegram",
    "cho vay", "vay tien", "vay nhanh", "lai suat", "giai ngan",
    "kiem tien", "kiem tien online", "thu nhap", "dau tu sinh loi",
    "ca cuoc", "casino", "nha cai", "nap tien", "keo bong",
    "khuyen mai", "giam gia", "mua hang", "ban hang", "shopee",
    "tang qua", "mien phi 100%", "nhan qua",
    "tang follow", "tang like", "hack follow",
    "soi cau", "lo de", "danh de",
]

POLITICAL_PHRASES = [
    "dang cong san", "bo chinh tri", "tong bi thu", "chu tich nuoc",
    "thu tuong", "chinh phu", "quoc hoi", "bo truong",
    "phan dong", "chong pha", "lat do", "bieu tinh",
    "nhan quyen", "tu do ngon luan", "dan chu",
    "tham nhung", "quan chuc", "che do",
    "trung quoc", "bien dong", "truong sa", "hoang sa",
    "to lam", "hun sen",
    "dm", "dcm", "vcl", "dit me", "dmm", "ccmm",
]

QUESTION_PHRASES = [
    "tai sao", "vi sao", "sao lai", "la sao", "the nao", "nhu the nao",
    "khi nao", "bao gio", "o dau", "o mo", "bao nhieu", "ai la",
    "co phai", "co dung", "co that", "that khong", "that ko",
    "cho hoi", "cho minh hoi", "ad oi", "admin oi",
    "lam sao", "sao khong", "sao k", "sao vay",
]

CRITICISM_PHRASES = [
    "sai su that", "khong dung", "khong chinh xac", "bia dat", "bia tin",
    "tin gia", "fake news", "fake",
    "nham", "la cai", "cau view", "giat tit", "tua de",
    "kem", "do", "te", "khong hay", "phan cam",
    "thieu", "chua du", "cham", "can sua", "gop y", "nen sua",
    "sai chinh ta", "viet sai",
]

PRAISE_PHRASES = [
    "tuyet voi", "tuyet", "xuat sac", "rat hay", "hay qua", "hay lam",
    "chuan", "chuan qua", "dung roi", "dung lam",
    "cam on", "cam on nhieu", "thanks", "thank you",
    "ung ho", "theo doi", "thich", "yeu", "yeu thich",
    "nhanh", "kip thoi", "huu ich", "bo ich",
    "tot", "tot qua", "dinh", "dinh qua",
]

EMOJI_PRAISE = ["❤️", "💙", "👍", "👏", "🥰", "😍", "🔥", "💯"]


# ---------------------------------------------------------------------------
# Phan loai + soan reply nhap.
# ---------------------------------------------------------------------------
def classify_comment(text: str) -> tuple[str, str]:
    """Tra ve (category, ly_do_khop). Thu tu uu tien: spam > chinh tri >
    cau hoi > che/gop y > khen > ngoai le."""
    if not text or not text.strip():
        return "ngoai_le", "comment rong"
    norm = _strip_accents(text)
    hit = _any_match(norm, SPAM_PHRASES)
    if hit:
        return "spam_quang_cao", f"khop tu khoa spam: '{hit}'"
    if "?" in text:
        # "?" di kem tu khoa chinh tri van la chinh tri (uu tien tren).
        hit = _any_match(norm, POLITICAL_PHRASES)
        if hit:
            return "nhay_cam_chinh_tri", f"khop tu khoa nhay cam: '{hit}'"
        return "cau_hoi", "co dau '?'"
    hit = _any_match(norm, POLITICAL_PHRASES)
    if hit:
        return "nhay_cam_chinh_tri", f"khop tu khoa nhay cam: '{hit}'"
    hit = _any_match(norm, QUESTION_PHRASES)
    if hit:
        return "cau_hoi", f"khop tu hoi: '{hit}'"
    hit = _any_match(norm, CRITICISM_PHRASES)
    if hit:
        return "che_gop_y", f"khop tu che/gop y: '{hit}'"
    if any(e in text for e in EMOJI_PRAISE):
        return "khen", "co emoji khen/ung ho"
    hit = _any_match(norm, PRAISE_PHRASES)
    if hit:
        return "khen", f"khop tu khen: '{hit}'"
    return "ngoai_le", "khong khop nhom nao"


# Gio NHIP TIN 24H: ngan, am, dung su that, khong bia tin, khong tranh cai.
# Lich da duyet: Reels 11:00 + 19:30 — chi nhac lich nay, khong tu doi.
def draft_reply(category: str, author: str = "") -> str | None:
    """Reply nhap theo loai. Tra ve None khi KHONG duoc soan reply tu dong."""
    name = f" {author}" if author else ""
    if category == "cau_hoi":
        return (
            f"Cảm ơn bạn{name} đã hỏi ạ. Nhịp Tin 24H sẽ kiểm chứng lại với "
            "nguồn chính thống (ít nhất 2 nguồn) rồi cập nhật trong phần bình "
            "luận / bản tin sau nhé. Bạn nhớ đón xem lúc 11:00 và 19:30 ạ."
        )
    if category == "khen":
        return (
            f"Cảm ơn bạn{name} đã ủng hộ Nhịp Tin 24H ạ! Đạt sẽ tiếp tục cập "
            "nhật tin nhanh, chuẩn nguồn mỗi ngày lúc 11:00 và 19:30. 💙"
        )
    if category == "che_gop_y":
        return (
            f"Cảm ơn bạn{name} đã góp ý ạ. Nhịp Tin 24H ghi nhận và sẽ kiểm tra "
            "lại nguồn, nội dung để sửa nếu có sai sót. Mong bạn tiếp tục theo "
            "dõi và góp ý giúp Đạt nhé."
        )
    if category == "ngoai_le":
        return (
            "Cảm ơn bạn đã ghé Nhịp Tin 24H ạ! Bạn có thể đón bản tin lúc "
            "11:00 và 19:30 mỗi ngày để cập nhật tin mới nhất nhé."
        )
    # spam_quang_cao + nhay_cam_chinh_tri: KHONG soan reply tu dong.
    return None


def action_for(category: str) -> tuple[str, str]:
    """(hanh_dong_de_xuat, trang_thai_queue) — tat ca deu CHO OLIVIA DUYET."""
    if category == "spam_quang_cao":
        return "suggested_hide_or_ignore", "pending_review"
    if category == "nhay_cam_chinh_tri":
        return "HOLD_FOR_OLIVIA", "hold_olivia"
    return "reply_draft", "pending_review"


# ---------------------------------------------------------------------------
# Doc comment that qua facebook-cli (CHI DOC — khong co lenh write nao o day).
# ---------------------------------------------------------------------------
def _run_cli(args: list[str]) -> dict:
    proc = subprocess.run(
        [FB_CLI, *args], capture_output=True, text=True, timeout=120
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"facebook-cli {' '.join(args)} exit {proc.returncode}: "
            f"{(proc.stderr or proc.stdout).strip()[:500]}"
        )
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"facebook-cli tra ve khong phai JSON: {exc}")


def list_page_posts(page_id: str, limit: int = 10) -> list[dict]:
    """Doc danh sach bai da dang cua Page (khong gom ban nhap)."""
    posts: list[dict] = []
    cursor = None
    while True:
        args = [
            "pages", "posts", "list", "--page-id", page_id,
            "--time-range", "LAST_28D", "--limit", str(limit),
        ]
        if cursor:
            args += ["--cursor", cursor]
        data = _run_cli(args)
        posts.extend(data.get("results") or [])
        cursor = data.get("cursor")
        if not cursor:
            break
    return posts


def read_post_comments(post_id: str, limit: int = 20) -> list[dict]:
    """Doc comment cua 1 bai, phan trang theo paging.cursors.after."""
    comments: list[dict] = []
    after = None
    while True:
        args = ["post", "comments", "read", "--post-id", post_id,
                "--limit", str(limit)]
        if after:
            args += ["--after", after]
        data = _run_cli(args)
        items = data.get("comments") or data.get("results") or data.get("data") or []
        comments.extend(items)
        paging = data.get("paging") or {}
        cursors = paging.get("cursors") or {}
        after = cursors.get("after")
        if not after:
            break
    return comments


def _post_object_id(post: dict) -> str | None:
    for key in ("object_id", "post_id", "id", "fbid"):
        if post.get(key):
            return str(post[key])
    return None


# ---------------------------------------------------------------------------
# Hang doi + audit.
# ---------------------------------------------------------------------------
def load_queue(page_id: str = "") -> dict:
    if QUEUE_FILE.exists():
        try:
            return json.loads(QUEUE_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {"page_id": page_id, "updated_at": "", "items": []}
    return {"page_id": page_id, "updated_at": "", "items": []}


def save_queue(queue: dict) -> None:
    queue["updated_at"] = datetime.now(VN_TZ).isoformat(timespec="seconds")
    QUEUE_FILE.write_text(
        json.dumps(queue, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def append_audit(entry: dict) -> None:
    entry["run_at"] = datetime.now(VN_TZ).isoformat(timespec="seconds")
    with AUDIT_FILE.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def process_comments(
    comments: list[dict], post_id: str
) -> tuple[list[dict], dict[str, int]]:
    """Phan loai + soan nhap cho 1 loat comment. Tra ve (items, counts)."""
    items: list[dict] = []
    counts = {c: 0 for c in CATEGORIES}
    for c in comments:
        text = (c.get("message") or c.get("text") or c.get("body") or "").strip()
        author = (
            c.get("author_name") or c.get("from", {}).get("name")
            if isinstance(c.get("from"), dict) else ""
        ) or c.get("author") or ""
        comment_id = str(c.get("id") or c.get("comment_id") or "")
        category, reason = classify_comment(text)
        counts[category] += 1
        action, status = action_for(category)
        items.append({
            "comment_id": comment_id,
            "post_id": post_id,
            "author": author,
            "text": text,
            "category": category,
            "classify_reason": reason,
            "reply_draft": draft_reply(category, author),
            "suggested_action": action,
            "status": status,
        })
    return items, counts


def merge_into_queue(queue: dict, new_items: list[dict]) -> int:
    """Gop item moi vao queue theo comment_id (khong tao trung).
    Item da co giu nguyen trang thai duyet cua Olivia, chi cap nhat noi dung."""
    by_id = {it.get("comment_id"): it for it in queue.get("items", [])}
    added = 0
    now = datetime.now(VN_TZ).isoformat(timespec="seconds")
    for item in new_items:
        cid = item.get("comment_id")
        if cid and cid in by_id:
            old = by_id[cid]
            old.update({k: v for k, v in item.items()
                        if k not in ("status", "reply_draft")})
            old["last_seen"] = now
        else:
            item["created_at"] = now
            item["last_seen"] = now
            queue.setdefault("items", []).append(item)
            added += 1
    return added


# ---------------------------------------------------------------------------
# Main.
# ---------------------------------------------------------------------------
def run_live(page_id: str, limit: int) -> int:
    print(f"[live] Page NHIP TIN 24H ({page_id}) — chi doc, khong gui reply.")
    posts = list_page_posts(page_id, limit=10)
    print(f"[live] Doc duoc {len(posts)} bai dang (LAST_28D).")
    all_items: list[dict] = []
    total_counts = {c: 0 for c in CATEGORIES}
    comments_read = 0
    for post in posts:
        post_id = _post_object_id(post)
        if not post_id:
            continue
        comments = read_post_comments(post_id, limit=limit)
        comments_read += len(comments)
        items, counts = process_comments(comments, post_id)
        all_items.extend(items)
        for k, v in counts.items():
            total_counts[k] += v
    queue = load_queue(page_id)
    added = merge_into_queue(queue, all_items)
    save_queue(queue)
    drafts = sum(1 for it in all_items if it["reply_draft"])
    holds = sum(1 for it in all_items if it["status"] == "hold_olivia")
    hides = sum(1 for it in all_items
                if it["suggested_action"] == "suggested_hide_or_ignore")
    append_audit({
        "source": "live",
        "page_id": page_id,
        "posts_read": len(posts),
        "comments_read": comments_read,
        "counts_by_category": total_counts,
        "drafts_created": drafts,
        "holds": holds,
        "suggested_hides": hides,
        "queue_items_total": len(queue.get("items", [])),
        "queue_items_added": added,
        "note": "Chi soan nhap de Olivia duyet trong chat. KHONG gui reply nao.",
    })
    print(f"[live] Comment doc duoc: {comments_read}")
    print(f"[live] Phan loai: {total_counts}")
    print(f"[live] Reply nhap: {drafts} | HOLD Olivia: {holds} | "
          f"De xuat an/bo qua: {hides} | Queue tong: {len(queue.get('items', []))}")
    if comments_read == 0:
        print("[live] 0 comment — DUNG vi Page hien chua co bai dang "
              "(chi co 1 ban nhap video V3.4 chua dang).")
    return 0


def run_sample(sample_path: Path) -> int:
    """Che do TEST: phan loai comment MAU. KHONG ghi vao queue that."""
    raw = json.loads(sample_path.read_text(encoding="utf-8"))
    samples = raw.get("samples", []) if isinstance(raw, dict) else raw
    print(f"[sample] {sample_path.name}: {len(samples)} comment MAU — "
          "DU LIEU MAU, KHONG PHAI COMMENT THAT tren Page.")
    items, counts = process_comments(
        [{"id": s.get("id", ""), "message": s.get("text", ""),
          "author_name": s.get("author", "")} for s in samples],
        post_id="SAMPLE_POST",
    )
    for s, it in zip(samples, items):
        expected = s.get("expected_category", "")
        mark = "OK " if expected == it["category"] else "SAI"
        print(f"  [{mark}] mau {s.get('id')}: "
              f"du kien={expected} | thuc te={it['category']} "
              f"({it['classify_reason']})")
        print(f"        text: {s.get('text', '')!r}")
        print(f"        reply nhap: {it['reply_draft']!r} | "
              f"action: {it['suggested_action']} | status: {it['status']}")
    append_audit({
        "source": "sample",
        "page_id": "",
        "posts_read": 0,
        "comments_read": len(samples),
        "counts_by_category": counts,
        "drafts_created": sum(1 for it in items if it["reply_draft"]),
        "holds": sum(1 for it in items if it["status"] == "hold_olivia"),
        "suggested_hides": sum(
            1 for it in items
            if it["suggested_action"] == "suggested_hide_or_ignore"),
        "queue_items_total": len(load_queue().get("items", [])),
        "queue_items_added": 0,
        "note": "TEST tren du lieu MAU tu viet — KHONG phai comment that, "
                "KHONG ghi vao queue.",
    })
    print(f"[sample] Phan loai: {counts}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="NHIP TIN 24H — soan nhap reply comment (KHONG tu gui).")
    parser.add_argument("--page-id")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--sample", type=Path, default=None,
                        help="File JSON comment MAU de test phan loai.")
    args = parser.parse_args(argv)
    if args.sample:
        return run_sample(args.sample)
    if not args.page_id:
        parser.error("--page-id is required unless --sample is used")
    return run_live(args.page_id, args.limit)


if __name__ == "__main__":
    sys.exit(main())
