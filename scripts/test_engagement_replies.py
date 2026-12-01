#!/usr/bin/env python3
"""test_engagement_replies.py — UNIT TEST cho engagement_replies.py.

Test tren 6 comment MAU tu viet trong data/engagement_sample_comments.json
(1 comment moi loai). DU LIEU MAU — KHONG PHAI comment that tren Page
NHIP TIN 24H (Page hien 0 bai dang, 0 comment that).

Kiem tra:
  - moi comment mau phan loai dung nhom du kien;
  - cau hoi / khen / che-gop y / ngoai le CO reply nhap (khong rong);
  - spam_quang_cao + nhay_cam_chinh_tri KHONG co reply nhap tu dong
    (reply_draft is None) va co action dung (an/bo qua, HOLD Olivia);
  - khong co ham/code nao goi lenh write cua facebook-cli trong module chinh.

Chay:  python3 scripts/test_engagement_replies.py
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import engagement_replies as er  # noqa: E402

SAMPLE_FILE = ROOT / "data" / "engagement_sample_comments.json"


class TestClassifySamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.samples = json.loads(
            SAMPLE_FILE.read_text(encoding="utf-8"))["samples"]

    def test_six_samples_cover_six_categories(self):
        cats = {s["expected_category"] for s in self.samples}
        self.assertEqual(len(self.samples), 6)
        self.assertEqual(cats, {
            "cau_hoi", "khen", "che_gop_y",
            "spam_quang_cao", "nhay_cam_chinh_tri", "ngoai_le",
        })

    def test_each_sample_classifies_as_expected(self):
        for s in self.samples:
            cat, reason = er.classify_comment(s["text"])
            self.assertEqual(
                cat, s["expected_category"],
                f"{s['id']}: du kien {s['expected_category']}, "
                f"duoc {cat} ({reason})")

    def test_safe_categories_have_draft_reply(self):
        for cat in ("cau_hoi", "khen", "che_gop_y", "ngoai_le"):
            draft = er.draft_reply(cat, "Bạn Test")
            self.assertIsInstance(draft, str)
            self.assertTrue(draft.strip())
            self.assertIn("Nhịp Tin 24H", draft)

    def test_spam_has_no_auto_reply(self):
        self.assertIsNone(er.draft_reply("spam_quang_cao"))
        action, status = er.action_for("spam_quang_cao")
        self.assertEqual(action, "suggested_hide_or_ignore")
        self.assertEqual(status, "pending_review")

    def test_political_has_no_auto_reply_and_holds(self):
        self.assertIsNone(er.draft_reply("nhay_cam_chinh_tri"))
        action, status = er.action_for("nhay_cam_chinh_tri")
        self.assertEqual(action, "HOLD_FOR_OLIVIA")
        self.assertEqual(status, "hold_olivia")

    def test_question_draft_does_not_invent_facts(self):
        draft = er.draft_reply("cau_hoi")
        self.assertIn("kiểm chứng", draft)
        # Nhap cau hoi khong duoc tu dua ra so lieu/gio cu the.
        self.assertNotIn("lúc ", draft.split("kiểm chứng")[0])

    def test_no_facebook_write_command_in_module(self):
        # Chi kiem tra CODE thuc thi (bo docstring mo dau — docstring co
        # nhac ten cac lenh write de CANH BAO khong duoc dung chung).
        src = Path(er.__file__).read_text(encoding="utf-8")
        code = src.split('"""', 2)[2] if src.count('"""') >= 2 else src
        for forbidden in ("comments reply", "comments hide",
                          "comments delete", "posts create"):
            self.assertNotIn(forbidden, code)
        # Chi 2 lenh doc duoc phep xuat hien trong code: posts list, comments read.
        self.assertIn('"pages", "posts", "list"', code)
        self.assertIn('"post", "comments", "read"', code)

    def test_process_comments_end_to_end_on_samples(self):
        comments = [{"id": s["id"], "message": s["text"],
                     "author_name": s["author"]} for s in self.samples]
        items, counts = er.process_comments(comments, "SAMPLE_POST")
        self.assertEqual(len(items), 6)
        self.assertEqual(sum(counts.values()), 6)
        for cat in ("cau_hoi", "khen", "che_gop_y",
                    "spam_quang_cao", "nhay_cam_chinh_tri", "ngoai_le"):
            self.assertEqual(counts[cat], 1, cat)
        by_cat = {it["category"]: it for it in items}
        self.assertIsNone(by_cat["spam_quang_cao"]["reply_draft"])
        self.assertIsNone(by_cat["nhay_cam_chinh_tri"]["reply_draft"])
        self.assertEqual(by_cat["nhay_cam_chinh_tri"]["status"], "hold_olivia")
        self.assertEqual(
            by_cat["spam_quang_cao"]["suggested_action"],
            "suggested_hide_or_ignore")
        for it in items:
            self.assertEqual(it["status"] in
                             ("pending_review", "hold_olivia"), True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
