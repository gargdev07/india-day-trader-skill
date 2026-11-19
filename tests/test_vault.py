"""The unattended Kotak login (vault.py): RFC 6238 TOTP, Windows Credential Manager round trip on a TEST target only,
and that the stored login is never read in tests. No network, no real credential."""

import os
import sys
import unittest

from india_quant.broker.kotak import vault as V

RFC_SECRET = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"          # base32 of "12345678901234567890", RFC 6238 appendix B


class Totp(unittest.TestCase):
    def test_rfc_6238_vectors(self):
        for t, code8 in ((59, "94287082"), (1111111109, "07081804"), (1234567890, "89005924"), (2000000000, "69279037")):
            self.assertEqual(V.totp(RFC_SECRET, t, digits=8), code8)
        self.assertEqual(V.totp(RFC_SECRET, 59), "287082")

    def test_a_code_near_the_end_of_its_window_waits_for_the_next(self):
        t = [1049.0]                                                          # 1 s left in the window
        waited = []
        def sleep(s):
            waited.append(s)
            t[0] += s
        code = V.fresh_totp(RFC_SECRET, clock=lambda: t[0], sleep=sleep)
        self.assertTrue(waited)
        self.assertEqual(code, V.totp(RFC_SECRET, 1050.5))

    def test_a_bad_secret_is_refused(self):
        with self.assertRaises(V.VaultError):
            V.totp("not base32 !!")


class Store(unittest.TestCase):
    def test_the_real_login_is_never_read_in_tests(self):
        self.assertEqual(os.environ.get("INDIA_QUANT_NO_VAULT"), "1")
        self.assertIsNone(V.load())
        self.assertIsNone(V.login_items())

    @unittest.skipUnless(sys.platform.startswith("win"), "Windows Credential Manager")
    def test_credential_manager_round_trip_on_a_test_target(self):
        target = "INDIA_QUANT/test_only_not_a_login"
        items = {"access_token": "t", "mobile": "9999999999", "ucc": "X", "mpin": "0000", "totp_secret": RFC_SECRET}
        try:
            V.save(items, target)
            got = V.load(target)
            self.assertEqual(got, items)
            li = V.login_items(got, clock=lambda: 59.0, sleep=lambda s: None)
            self.assertEqual(li["totp"], "287082")
            self.assertNotIn("totp_secret", li)
        finally:
            V.remove(target)
        self.assertIsNone(V.load(target))

    def test_setup_refuses_a_missing_item_or_a_six_digit_code_and_stores_nothing(self):
        answers = iter(["tok", "", "ucc", "mpin", RFC_SECRET])
        self.assertEqual(V.setup(ask=lambda label: next(answers)), 1)
        answers = iter(["tok", "9999999999", "ucc", "mpin", "287082"])
        self.assertEqual(V.setup(ask=lambda label: next(answers)), 1)

    def test_the_key_is_accepted_spaced_lower_case_or_as_the_qr_text(self):
        spaced = " ".join(RFC_SECRET[i:i + 4] for i in range(0, len(RFC_SECRET), 4)).lower()
        uri = "otpauth://totp/Kotak:X?secret=%s&issuer=Kotak" % RFC_SECRET
        for form in (spaced, uri):
            self.assertEqual(V.totp(form, 59), "287082")


class NoOrderPath(unittest.TestCase):
    def test_the_login_module_and_the_vault_know_no_order_endpoint(self):
        from pathlib import Path
        root = Path(V.__file__).parent
        for name in ("vault.py", "session.py"):
            text = (root / name).read_text(encoding="utf-8").lower()
            for word in ("placeorder", "place_order", "/order", "modifyorder", "cancelorder"):
                self.assertNotIn(word, text, (name, word))


if __name__ == "__main__":
    unittest.main()
