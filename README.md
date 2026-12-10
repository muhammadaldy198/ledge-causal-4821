# ledge-causal-4821

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/muhammadaldy198/ledge-causal-4821/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/muhammadaldy198/ledge-causal-4821/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

Causal trend bot for the BTC Ledger bounty: starts with 1 BTC of paper money,
trades ETH/SOL/RAY against BTC on 15-minute candles, keeps one material
position at a time and otherwise holds BTC.

## Run it

```sh
python3 main.py
```

Reads one candle JSON line per stdin line (`{"asset","t","open","high","low","close","volume"}`),
writes exactly one decision line per candle (`{"action":"hold"}`, or
`{"action":"buy"|"sell","pct":N}` with N in 20..100), flushes after each line,
and exits cleanly at end of input. Deterministic integer arithmetic only;
no clock, network, randomness, or look-ahead.

Tests: `python3 -m unittest test_main -v` (black-box protocol + horizon guards).

---

<sub>Entered on [make.fun](https://make.fun/?ref=muhammadaldy198) bounty.</sub>
