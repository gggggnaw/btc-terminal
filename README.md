# BTC 行情終端 — G.sats

Live BTC market terminal rendered in the same NERV/MAGI HUD style as the daily
cron infographic, but in a browser instead of a PNG.

- `index.html` — the whole page (no build step, no dependencies)
- `data.json` — latest curated report published by the cron job
- publishing is done by `~/.hermes/cron/btc_infographic/publish_site.py` (kept outside this repo so the pipeline isn't served publicly)

## How the two data layers work

1. **Snapshot (always available).** `data.json` is served from the same origin, so
   the page paints instantly even when exchange APIs are blocked by the visitor's
   network. All curated text — regime, playbook, macro, invalidation, data gaps —
   comes from the last cron report.
2. **Live layer (best effort).** On load and every 60 s the browser fetches
   Binance Vision (spot ticker + daily klines), Gate (perp funding) and Bitget
   (perp OI) directly from the client, computes MA20/MA60, ATR14 with its
   180-day percentile, daily pivot levels and a 30-day sparkline, and repaints
   the market numbers. Curated macro text is kept.

Header `SYNC:` reports which layer painted the page: `LIVE`, `SNAPSHOT`,
`STALE`, or `OFFLINE`.

## Publishing a new report

```bash
python3 ~/.hermes/cron/btc_infographic/publish_site.py ~/.hermes/cron/btc_infographic/report.json
```

Commits and pushes `data.json`; GitHub Pages redeploys in ~30 s.

## Data sources

Binance Vision (`data-api.binance.vision`) spot ticker & daily klines ·
Gate.io perp funding · Bitget perp open interest. All CORS-open public endpoints.

Not investment advice.
