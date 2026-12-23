# Multi-Country Geo-QA Checker (Playwright + Python)

Lightweight open-source CLI to verify localized storefronts, `hreflang` redirects, currency formatting, and HTTP status codes across multiple countries — without routing your whole machine through a VPN or dropping Zoom/Slack calls.

## Why this exists
SEO agencies, Shopify Markets teams, and QA engineers routinely need to verify:
- Does `example.com` redirect German visitors to `/de` with `EUR`?
- Does the US checkout display `USD` and the right shipping banner?
- Are `hreflang` alternate links and canonical tags consistent by country?

## Features
- Blocks heavy `image`, `media`, and `font` requests by default to keep bandwidth usage tiny (~200–400 KB per check).
- Strict per-country timeout and zero infinite retries so a broken endpoint never burns gigabytes.
- Works with any standard HTTP(S) or SOCKS5 residential/ISP proxy via environment variables.
- Outputs a clean JSON + terminal summary table (`country`, `status`, `final_url`, `detected_currency`, `title`).

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install playwright
playwright install chromium
```

Set your proxy credentials in environment variables (never commit credentials to git):

```bash
export PROXY_SERVER="http://proxy.example.com:8000"
export PROXY_USERNAME_TEMPLATE="user-country-{country}-session-qa1"
export PROXY_PASSWORD="your_password"
```

Run a check across US, DE, GB, FR, and CA:

```bash
python check_geo.py --url "https://example.com" --countries US,DE,GB,FR,CA
```

## Prefer zero code in Chrome?
If you just want to inspect one client storefront manually in Chrome while keeping Slack and Zoom on your normal IP, you can use the [YetiProxies Chrome extension](https://chromewebstore.google.com/detail/yetiproxies/himoneijbdkhnjdpjakakjcgjebkkgei) with saved country profiles and per-domain rules.

Tested with [YetiProxies](https://yetiproxies.com/github) (150+ countries pay-as-you-go residential with hard 0 GB auto-stop & 24-country Static ISP — request a 250 MB test balance via `/early-users`).

## License
MIT
