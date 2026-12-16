import importlib.machinery
import importlib.util
import os
import struct
import tempfile
import unittest
import zipfile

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
            open(p, "wb").write(buf)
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
            open(p, "wb").write(buf)
            res = mod.inspect_file(p)
            self.assertIn("ANSI", res["pst_type"])
            self.assertEqual(res["outlook_default_limit_gb"], 2.0)

    def test_mbox_stream(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "takeout.mbox")
            open(p, "wb").write(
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


if __name__ == "__main__":
    unittest.main()
