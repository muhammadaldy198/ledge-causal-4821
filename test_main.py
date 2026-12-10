# SPDX-License-Identifier: MIT
"""Black-box protocol + horizon-guard tests for main.py (subprocess, stdin/stdout)."""
import json
import subprocess
import sys
import unittest

REPO = __file__.rsplit("/", 1)[0]
STEP = 900000
FINAL_FIRST_T = 1796991300000  # 2026-12-11T12:15Z, first final candle close
FINAL_LAST_T = 1797249600000   # 2026-12-14T12:00Z, last final candle close (= first + 287*STEP)


def candle(asset, t, close):
    return json.dumps({"asset": asset, "t": t, "open": str(close), "high": str(close),
                       "low": str(close), "close": str(close), "volume": "0"},
                      separators=(",", ":"))


def run_bot(lines):
    p = subprocess.run([sys.executable, f"{REPO}/main.py"], input="\n".join(lines) + "\n",
                       capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr
    return [json.loads(x) for x in p.stdout.splitlines()]


def up_stream(t0, steps, assets=("ETH", "SOL", "RAY")):
    lines, price = [], {a: 100000000000 for a in assets}
    for k in range(steps):
        for a in assets:
            price[a] = price[a] * 1004 // 1000  # +0.4% per step, strong uptrend
            lines.append(candle(a, t0 + k * STEP, price[a]))
    return lines


class HorizonGuardTest(unittest.TestCase):
    def test_relative_last_step_holds(self):
        # 288-step pre-final stream: strong trend at idx 287 must still hold (never fills).
        out = run_bot(up_stream(1796084100000, 288))
        last3 = out[-3:]
        self.assertTrue(all(d == {"action": "hold"} for d in last3), last3)

    def test_order_allowed_at_step_286(self):
        # Flat stream (bootstrap done long before), sharp rise only in the last
        # 3 steps: flat at idx 286 with a fresh strong signal, and idx 286
        # fills at idx 287 open, so the guard must still permit the buy.
        lines, price = [], 100000000000
        for k in range(288):
            if k >= 285:
                price = price * 1010 // 1000
            for a in ("ETH", "SOL", "RAY"):
                lines.append(candle(a, 1796084100000 + k * STEP, price))
        out = run_bot(lines)
        step286 = out[286 * 3:287 * 3]
        self.assertTrue(any(d.get("action") == "buy" for d in step286), step286)

    def test_absolute_final_last_holds(self):
        # Stream that starts before the final window but reaches its real last
        # timestamp: at t >= FINAL_LAST_T the bot must hold regardless of idx.
        out = run_bot(up_stream(FINAL_FIRST_T, 288))
        last3 = out[-3:]
        self.assertTrue(all(d == {"action": "hold"} for d in last3), last3)

    def test_absolute_guard_fires_even_when_relative_idx_small(self):
        # Short stream whose timestamps sit at the final end (idx << 287):
        # absolute guard alone must block the order.
        lines = up_stream(FINAL_LAST_T - 2 * STEP, 3)
        out = run_bot(lines)
        self.assertEqual(out[-3:], [{"action": "hold"}] * 3, out)


class ProtocolTest(unittest.TestCase):
    def test_one_valid_decision_per_line(self):
        lines = up_stream(1796084100000, 40)
        out = run_bot(lines)
        self.assertEqual(len(out), len(lines))
        for d in out:
            if d["action"] == "hold":
                self.assertEqual(set(d), {"action"})
            else:
                self.assertIn(d["action"], ("buy", "sell"))
                self.assertIsInstance(d["pct"], int)
                self.assertTrue(20 <= d["pct"] <= 100)

    def test_malformed_line_holds_and_stream_continues(self):
        lines = ["not json", candle("ETH", 1796084100000, 100000000000), "{}"]
        out = run_bot(lines)
        self.assertEqual(len(out), 3)
        self.assertEqual(out[0], {"action": "hold"})
        self.assertEqual(out[2], {"action": "hold"})

    def test_deterministic_two_runs_identical(self):
        lines = up_stream(1796084100000, 60)
        self.assertEqual(run_bot(lines), run_bot(lines))

    def test_no_lookahead_prefix_stable(self):
        base = up_stream(1796084100000, 30)
        alt = base[:60] + up_stream(1796084100000, 60)[60:]  # different suffix after 20 steps
        alt = []
        price = 100000000000
        for k in range(60):
            for a in ("ETH", "SOL", "RAY"):
                price = price * 1004 // 1000 if k < 20 else price * 996 // 1000
                alt.append(candle(a, 1796084100000 + k * STEP, price))
        a, b = run_bot(base + up_stream(1796084100000, 60)[90:]), run_bot(alt)
        self.assertEqual(a[:60], b[:60])


if __name__ == "__main__":
    unittest.main(verbosity=2)
