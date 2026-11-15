"""The closed-market preflight (india_quant.broker.kotak.preflight) against a scripted fake Kotak server: the 12 checks,
the deliberate disconnect and resubscription, failure reporting, the secret scan and the CLI's hidden prompts."""

import asyncio
import contextlib
import datetime as dt
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from india_quant.broker import feed as F
from india_quant.broker import universe as U
from india_quant.broker.kotak import preflight as PF

import tests.test_market_feed as T

REL, TCS = T.REL, T.TCS
NIFTY = F.InstrumentRef("nse_cm", "Nifty 50", "NIFTY 50")


class Conn:
    """A connection that acknowledges what is subscribed and, when closed by the client, drops (recv raises)."""

    def __init__(self, server, n):
        self.server, self.n, self.q, self.sent = server, n, asyncio.Queue(), []

    async def send(self, text):
        self.sent.append(text)
        m = json.loads(text)
        if m.get("format") == "native_batch":
            await self.q.put(json.dumps(self.server.auth))
        elif str(m.get("event", "")).startswith("subscribe") and self.server.ack:
            keys = [k for k in m["inputtoken"].split(",") if k not in self.server.never_ack]
            await self.q.put(json.dumps({"message_code": 1109, "error_code": 0, "description": "SUBSCRIBED",
                                         "data": {k: {"trading_symbols": k.split("|")[1] + "-EQ"} for k in keys}}))

    async def recv(self):
        item = await self.q.get()
        if isinstance(item, Exception):
            raise item
        return item

    async def close(self):
        await self.q.put(ConnectionError("closed by the client"))


class Server:
    def __init__(self, auth=None, ack=True, reconnect=True, never_ack=()):
        self.auth = auth or {"message_code": 1117, "exchanges": {"nse_cm": {"divider": 100}}}
        self.ack, self.reconnect, self.never_ack = ack, reconnect, set(never_ack)
        self.conns = []

    async def connect(self, url, **kw):
        if self.conns and not self.reconnect:
            raise OSError("server unreachable")
        c = Conn(self, len(self.conns))
        self.conns.append(c)
        return c


def universe():
    ref = U.Reference([{"symbol": "RELIANCE", "series": "EQ", "isins": "INE002A01018", "last": dt.date(2026, 11, 13)},
                       {"symbol": "TCS", "series": "EQ", "isins": "INE467B01029", "last": dt.date(2026, 11, 13)}])
    return U.build(["RELIANCE", "TCS"], [REL, TCS], {}, ref, [NIFTY])


def run(server, **kw):
    home = Path(tempfile.mkdtemp())
    s = T.ok_login()[0]
    rep = PF.run(s, [REL, TCS], [NIFTY], home, scrip={"path": "nse_cm-v1.csv", "rows": 3, "columns": ["pSymbol"]},
                 universe=universe(), connector=server.connect, ack_timeout=3, reconnect_timeout=5, hold_seconds=0.2,
                 feed_kwargs={"backoff": (0,)}, **kw)
    return rep, home, s


class Preflight(unittest.TestCase):
    def test_all_checks_pass_against_a_healthy_server(self):
        server = Server()
        rep, home, s = run(server)
        res = {k: v["result"] for k, v in rep["checks"].items()}
        self.assertEqual({k: r for k, r in res.items() if r != PF.PASS}, {})
        self.assertEqual(len(res), 11)                                          # check 12 is the CLI's scan
        self.assertIn("NOT PASSED: 12 secrets redacted", PF.text(rep))          # a check not run is never a pass
        self.assertEqual(len(server.conns), 2)                                  # the deliberate drop reconnected
        resub = [json.loads(x) for x in server.conns[1].sent if "inputtoken" in x]
        self.assertEqual({k for m in resub for k in m["inputtoken"].split(",")}, {REL.key, TCS.key, NIFTY.key})
        self.assertIn("NOT VALIDATED", rep["market_data"])                      # never a market-data claim
        journal = next(home.rglob("frames-*.jsonl"))
        self.assertTrue(json.loads(journal.with_suffix(".meta.json").read_text())["preflight"])
        self.assertEqual(journal.parent.parent.name, "preflight")              # never in the day's recording folder
        from india_quant.broker import journal as J
        self.assertEqual(J.day_files(home, dt.date.fromisoformat(journal.parent.name)), [])

    def test_a_missing_acknowledgement_fails_check_9(self):
        rep, _, _ = run(Server(never_ack={TCS.key}))
        self.assertEqual(rep["checks"]["9 acknowledgements parsed"]["result"], PF.FAIL)
        self.assertIn(TCS.key, rep["checks"]["9 acknowledgements parsed"]["detail"])

    def test_no_reconnect_fails_checks_10_and_11(self):
        rep, _, _ = run(Server(reconnect=False))
        self.assertEqual(rep["checks"]["10 disconnect and reconnect"]["result"], PF.FAIL)
        self.assertNotEqual(rep["checks"]["11 resubscription"]["result"], PF.PASS)

    def test_auth_refused_fails_and_stops(self):
        rep, _, _ = run(Server(auth={"message_code": 1120, "message": "bad sid " + T.SECRET_SID}))
        self.assertEqual(rep["checks"]["7 socket authenticated"]["result"], PF.FAIL)
        self.assertNotIn(T.SECRET_SID, json.dumps(rep))                          # the echoed sid is blanked

    def test_the_secret_scan_finds_a_leak_and_ignores_short_values(self):
        d = Path(tempfile.mkdtemp())
        (d / "clean.jsonl").write_text('{"k":"t","d":{"type":"ack"}}\n', encoding="utf-8")
        (d / "leak.json").write_text('{"x":"%s"}' % T.SECRET_SID, encoding="utf-8")
        found, short = PF.scan_for_secrets([d / "clean.jsonl"], {"sid": T.SECRET_SID, "totp": "123456"})
        self.assertEqual((found, short), ([], ["totp"]))
        found, _ = PF.scan_for_secrets([d / "leak.json"], {"sid": T.SECRET_SID})
        self.assertEqual(found, ["sid found in leak.json"])

    def test_the_cli_prompts_hidden_scans_and_reports_twelve_checks(self):
        from india_quant.broker.kotak import __main__ as M
        from india_quant.broker.kotak import instruments as I
        home = Path(tempfile.mkdtemp())
        scrip = home / "nse_cm-v1.csv"
        scrip.write_text("pSymbol,pTrdSymbol,pSymbolName,pGroup\n2885,RELIANCE-EQ,RELIANCE,EQ\n11536,TCS-EQ,TCS,EQ\n",
                         encoding="utf-8")
        server = Server()
        logged = T.ok_login()[0]
        real_run = PF.run
        prompts = []
        out = io.StringIO()
        with mock.patch.object(M, "_ask", side_effect=lambda label: prompts.append(label) or "x"), \
                mock.patch("india_quant.broker.kotak.session.KotakSession.login", lambda self, **k: logged), \
                mock.patch.object(I, "download", return_value=scrip), \
                mock.patch.object(M, "default_data_root", return_value=None), \
                mock.patch.object(PF, "run", lambda *a, **k: real_run(*a, **dict(k, connector=server.connect, ack_timeout=3,
                                                                              reconnect_timeout=5, hold_seconds=0.2,
                                                                              feed_kwargs={"backoff": (0,)}))), \
                contextlib.redirect_stdout(out):
            code = M.main(["preflight", "--symbols", "RELIANCE,TCS", "--index", "Nifty 50", "--home", str(home)])
        text = out.getvalue()
        self.assertEqual(len(prompts), 5)                                       # every credential at a hidden prompt
        self.assertIn("12 secrets redacted", text)
        rep = json.loads(next(home.rglob("preflight-*.json")).read_text())
        self.assertEqual(rep["checks"]["12 secrets redacted"]["result"], PF.PASS)
        # no NSE reference here: every instrument is UNKNOWN (not eligible), but the tokens are still unique
        self.assertEqual(rep["checks"]["5 unique tokens"]["result"], PF.PASS)
        self.assertIn("eligible []", rep["checks"]["5 unique tokens"]["detail"])
        self.assertIn("PREFLIGHT PASSED: all 12 checks", text)
        self.assertEqual(code, 0)
        for secret in (T.SECRET_SID, T.SECRET_TOKEN, T.SECRET_ACCESS):
            for p in home.rglob("*"):
                if p.is_file():
                    self.assertNotIn(secret, p.read_text(encoding="utf-8", errors="replace"))
            self.assertNotIn(secret, text)


if __name__ == "__main__":
    unittest.main()
