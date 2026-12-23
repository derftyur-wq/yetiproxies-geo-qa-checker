#!/usr/bin/env python3
"""
Lightweight multi-country storefront & hreflang Geo-QA checker using Playwright.
Skips heavy media assets to keep bandwidth minimal and enforces strict timeouts.
"""

import argparse
import json
import os
import re
import sys
from playwright.sync_api import sync_playwright

CURRENCY_RE = re.compile(r"(\$|€|£|USD|EUR|GBP|CAD|AUD)\s?\d[\d,.]*")


def detect_currency(text: str) -> str:
    matches = CURRENCY_RE.findall(text or "")
    if not matches:
        return "unknown"
    counts = {}
    for m in matches:
        token = m.strip()
        counts[token] = counts.get(token, 0) + 1
    return max(counts.items(), key=lambda kv: kv[1])[0]


def check_country(url: str, country: str, server: str, user_tpl: str, password: str, timeout_ms: int) -> dict:
    username = user_tpl.format(country=country.lower())
    proxy_cfg = {"server": server, "username": username, "password": password}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, proxy=proxy_cfg)
        try:
            context = browser.new_context(viewport={"width": 1280, "height": 800})
            page = context.new_page()

            page.route(
                "**/*",
                lambda route: route.abort()
                if route.request.resource_type in {"image", "media", "font"}
                else route.continue_(),
            )

            resp = page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
            title = (page.title() or "").strip()
            body_text = page.inner_text("body")[:8000] if page.locator("body").count() else ""
            canonical = page.locator("link[rel='canonical']").first.get_attribute("href") if page.locator("link[rel='canonical']").count() else None

            return {
                "country": country.upper(),
                "status": resp.status if resp else None,
                "final_url": page.url,
                "canonical": canonical,
                "currency_signal": detect_currency(body_text),
                "title": title[:100],
            }
        except Exception as exc:
            return {
                "country": country.upper(),
                "status": None,
                "error": str(exc).splitlines()[0][:180],
            }
        finally:
            browser.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify localized storefront redirects & currency by country.")
    parser.add_argument("--url", required=True, help="Target URL to check")
    parser.add_argument("--countries", default="US,DE,GB", help="Comma-separated ISO country codes")
    parser.add_argument("--timeout", type=int, default=20000, help="Navigation timeout in ms")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    server = os.environ.get("PROXY_SERVER", "").strip()
    user_tpl = os.environ.get("PROXY_USERNAME_TEMPLATE", "").strip()
    password = os.environ.get("PROXY_PASSWORD", "").strip()
    if not (server and user_tpl and password):
        print("Error: set PROXY_SERVER, PROXY_USERNAME_TEMPLATE, and PROXY_PASSWORD.", file=sys.stderr)
        return 1

    countries = [c.strip().upper() for c in args.countries.split(",") if c.strip()]
    results = [check_country(args.url, c, server, user_tpl, password, args.timeout) for c in countries]

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print(f"\nGeo-QA Results for {args.url}\n" + "-" * 72)
        for r in results:
            if r.get("error"):
                print(f"[{r['country']}] ERROR: {r['error']}")
            else:
                print(f"[{r['country']}] HTTP {r['status']} | {r['currency_signal']} | {r['final_url']} | {r['title']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
