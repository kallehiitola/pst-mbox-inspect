import base64
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import pathlib
import struct
import tarfile
import tempfile
import unittest
import zipfile
from unittest import mock

SCRIPT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "bin", "pst-mbox-inspect"))
loader = importlib.machinery.SourceFileLoader("pst_mbox_inspect", SCRIPT)
spec = importlib.util.spec_from_loader(loader.name, loader)
mod = importlib.util.module_from_spec(spec)
loader.exec_module(mod)


class InspectTests(unittest.TestCase):
    def test_unicode_pst_header(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "archive.pst")
            buf = bytearray(564)
            buf[0:4] = b"!BDN"
            struct.pack_into("<H", buf, 10, 23)
            buf[513] = 1
            with open(p, "wb") as f:
                f.write(buf)
            res = mod.inspect_file(p)
            self.assertEqual(res["format"], "pst")
            self.assertTrue(res["valid_signature"])
            self.assertEqual(res["pst_version"], 23)
            self.assertIn("Unicode", res["pst_type"])
            self.assertEqual(res["outlook_default_limit_gb"], 50.0)

    def test_ansi_pst_header(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "legacy.pst")
            buf = bytearray(564)
            buf[0:4] = b"!BDN"
            struct.pack_into("<H", buf, 10, 15)
            buf[461] = 0
            with open(p, "wb") as f:
                f.write(buf)
            res = mod.inspect_file(p)
            self.assertIn("ANSI", res["pst_type"])
            self.assertEqual(res["outlook_default_limit_gb"], 2.0)

    def test_mbox_stream(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "takeout.mbox")
            pathlib.Path(p).write_bytes(
                b"From a@example.com Mon Jan  1 00:00:00 2024\n"
                b"From: Alice <alice@acme.test>\n"
                b"Date: Mon, 01 Jan 2024 10:00:00 +0000\n"
                b"X-Gmail-Labels: Inbox,Important\n"
                b"\nHello\n"
                b"From b@example.com Tue Feb  2 00:00:00 2025\n"
                b"From: Bob <bob@acme.test>\n"
                b"Date: Sun, 02 Feb 2025 12:00:00 +0000\n"
                b"\nWorld\n"
            )
            res = mod.inspect_file(p)
            self.assertEqual(res["format"], "mbox")
            self.assertEqual(res["message_count"], 2)
            self.assertEqual(res["gmail_labeled_messages"], 1)
            self.assertEqual(res["date_range"]["earliest"], "2024-01-01")
            self.assertEqual(res["date_range"]["latest"], "2025-02-02")
            self.assertEqual(res["top_sender_domains"][0]["domain"], "acme.test")

    def test_zip_container(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "takeout.zip")
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("Takeout/Mail/All mail.mbox", b"From x@y.z Mon Jan 1 00:00:00 2024\n\nHi\n")
            res = mod.inspect_file(p)
            self.assertEqual(res["format"], "zip")
            self.assertEqual(res["mail_files_found"], 1)


MBOX = (
    b"From 1@xxx Mon Jan 01 10:00:00 +0000 2024\r\n"
    b"From: =?utf-8?q?P=C3=A4ivi?= <paivi@acme.test>\r\nTo: bob@acme.test\r\nSubject: Offer\r\nDate: Mon, 01 Jan 2024 10:00:00 +0000\r\n"
    b"Content-Type: text/plain; charset=utf-8\r\nContent-Transfer-Encoding: base64\r\n\r\nVGhlIHF1YXJ0ZXJseSBidWRnZXQgaXMgcmVhZHkuCg==\r\n\r\n"
    b"From - Tue Feb 06 09:00:00 2024\n"
    b"From: Bob <bob@acme.test>\nSubject: Re: Offer \x1b[31m\nDate: Tue, 06 Feb 2024 09:00:00 +0000\n"
    b"Content-Type: multipart/mixed; boundary=B\n\n--B\nContent-Type: text/html\n\n<style>x</style><p>From now on the budget &amp; plan</p>\n"
    b"\nFrom Monday at noon we meet.\n--B\nContent-Type: application/pdf; name=invoice.pdf\nContent-Transfer-Encoding: base64\n\nJVBERg==\n--B--\n\n"
    b"From x@y Wed Mar 06 09:00:00 2024\nFrom: carol@other.test\nSubject: Lunch\n\nSoup\n"
)


class ReadMailTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "mail.mbox")
        with open(self.path, "wb") as f:
            f.write(MBOX)

    def tearDown(self):
        self.dir.cleanup()

    def numbers(self, **k):
        with open(self.path, "rb") as f:
            return [n for n, _, _ in mod.find_messages(f, **k)]

    def run_main(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = mod.main([*args])
        return code, out.getvalue(), err.getvalue()

    def test_messages_join_back_to_the_file_at_every_block_size(self):
        for size in (7, 64, 100, 1000, mod.BLOCK):
            with mock.patch.object(mod, "BLOCK", size), open(self.path, "rb") as f:
                got = list(mod.iter_messages(f))
            self.assertEqual(len(got), 3, size)
            self.assertEqual(b"".join(got), MBOX, size)
        self.assertEqual(mod.inspect_file(self.path)["message_count"], 3)

    def test_search_reads_encoded_text_html_names_and_filters(self):
        self.assertEqual(self.numbers(query="budget"), [1, 2])
        self.assertEqual(self.numbers(query='"quarterly budget"'), [1])
        self.assertEqual(self.numbers(query='"budget quarterly"'), [])
        self.assertEqual(self.numbers(query="p\u00e4ivi offer"), [1])
        self.assertEqual(self.numbers(query="invoice.pdf"), [2])
        self.assertEqual(self.numbers(query="budget & plan"), [2])
        self.assertEqual(self.numbers(sender="acme", since="2024-02-01"), [2])
        self.assertEqual(self.numbers(until="2024-01-31"), [1])

    def test_search_skips_attached_files_but_never_encoded_text(self):
        def part(headers, data):
            return b"--B\n" + headers + b"\nContent-Transfer-Encoding: base64\n\n" + base64.encodebytes(data) + b"\n"
        raw = (b"From a Mon Jan 01 10:00:00 2024\nSubject: s\nContent-Type: multipart/mixed; boundary=B\n\n"
               + part(b"Content-Type: application/pdf;\n name=big.pdf", b"secretword " * 5000)
               + part(b"Content-Type: text/plain; charset=utf-8", b"longtext " * 5000 + b"needle") + b"--B--\n")
        small = mod.without_files(raw)
        self.assertLess(len(small), len(raw) * 0.6)
        msg = mod.parse(small)
        self.assertEqual(mod.file_names(msg), ["big.pdf"])
        self.assertIn("needle", mod.body_text(msg))
        self.assertEqual(mod.body_text(msg), mod.body_text(mod.parse(raw)))
        for one in mod.iter_messages(io.BytesIO(MBOX)):
            self.assertEqual(mod.row(1, mod.parse(mod.without_files(one))), mod.row(1, mod.parse(one)))
            self.assertEqual(mod.body_text(mod.parse(mod.without_files(one))), mod.body_text(mod.parse(one)))

    def test_show_is_safe_for_the_terminal_and_save_never_overwrites(self):
        code, out, _ = self.run_main("--show", "2", self.path)
        self.assertEqual(code, 0)
        self.assertNotIn("\x1b", out)
        self.assertIn("budget & plan", out)
        self.assertIn("Attachments: invoice.pdf", out)
        self.assertEqual(self.run_main("--save", "2", "--out", self.dir.name, self.path)[0], 0)
        with open(os.path.join(self.dir.name, "message-2.eml"), "rb") as f:
            self.assertTrue(f.read().startswith(b"From: Bob"))
        code, _, err = self.run_main("--save", "2", "--out", self.dir.name, self.path)
        self.assertEqual(code, 1)
        self.assertIn("exists", err)
        self.assertEqual(self.run_main("--show", "9", self.path)[0], 1)

    def test_takeout_zip_and_tgz_open_without_unpacking(self):
        z = os.path.join(self.dir.name, "takeout.zip")
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as a:
            a.writestr("Takeout/Mail/Spam.mbox", b"From a Mon Jan 01 10:00:00 2024\n\nx\n")
            a.writestr("Takeout/Mail/All mail.mbox", MBOX)
        t = os.path.join(self.dir.name, "takeout.tgz")
        with tarfile.open(t, "w:gz") as a:
            a.add(self.path, "Takeout/Mail/All mail.mbox")
        for path in (z, t):
            code, out, err = self.run_main("--search", "budget", path)
            self.assertEqual((code, len(out.splitlines())), (0, 2), path)
            self.assertIn("All mail.mbox", err)

    def test_folder_from_readpst_is_searched_as_one(self):
        out_dir = os.path.join(self.dir.name, "out")
        for name in ("Inbox", "Sent Items"):
            os.makedirs(os.path.join(out_dir, name))
            pathlib.Path(out_dir, name, "mbox").write_bytes(MBOX)
        pathlib.Path(out_dir, "Inbox", "calendar").write_text("BEGIN:VCALENDAR")
        code, out, err = self.run_main("--search", "budget", out_dir)
        inbox = os.path.join(out_dir, "Inbox", "mbox")
        self.assertEqual((code, out.count("mbox\n")), (0, 2))
        self.assertIn(inbox, out)
        self.assertIn("4 email(s) in 2 mailbox(es)", err)
        _, out, _ = self.run_main("--json", "--search", "budget", out_dir)
        self.assertEqual(json.loads(out.splitlines()[0])["mailbox"], inbox)
        self.assertEqual(self.run_main("--show", "1", out_dir)[0], 1)
        self.assertEqual(self.run_main("--list", self.dir.name + "/out/Sent Items/")[0], 0)
        os.mkdir(os.path.join(self.dir.name, "empty"))
        self.assertIn("No MBOX file", self.run_main("--list", os.path.join(self.dir.name, "empty"))[2])
        with self.assertRaises(SystemExit):
            self.run_main(out_dir)

    def test_other_files_get_a_plain_refusal(self):
        code, _, err = self.run_main("--list", SCRIPT)
        self.assertEqual(code, 1)
        self.assertIn("is not an MBOX file", err)
        with self.assertRaises(SystemExit):
            self.run_main("--list", os.path.join(self.dir.name, "a.pst"))


if __name__ == "__main__":
    unittest.main()
