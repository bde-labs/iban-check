import io
import os
import random
import subprocess
import sys
import unittest
from unittest.mock import patch

from iban_check import cli
from tree_scan import scan


class Tests(unittest.TestCase):
    def verdict(self, data):
        if isinstance(data, str):
            data = data.encode("utf-8")
        return cli.load("fake", lambda path, mode: io.BytesIO(data), lambda path: False, lambda path: True)

    def assert_code(self, code, *inputs):
        for value in inputs:
            with self.subTest(value=value):
                self.assertEqual(self.verdict(value), code)

    def run_main(self, data):
        output, error = io.StringIO(), io.StringIO()
        with patch.object(sys, "argv", ["iban-check", "fake"]), patch.object(cli, "load", return_value=self.verdict(data)), patch.object(sys, "stdout", output), patch.object(sys, "stderr", error):
            status = cli.main()
        return status, output.getvalue(), error.getvalue()

    def test_clean_forms(self):
        base = "ZZ86TEST1234567890"
        inputs = [base, "ZZ86 TEST 1234 5678 90", " ".join(base), "ZZ86test1234567890", "ZZ44PU", "ZZ44pu", "ZZ97T0054", "ZZ98T7", "ZZ02T95", "ZZ64" + "A" * 30, " " * 237 + base + chr(10)]
        for value in inputs:
            with self.subTest(value=value):
                self.assertEqual(self.run_main(value), (0, "ok" + chr(10), ""))

    def test_bad_country(self):
        self.assert_code("bad-country", "zz86TEST1234567890", "Zz86TEST1234567890", "1Z86TEST1234567890", "A", "", chr(10), "   ")

    def test_bad_check_field(self):
        self.assert_code("bad-check-digits", "AB", "ZZ8", "ZZABT0054")

    def test_empty_bban(self):
        self.assert_code("empty-bban", "ZZ97", "ZZ00")

    def test_bad_length(self):
        self.assert_code("bad-length", "ZZ64" + "A" * 31)

    def test_bad_check_range(self):
        self.assert_code("bad-check-digits", "ZZ00T0054", "ZZ01T7", "ZZ99T95")

    def test_bad_remainder(self):
        self.assert_code("bad-remainder", "ZZ86TEST1234567891")

    def test_bad_char(self):
        self.assert_code("bad-char", "ZZ86-TEST1234567890", chr(9), chr(0xA0), "ZZ86TEST1234567890" + chr(13) + chr(10), "ZZ86TEST1234567890" + chr(10) * 2, "zz!", chr(0x660), "!")

    def test_unreadable(self):
        self.assertEqual(cli.load("missing", open, os.path.islink, os.path.isfile), "unreadable")
        self.assertEqual(cli.load("samples", open, os.path.islink, os.path.isfile), "unreadable")
        def forbidden(*args):
            self.fail("opened a rejected path")
        self.assertEqual(cli.load("fake", forbidden, lambda p: True, lambda p: True), "unreadable")
        self.assertEqual(cli.load("fake", forbidden, lambda p: False, lambda p: False), "unreadable")
        def broken(*args):
            raise OSError("failed")
        self.assertEqual(cli.load("fake", broken, lambda p: False, lambda p: True), "unreadable")
        self.assert_code("unreadable", bytes([0]), bytes([255]))

    def test_too_big(self):
        self.assert_code("too-big", b"A" * 257, b"ZZ86TEST1234567890" + b" " * 239, bytes([0, 255]) + b"A" * 255)

    def test_usage(self):
        for args in [[], ["a", "b"], ["--unknown"], ["--unknown", "a" + chr(10) + "b"]]:
            for columns in ("40", "80"):
                output, error = io.StringIO(), io.StringIO()
                with patch.object(sys, "argv", ["iban-check"] + args), patch.dict(os.environ, {"COLUMNS": columns}), patch.object(sys, "stdout", output), patch.object(sys, "stderr", error):
                    self.assertEqual(cli.main(), 2)
                self.assertEqual(output.getvalue(), "")
                self.assertEqual(error.getvalue(), "usage: iban-check FILE" + chr(10))

    def test_modules(self):
        for module in ("iban_check", "iban_check.cli"):
            for filename, expected, status in (("clean.txt", "ok", 0), ("failing.txt", "error bad-check-digits", 1)):
                result = subprocess.run([sys.executable, "-B", "-m", module, "samples/" + filename], capture_output=True, text=True)
                self.assertEqual((result.returncode, result.stdout, result.stderr), (status, expected + chr(10), ""))

    def test_fuzz(self):
        rng = random.Random(3097)
        codes = {"ok", "bad-char", "bad-country", "bad-check-digits", "empty-bban", "bad-length", "bad-remainder", "unreadable", "too-big"}
        for _ in range(300):
            data = bytes(rng.randrange(256) for _ in range(rng.randrange(40)))
            text = "".join(chr(rng.randrange(128)) for _ in range(rng.randrange(40)))
            self.assertIn(self.verdict(data), codes)
            self.assertIn(self.verdict(text), codes)

    def test_stdout_has_no_input(self):
        for filename, status in (("clean.txt", 0), ("failing.txt", 1)):
            result = subprocess.run([sys.executable, "-B", "-m", "iban_check", "samples/" + filename], capture_output=True, text=True)
            self.assertEqual(result.returncode, status)
            self.assertEqual(result.stderr, "")
            self.assertNotIn("ZZ00", result.stdout)
            self.assertNotIn("T0054", result.stdout)

    def test_git_metadata_skipped(self):
        def listing(path):
            if path == "root":
                return [".git", "safe"]
            self.fail("metadata was descended into")
        def opener(path, mode):
            if path != "root/safe":
                self.fail("metadata was read")
            return io.BytesIO(b"safe")
        def isfile(path):
            return path == "root/safe"
        self.assertFalse(scan("root", listing, lambda p: p == "root/.git", lambda p: False, isfile, opener))
        self.assertTrue(scan("root", listing, lambda p: False, lambda p: p == "root/.git", isfile, opener))
        self.assertTrue(scan("root", listing, lambda p: False, lambda p: False, lambda p: True, opener))


if __name__ == "__main__":
    unittest.main()
