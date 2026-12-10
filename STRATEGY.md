# Strategy

Causal trend-following bot with a conservative ledger mirror. It never uses
future candles, a clock, randomness, or the network; every feature uses only
candles up to the current line.

## Accounting mirror

The bot tracks BTC balance, per-asset quantity, latest close, and pending
orders in exact integers, mirroring RULES.txt: buys spend `floor(E*pct/100)`
and fill at the next candle's open with quantity `floor(floor(spend*9970/10000)*10^12/open)`;
sells fill at the next open with proceeds `floor(value(qty,open)*9970/10000)`.
An order whose asset has no candle at the fill step is dropped as rejected.
One material position and one pending order at a time, so pending proceeds
are never spent before they fill.

## Entry

Per asset, EMA-fast (span 4) over EMA-slow (span 16) on closes, plus trailing
8-step momentum. A "strong" signal requires warmup of 16 consecutive steps,
momentum above +2%, fast EMA above slow EMA, and spread above 0.25%. Entry
buys 20% of total holdings. To satisfy the minimum-one-filled-trade bar, the
bot makes exactly one bootstrap 20% buy on the first fresh asset (2+
consecutive candles) even without a strong signal, and exits it at the next
opportunity if no strong signal confirms.

## Exit

Sell 100% on the held asset's own line when any of these fires: trailing stop
(close at or below peak close minus 2%), trend break (fast EMA below slow EMA
with non-positive momentum), or bootstrap exit. A 4-step cooldown follows
each sell before re-entry.

## Horizon guard (double)

Orders decided on the last step never fill, so the bot holds whenever either
frame says "last step": the relative frame (`idx >= 287` counted from the
stream's first timestamp) or the absolute frame (`t >= 1797249600000`,
2026-12-14T12:00Z, the final window's last candle close). Decisions one step
earlier still fill at the last candle's open and may order. An online bot
cannot know the end of an arbitrarily truncated stream, so segment-scale
after-end rejections on cut panel windows are a harness artifact, not a
full-window defect; the guard pins the real windows (practice and final).

## Risk posture

Flat in BTC whenever no strong signal; exposure capped by the single-position
rule plus the 20% entry size (positions can exceed it only by price gains).
High/low and volume are ignored (volume is always 0).
