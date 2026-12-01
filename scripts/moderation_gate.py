#!/usr/bin/env python3
"""moderation_gate.py — V3.5 MODERATION & ROUTING GATE (DRY-RUN ONLY).

Chay sau `verify_news.py`, truoc `select_stories.py` trong `daily_runner.py`
(stage `moderate`). Doc NGUON THUC TE NHAT: bang `clusters` + `articles` trong
`data/news.db` — co `verified` do `verify_news.py` ghi (>=2 nguon doc lap),
`hot_score` do `score_news.py` ghi (cong thuc V3.4 KHONG DOI, E co dinh 50),
va `sources` JSON. KHONG doc `selection.json` (no la ket qua cua select, chay
SAU gate). KHONG goi bat ky API dang bai nao.

3 LUONG (lane):
  HOLD_FOR_HUMAN_REVIEW   (DO)  — tin da xac minh cham tu khoa chinh tri VN
      hoac anti-slop. KHONG dang. Xuat tom tat nguon ra
      `data/reports/moderation_review_<date>.md` de Olivia duyet TRONG CHAT
      Muse (khong Telegram/Zalo — khong co connector).
  AUTO_PUBLISH_IMMEDIATE   (XANH KHAN) — chi GHI LOG quyet dinh (dry-run).
      Dieu kien DU: HotScore >=85 + >=1 bao lon chinh thong hoac >=2 nguon
      xac thuc + KHONG cham tu khoa chinh tri VN + co tu khoa khan cap.
  SCHEDULED_ROUNDUP        (XANH DINH KY) — HotScore 50-84 da xac minh (va
      ca >=85 khong co tu khoa khan cap) -> luu `data/verified_queue.json`.

LUONG PHU (de bang phan loai day du, khong phai 3 luong chinh):
  SKIPPED_UNVERIFIED      — chua xac minh (<2 nguon doc lap): loai khoi san
      xuat theo quy tac skill ("Tin chua xac minh KHONG sang san xuat").
      Co chi thi chinh tri/slop van duoc ghi vao audit de nhin thay, nhung
      KHONG day len HOLD (da bi loai tu dau vao).
  SKIPPED_ALREADY_PUBLISHED — da xuat ban trong 24h (theo registry).
  SKIPPED_LOW_SCORE       — da xac minh nhung HotScore <50.

QUY TAC CHONG:
  * Thu tu uu tien: da dang 24h > chua xac minh > DO (chinh tri/slop) >
    XANH KHAN > ROUNDUP. Chinh tri thang khan cap: tin DO khong bao gio
    tu dong dang du diem cao.
  * DRY-RUN MAC DINH: khong co che do dang that. Co `--live` chi de chan:
    goi no se tu choi (exit 2) vi auto-publish chua duoc Olivia duyet va
    Facebook chua ket noi.
  * Dedup 24h: doc `data/published_registry.json` (tao moi neu chua co) +
    `data/state.json:published_event_ids` truoc khi xep luong.
  * Moi quyet dinh ghi `data/moderation_audit.jsonl` (1 dong JSON/event).
    Chay lai cung ngay: cac dong cu cung event_id + cung ngay duoc thay
    the, khong ghi trung.
  * Khop tu khoa theo RANH GIOI TU (regex unicode word-boundary), khong
    substring: "truong sa" khong duoc khop "diem truong sau vu chay",
    "bay" khong duoc khop "san bay", "ma" khong duoc khop "ma tuy".
    Chu thich: "quoc hoi" van co false positive My ("Bo truong My de xuat
    quoc hoi cap...") — chi anh huong co chi thi, khong doi luong vi
    cluster do chua xac minh; can hep lai theo ngu canh VN neu ve sau
    thay nhieu.

Usage:
  python3 scripts/moderation_gate.py [--db PATH] [--date YYYY-MM-DD]
      [--dry-run] [--live]   # --live LUON BI TU CHOI (xem tren)
"""
import argparse, json, re, sys, unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
VN_TZ = timezone(timedelta(hours=7))

# --- Nguong (V3.5, khoa cung) ---
URGENT_MIN_SCORE = 85.0
ROUNDUP_MIN_SCORE = 50.0
PUBLISHED_DEDUP_HOURS = 24

# --- Tu khoa CHINH TRI VN -> DO (khop tieu de cluster + tieu de/mo ta bai) ---
# Chi lanh dao cap cao Dang/Nha nuoc + chu de nhay cam VN. CO TINH LOAI TRU
# "chu tich UBND", "chu tich huyen/xa" (chinh quyen dia phuong, tin thuong).
POLITICAL_KEYWORDS = [
    # Chuc danh cap cao Dang / Nha nuoc
    "tổng bí thư", "chủ tịch nước", "thủ tướng", "chủ tịch quốc hội",
    "phó thủ tướng", "bộ chính trị", "ban bí thư", "trung ương đảng",
    "đại hội đảng", "đảng cộng sản việt nam",
    # Ten lanh dao duong nhiem (de nhan dien; chi dung de gan co DO)
    "tô lâm", "phạm minh chính", "lương cường", "trần thanh mẫn",
    "hun sen",  # doi tac chinh tri trong tin VN-Campuchia (vd. hoi kien 15/11)
    # Hanh dong / chu de nhay cam VN
    "hội kiến", "tiếp kiến", "quốc hội",
    "biển đông", "trường sa", "hoàng sa",
    "biểu tình", "dự thảo luật", "an ninh quốc gia", "quốc phòng",
    "tôn giáo", "nhân quyền", "đa đảng",
]

# --- Tu khoa ANTI-SLOP -> DO (noi dung hoang duong / giat gan phi thuc te) ---
# Chi cu tu ngan gon (2+ tu) de tranh false positive kieu "san bay", "ma tuy".
SLOP_KEYWORDS = [
    "biết bay", "đĩa bay", "sinh vật lạ", "người ngoài hành tinh",
    "tận thế", "ngày tận thế", "ufo", "quái vật", "ma quỷ", "hồn ma",
    "ngoại cảm", "tiên tri", "xác ướp", "bí ẩn", "không thể tin",
    "giật gân", "người khổng lồ", "rồng lửa", "phép màu",
]

# --- Tu khoa KHAN CAP -> XANH KHAN (chi co tac dung khi diem >=85) ---
URGENT_KEYWORDS = [
    "án mạng", "cháy lớn", "cháy", "bão", "lũ lụt", "lũ quét",
    "động đất", "sóng thần", "chiến tranh", "giá vàng", "giá xăng",
    "vô địch", "đăng quang",
]
# "bo truong chien tranh" la chuc danh My (Bo truong Chien tranh), khong phai
# su kien chien tranh -> loai "chien tranh" khoi urgent khi di cung cum nay.
URGENT_EXCLUSIONS = ["bộ trưởng chiến tranh"]

# --- Bao lon chinh thong (key da chuan hoa khong dau, khong khoang) ---
MAJOR_PRESS_KEYS = {
    "vnexpress", "tuoitre", "thanhnien", "dantri", "vtv", "vtc",
    "ttxvn", "reuters", "ap", "vietnamnet", "tienphong", "laodong",
    "baochinhphu", "nhandan",
}
# GoogleNewsVN la aggregator (tap hop bai cua bao khac), KHONG tinh la mot
# bao lon doc lap — chi tinh cac bao co ten trong MAJOR_PRESS_KEYS.
AGGREGATOR_KEYS = {"googlenewsvn", "googlenews"}


def norm_key(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s)


def norm_text(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    s = s.lower()
    return re.sub(r"\s+", " ", s).strip()


def word_hit(text, kw):
    return re.search(r"(?<![\w])" + re.escape(kw) + r"(?![\w])", text) is not None


def find_hits(text, keywords):
    return [k for k in keywords if word_hit(text, k)]


def urgent_hits(text):
    hits = find_hits(text, URGENT_KEYWORDS)
    if any(ex in text for ex in URGENT_EXCLUSIONS):
        hits = [h for h in hits if h != "chiến tranh"]
    # Thang/thua cua tuyen VN: chi tinh khi kem ten doi tuyen.
    if ("u23" in text or "đội tuyển việt nam" in text
            or "tuyển việt nam" in text):
        if word_hit(text, "thắng") and "thắng" not in hits:
            hits.append("thắng (U23/tuyển VN)")
        if word_hit(text, "thua") and "thua" not in hits:
            hits.append("thua (U23/tuyển VN)")
    return hits


def load_registry():
    reg_path = DATA / "published_registry.json"
    if reg_path.exists():
        try:
            reg = json.loads(reg_path.read_text(encoding="utf-8"))
            if isinstance(reg, dict) and isinstance(reg.get("events"), list):
                return reg
        except Exception:
            pass
    return {"events": [], "note": "created by moderation_gate.py V3.5; "
            "no News Hunter videos published yet (Facebook not connected)"}


def save_registry(reg):
    reg["updated_at"] = datetime.now(VN_TZ).isoformat(timespec="seconds")
    (DATA / "published_registry.json").write_text(
        json.dumps(reg, ensure_ascii=False, indent=1), encoding="utf-8")


def load_state_published():
    state_path = DATA / "state.json"
    if state_path.exists():
        try:
            return set(str(x) for x in
                       json.loads(state_path.read_text(encoding="utf-8"))
                       .get("published_event_ids", []))
        except Exception:
            return set()
    return set()


def main():
    ap = argparse.ArgumentParser(
        description="V3.5 moderation gate (DRY-RUN ONLY).")
    ap.add_argument("--db", default=str(DATA / "news.db"))
    ap.add_argument("--date", default=datetime.now(VN_TZ).strftime("%Y-%m-%d"),
                    help="Ngay chay (YYYY-MM-DD); dung lam nhan audit/queue/"
                         "report. DB hien la collection theo ngay nen khong "
                         "loc cluster theo ngay (last_seen dinh dang khong "
                         "dong nhat).")
    ap.add_argument("--dry-run", action="store_true", default=True,
                    help="Mac dinh bat: chi ghi log, khong dang that.")
    ap.add_argument("--live", action="store_true",
                    help="BI TU CHOI: auto-publish chua duoc Olivia duyet "
                         "va Facebook chua ket noi.")
    args = ap.parse_args()
    if args.live:
        print("BLOCKED: --live refused. Auto-publish chua duoc Olivia duyet "
              "va Facebook chua ket noi. Gate chi chay dry-run "
              "(ghi log quyet dinh, khong dang that).", file=sys.stderr)
        return 2
    run_date = args.date
    now = datetime.now(VN_TZ)
    decided_at = now.isoformat(timespec="seconds")

    import sqlite3
    con = sqlite3.connect(args.db)
    clusters = con.execute(
        "SELECT id, key_title, hot_score, verified, sources FROM clusters "
        "ORDER BY hot_score DESC").fetchall()

    registry = load_registry()
    reg_by_id = {}
    for ev in registry.get("events", []):
        reg_by_id[str(ev.get("event_id"))] = ev
    state_published = load_state_published()
    cutoff = now - timedelta(hours=PUBLISHED_DEDUP_HOURS)

    audit_path = DATA / "moderation_audit.jsonl"
    # Dedup khi chay lai cung ngay: bo dong cu cung ngay + cung event.
    kept_lines = []
    if audit_path.exists():
        for line in audit_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except Exception:
                kept_lines.append(line)
                continue
            if str(row.get("decided_at", ""))[:10] == run_date:
                kept_lines.append(line)  # giu tam; loc lai ben duoi theo id
            else:
                kept_lines.append(line)

    decisions, queue_items, hold_items = [], [], []
    seen_ids = set()
    for cid, title, score, verified, sources_json in clusters:
        if str(cid) in seen_ids:
            continue
        seen_ids.add(str(cid))
        sources = json.loads(sources_json or "[]")
        score = float(score) if score is not None else None
        arts = con.execute(
            "SELECT title, description FROM articles WHERE cluster_id=?",
            (cid,)).fetchall()
        text = norm_text(title + " " + " ".join(
            (a[0] or "") + " " + (a[1] or "") for a in arts))
        pol_hits = find_hits(text, POLITICAL_KEYWORDS)
        slop_hits = find_hits(text, SLOP_KEYWORDS)
        urg_hits = urgent_hits(text)
        major = [s for s in sources if norm_key(s) in MAJOR_PRESS_KEYS]
        # 0 bao chinh thong + <2 nguon xac thuc = dau hieu slop ho tro
        # (chi ghi co chi thi; KHONG tu no day thanh DO — neu khong 181 tin
        # 1-nguon se tran review. DO chi khi trung tu khoa slop/chinh tri.)
        slop_suspect = (len(major) == 0 and len(sources) < 2)
        political_passed = len(pol_hits) == 0

        # --- Dedup 24h: registry truoc, state.json sau ---
        published_info = reg_by_id.get(str(cid))
        already = None
        if published_info:
            try:
                pub_at = datetime.fromisoformat(
                    str(published_info.get("published_at", "")))
                if pub_at.tzinfo is None:
                    pub_at = pub_at.replace(tzinfo=VN_TZ)
                if pub_at >= cutoff:
                    already = f"registry {published_info.get('published_at')}"
            except Exception:
                already = "registry (unparsed date)"
        if already is None and str(cid) in state_published:
            already = "state.json published_event_ids"

        reasons = []
        if already:
            lane, action = "SKIPPED_ALREADY_PUBLISHED", \
                f"DRY-RUN: skip — already published within 24h ({already})"
            reasons.append(f"da dang trong 24h ({already})")
        elif not verified:
            lane, action = "SKIPPED_UNVERIFIED", \
                "DRY-RUN: skip — unverified (<2 independent sources); " \
                "khong sang san xuat"
            reasons.append(f"chua xac minh ({len(sources)} nguon)")
            if pol_hits:
                reasons.append(f"co chi thi chinh tri (ghi nhan): "
                               f"{', '.join(pol_hits)}")
            if slop_hits:
                reasons.append(f"co chi thi slop (ghi nhan): "
                               f"{', '.join(slop_hits)}")
        elif pol_hits or slop_hits:
            lane = "HOLD_FOR_HUMAN_REVIEW"
            action = ("DRY-RUN: HOLD — khong dang; xuat ban nhap + tom tat "
                      "nguon ra moderation_review_<date>.md de Olivia "
                      "duyet trong chat Muse")
            if pol_hits:
                reasons.append(f"chinh tri VN: {', '.join(pol_hits)}")
            if slop_hits:
                reasons.append(f"anti-slop: {', '.join(slop_hits)}")
            hold_items.append({
                "event_id": cid, "title": title, "hot_score": score,
                "sources": sources, "reasons": reasons,
                "articles": [{"title": a[0], "source": None} for a in arts],
            })
        elif (score is not None and score >= URGENT_MIN_SCORE
                and urg_hits and (major or len(sources) >= 2)):
            lane = "AUTO_PUBLISH_IMMEDIATE"
            action = ("DRY-RUN ONLY: log quyet dinh tu dong dang — KHONG "
                      "dang that (cho Olivia duyet auto-publish + Facebook)")
            reasons.append(f"HotScore {score} >= {URGENT_MIN_SCORE}; khan "
                           f"cap: {', '.join(urg_hits)}; bao lon: "
                           f"{', '.join(major) if major else 'khong'}; "
                           f"{len(sources)} nguon xac thuc")
        elif score is not None and score >= ROUNDUP_MIN_SCORE:
            lane = "SCHEDULED_ROUNDUP"
            action = "DRY-RUN: queue vao verified_queue.json (suat dinh ky)"
            if score >= URGENT_MIN_SCORE and not urg_hits:
                reasons.append(f"HotScore {score} >= {URGENT_MIN_SCORE} "
                               f"nhung khong co tu khoa khan cap -> roundup")
            elif urg_hits:
                reasons.append(f"co tu khoa khan cap ({', '.join(urg_hits)}) "
                               f"nhung HotScore {score} < "
                               f"{URGENT_MIN_SCORE} -> roundup")
            else:
                reasons.append(f"HotScore {score} trong khoang "
                               f"{ROUNDUP_MIN_SCORE}-84.9, da xac minh")
            queue_items.append({
                "event_id": cid, "title": title, "hot_score": score,
                "sources": sources, "lane": lane, "queued_at": decided_at,
            })
        elif score is not None:
            lane, action = "SKIPPED_LOW_SCORE", \
                "DRY-RUN: skip — da xac minh nhung HotScore < 50"
            reasons.append(f"HotScore {score} < {ROUNDUP_MIN_SCORE}")
        else:
            lane, action = "SKIPPED_UNSCORED", "DRY-RUN: skip — chua cham diem"
            reasons.append("hot_score NULL")

        decisions.append({
            "event_id": cid, "title": title, "hot_score": score,
            "verified_sources": sources,
            "political_check_passed": political_passed,
            "political_keywords": pol_hits,
            "slop_keywords": slop_hits,
            "slop_suspect_weak_sourcing": slop_suspect,
            "urgent_keywords": urg_hits,
            "major_press": major,
            "lane": lane, "action_taken": action,
            "published_url": None, "dry_run": True,
            "reason": "; ".join(reasons),
            "decided_at": decided_at,
        })
    con.close()

    # Ghi audit: thay dong cu cung ngay + cung event bang quyet dinh moi.
    run_ids = {str(d["event_id"]) for d in decisions}
    fresh_kept = []
    for line in kept_lines:
        try:
            row = json.loads(line)
            if (str(row.get("decided_at", ""))[:10] == run_date
                    and str(row.get("event_id")) in run_ids):
                continue
        except Exception:
            pass
        fresh_kept.append(line)
    audit_path.write_text(
        "\n".join(fresh_kept + [json.dumps(d, ensure_ascii=False)
                                 for d in decisions]) + "\n",
        encoding="utf-8")

    # Queue roundup (ghi de theo ngay chay).
    queue_path = DATA / "verified_queue.json"
    queue_path.write_text(json.dumps(
        {"generated_at": decided_at, "date": run_date, "dry_run": True,
         "items": queue_items}, ensure_ascii=False, indent=1),
        encoding="utf-8")

    # Registry: tao neu chua co (rong — chua co video News Hunter nao dang).
    if not (DATA / "published_registry.json").exists():
        save_registry(registry)

    # Review packet cho tin DO (Olivia duyet trong chat).
    review_path = DATA / "reports" / f"moderation_review_{run_date}.md"
    review_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"# Moderation review — {run_date} (DRY-RUN, V3.5)",
             "",
             "Tin HOLD_FOR_HUMAN_REVIEW: KHONG dang, cho Olivia duyet trong "
             "chat Muse. Khong Telegram/Zalo (khong co connector).",
             ""]
    if hold_items:
        for h in hold_items:
            lines += [f"## Cluster {h['event_id']} — HotScore {h['hot_score']}",
                      f"**{h['title']}**", "",
                      f"- Ly do giu: {'; '.join(h['reasons'])}",
                      f"- Nguon xac thuc ({len(h['sources'])}): "
                      f"{', '.join(h['sources'])}",
                      "- Bai trong cluster:"]
            for a in h["articles"]:
                lines.append(f"  - {a['title']}")
            lines.append("")
    else:
        lines.append("Khong co tin HOLD trong luot nay.")
    review_path.write_text("\n".join(lines), encoding="utf-8")

    # Summary JSON + bang in stdout.
    counts = {}
    for d in decisions:
        counts[d["lane"]] = counts.get(d["lane"], 0) + 1
    summary = {"date": run_date, "decided_at": decided_at, "dry_run": True,
               "total_clusters": len(decisions),
               "counts": counts,
               "hold_event_ids": [h["event_id"] for h in hold_items],
               "roundup_queued": len(queue_items),
               "audit_log": str(audit_path),
               "queue": str(queue_path),
               "registry": str(DATA / "published_registry.json"),
               "review_packet": str(review_path)}
    (DATA / "reports" / f"moderation_{run_date}.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"MODERATION GATE V3.5 — {run_date} (DRY-RUN, khong dang that)")
    print(f"Total clusters: {len(decisions)}")
    for lane in ["HOLD_FOR_HUMAN_REVIEW", "AUTO_PUBLISH_IMMEDIATE",
                 "SCHEDULED_ROUNDUP", "SKIPPED_UNVERIFIED",
                 "SKIPPED_ALREADY_PUBLISHED", "SKIPPED_LOW_SCORE",
                 "SKIPPED_UNSCORED"]:
        if counts.get(lane):
            print(f"  {lane}: {counts[lane]}")
    print("TOP HOLD (DO):")
    for h in hold_items:
        print(f"  cluster {h['event_id']} score={h['hot_score']} :: "
              f"{h['title'][:100]}")
        print(f"    ly do: {'; '.join(h['reasons'])}")
    print("TOP ROUNDUP (queue):")
    for q in queue_items[:10]:
        print(f"  cluster {q['event_id']} score={q['hot_score']} :: "
              f"{q['title'][:100]}")
    print(f"audit: {audit_path}")
    print(f"queue: {queue_path} ({len(queue_items)} items)")
    print(f"registry: {DATA / 'published_registry.json'}")
    print(f"review packet: {review_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
