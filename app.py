#!/usr/bin/env python3
"""Car Insurance Renewal Quote Generator — Python Backend & Single-Page App Server.

Zero external dependencies required (uses Python 3 standard library).
Run:
    python3 app.py
Then open http://localhost:8080 in your browser.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

APP_DIR = Path(__file__).resolve().parent
INDEX_FILE = APP_DIR / "index.html"
DEFAULT_PORT = int(os.environ.get("PORT", "8080"))


def round_inr(value: Decimal | float | int) -> int:
    """Round currency value using standard half-up rounding (matches JS Math.round)."""
    return int(Decimal(str(value)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def format_inr(amount: int | float) -> str:
    """Format an integer in the Indian numbering system (e.g., 11,00,000)."""
    n = round_inr(amount)
    sign = "-" if n < 0 else ""
    digits = str(abs(n))
    if len(digits) <= 3:
        return f"{sign}₹{digits}"
    last_three = digits[-3:]
    rest = digits[:-3]
    groups = []
    while len(rest) > 2:
        groups.append(rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.append(rest)
    groups.reverse()
    return f"{sign}₹{','.join(groups)},{last_three}"


def default_quote_data() -> dict[str, Any]:
    """Return the default quote dataset matching the Art of Secure renewal card."""
    return {
        "brand": {
            "name": "ART OF SECURE",
            "title": "CAR INSURANCE RENEWAL",
            "quoteId": "AOS-20261124-AOS001",
            "quoteDate": "24 Nov 2026",
            "website": "www.artofsecure.com",
            "tagline": "Protect • Plan • Grow",
            "whatsapp": "WhatsApp +91 97424 26666",
            "logoDataUrl": "",
        },
        "customer": {
            "name": "Ravi Kumar",
            "vehicle": "Hyundai Creta 1.5 SX",
            "regNumber": "KA01AB1234",
            "expiryDate": "19 Dec 2026",
            "daysLeftText": "25 days left",
            "autoDaysLeft": True,
            "ncbPercent": 25,
            "ncbSavingsOverride": "",
            "ncbNote": "*25% NCB is subject to no claim in your current policy and confirmation by your present insurer.",
            "autoNcbNote": True,
        },
        "pricing": {
            "gstRate": 18,
            "inputMode": "base",  # "base" = pre-GST base input; "inclusive" = GST-inclusive input
            "bestMode": "auto",   # "auto" = lowest combo total; "manual" = selected index
            "manualBestIndex": 1,
        },
        "addons": [
            {
                "key": "zeroDep",
                "label": "Zero Dep",
                "subtitle": "No depreciation cut on replaced parts",
                "enabled": True,
            },
            {
                "key": "consumables",
                "label": "Consumables",
                "subtitle": "Engine oil, coolant, nuts, bolts",
                "enabled": True,
            },
            {
                "key": "engineProtect",
                "label": "Engine Protect",
                "subtitle": "Water entry or oil leakage damage",
                "enabled": True,
            },
            {
                "key": "rsa",
                "label": "RSA",
                "subtitle": "Towing, flat tyre, battery, fuel",
                "enabled": True,
            },
        ],
        "insurers": [
            {
                "name": "ICICI\nLombard",
                "idv": 1100000,
                "comp": 14175,          # -> ₹16,727 incl. 18% GST
                "zeroDep": 5400,        # -> ₹6,372
                "consumables": 1150,    # -> ₹1,357
                "engineProtect": 1650,  # -> ₹1,947
                "rsa": 199,             # -> ₹235
            },
            {
                "name": "Liberty",
                "idv": 1085000,
                "comp": 13462,          # -> ₹15,885 incl. 18% GST
                "zeroDep": 5250,        # -> ₹6,195
                "consumables": 1100,    # -> ₹1,298
                "engineProtect": 1590,  # -> ₹1,876
                "rsa": 249,             # -> ₹294
            },
            {
                "name": "TATA AIG",
                "idv": 1110000,
                "comp": 14550,          # -> ₹17,169 incl. 18% GST
                "zeroDep": 5650,        # -> ₹6,667
                "consumables": 1200,    # -> ₹1,416
                "engineProtect": 1720,  # -> ₹2,030
                "rsa": 199,             # -> ₹235
            },
            {
                "name": "Bajaj\nGeneral",
                "idv": 1095000,
                "comp": 13725,          # -> ₹16,196 incl. 18% GST
                "zeroDep": 5300,        # -> ₹6,254
                "consumables": 1050,    # -> ₹1,239
                "engineProtect": 1600,  # -> ₹1,888
                "rsa": 175,             # -> ₹207
            },
            {
                "name": "HDFC ERGO",
                "idv": 1090000,
                "comp": 13987,          # -> ₹16,505 incl. 18% GST
                "zeroDep": 5500,        # -> ₹6,490
                "consumables": 1180,    # -> ₹1,392
                "engineProtect": 1680,  # -> ₹1,982
                "rsa": 225,             # -> ₹266
            },
        ],
        "notes": {
            "leftBold": "Own damage renewal only.",
            "leftText": "Third-party and PA are not included. Your 3-year third-party cover (valid till 19 Dec 2027) must be active.",
            "rightBold": "Cashless repairs across India",
            "rightText": "at the insurer's network garages",
            "autoCtaText": True,
            "ctaHeadline": "",
            "ctaSubline": "",
            "ctaButtonTitle": "Reply YES to renew",
            "ctaButtonPhone": "Call +91 90556 97955",
            "disclaimer": (
                "Insurance is the subject matter of solicitation. Premiums are indicative and subject to "
                "the insurer's underwriting, vehicle inspection (if required) and final approval. Add-on "
                "benefits, limits, deductibles, number of claims and cashless garages differ by insurer "
                "and follow the policy wording. Please read the policy wording, terms, conditions and "
                "exclusions carefully before buying."
            ),
        },
    }


def _parse_date(date_str: str) -> datetime | None:
    """Parse common human-readable or ISO date strings."""
    cleaned = (date_str or "").strip()
    if not cleaned:
        return None
    for fmt in ("%d %b %Y", "%d %B %Y", "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(cleaned, fmt)
        except ValueError:
            continue
    return None


def _to_decimal(val: Any) -> Decimal:
    """Safely convert numeric or string input to Decimal."""
    if val is None or val == "":
        return Decimal("0")
    try:
        cleaned = str(val).replace(",", "").replace("₹", "").strip()
        return Decimal(cleaned or "0")
    except Exception:
        return Decimal("0")


def calculate_quote(payload: dict[str, Any]) -> dict[str, Any]:
    """Compute GST-inclusive premiums, combo totals, best-price winner, and NCB savings."""
    pricing = payload.get("pricing") or {}
    gst_rate = _to_decimal(pricing.get("gstRate", 18))
    if gst_rate < 0:
        gst_rate = Decimal("0")
    gst_multiplier = Decimal("1") + (gst_rate / Decimal("100"))
    input_mode = pricing.get("inputMode", "base")
    best_mode = pricing.get("bestMode", "auto")
    manual_best_idx = int(pricing.get("manualBestIndex", 0) or 0)

    addons = payload.get("addons") or []
    enabled_addon_keys = [a["key"] for a in addons if a.get("enabled", True)]

    insurers = payload.get("insurers") or []
    computed_insurers: list[dict[str, Any]] = []

    for ins in insurers:
        raw_comp = _to_decimal(ins.get("comp", 0))
        if input_mode == "inclusive":
            comp_incl = round_inr(raw_comp)
            comp_base = round_inr(raw_comp / gst_multiplier) if gst_multiplier > 0 else comp_incl
        else:
            comp_base = round_inr(raw_comp)
            comp_incl = round_inr(raw_comp * gst_multiplier)
        comp_gst = comp_incl - comp_base

        addon_breakdown: dict[str, dict[str, int]] = {}
        addons_base_sum = 0
        addons_gst_sum = 0
        addons_incl_sum = 0

        for addon in addons:
            key = addon["key"]
            enabled = bool(addon.get("enabled", True))
            raw_val = _to_decimal(ins.get(key, 0))
            if input_mode == "inclusive":
                val_incl = round_inr(raw_val)
                val_base = round_inr(raw_val / gst_multiplier) if gst_multiplier > 0 else val_incl
            else:
                val_base = round_inr(raw_val)
                val_incl = round_inr(raw_val * gst_multiplier)
            val_gst = val_incl - val_base
            addon_breakdown[key] = {
                "base": val_base,
                "gst": val_gst,
                "incl": val_incl,
            }
            if enabled:
                addons_base_sum += val_base
                addons_gst_sum += val_gst
                addons_incl_sum += val_incl

        combo_base = comp_base + addons_base_sum
        combo_gst = comp_gst + addons_gst_sum
        combo_incl = comp_incl + addons_incl_sum

        computed_insurers.append({
            "name": ins.get("name", ""),
            "singleLineName": " ".join(str(ins.get("name", "")).splitlines()).strip(),
            "idv": round_inr(_to_decimal(ins.get("idv", 0))),
            "idvFormatted": format_inr(_to_decimal(ins.get("idv", 0))),
            "comp": {"base": comp_base, "gst": comp_gst, "incl": comp_incl},
            "addons": addon_breakdown,
            "combo": {"base": combo_base, "gst": combo_gst, "incl": combo_incl},
        })

    # Determine best-price insurer
    best_index = 0
    if computed_insurers:
        if best_mode == "manual" and 0 <= manual_best_idx < len(computed_insurers):
            best_index = manual_best_idx
        else:
            best_index = min(
                range(len(computed_insurers)),
                key=lambda i: computed_insurers[i]["combo"]["incl"],
            )

    customer = payload.get("customer") or {}
    ncb_pct = _to_decimal(customer.get("ncbPercent", 25))
    ncb_pct = max(Decimal("0"), min(Decimal("90"), ncb_pct))

    # Days left calculation
    brand = payload.get("brand") or {}
    days_left_text = customer.get("daysLeftText", "")
    if customer.get("autoDaysLeft", True):
        qd = _parse_date(brand.get("quoteDate", ""))
        ed = _parse_date(customer.get("expiryDate", ""))
        if qd and ed:
            delta = (ed.date() - qd.date()).days
            if delta > 1:
                days_left_text = f"{delta} days left"
            elif delta == 1:
                days_left_text = "1 day left"
            elif delta == 0:
                days_left_text = "Expires today"
            else:
                days_left_text = f"Expired {abs(delta)}d ago"

    # NCB savings calculation (pre-NCB base premium * ncb_pct%)
    override = str(customer.get("ncbSavingsOverride", "")).strip()
    ncb_savings = 0
    if override != "":
        ncb_savings = round_inr(_to_decimal(override))
    elif computed_insurers and ncb_pct > 0:
        best_comp_base = Decimal(computed_insurers[best_index]["comp"]["base"])
        ncb_savings = round_inr(best_comp_base * (ncb_pct / (Decimal("100") - ncb_pct)))

    return {
        "gstRate": float(gst_rate),
        "inputMode": input_mode,
        "enabledAddonCount": len(enabled_addon_keys),
        "bestIndex": best_index,
        "daysLeftText": days_left_text,
        "ncbSavings": ncb_savings,
        "ncbSavingsFormatted": format_inr(ncb_savings),
        "insurers": computed_insurers,
        "engine": "python-decimal-half-up",
    }


class QuoteRequestHandler(BaseHTTPRequestHandler):
    """Serves the single-page UI and JSON calculation endpoints."""

    def log_message(self, format: str, *args: Any) -> None:
        sys.stderr.write(f"[quote-server] {self.address_string()} - {format % args}\n")

    def _send_json(self, data: Any, status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, html_bytes: bytes) -> None:
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html_bytes)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(html_bytes)

    def do_GET(self) -> None:  # noqa: N802
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            if not INDEX_FILE.exists():
                self._send_json({"error": "index.html not found"}, HTTPStatus.NOT_FOUND)
                return
            self._send_html(INDEX_FILE.read_bytes())
        elif path == "/api/default-quote":
            data = default_quote_data()
            self._send_json({"quote": data, "calculated": calculate_quote(data)})
        elif path == "/api/health":
            self._send_json({"status": "ok", "python": sys.version.split()[0]})
        else:
            self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:  # noqa: N802
        path = self.path.split("?", 1)[0]
        if path == "/api/calculate":
            length = int(self.headers.get("Content-Length", "0") or 0)
            raw = self.rfile.read(length) if length > 0 else b"{}"
            try:
                payload = json.loads(raw.decode("utf-8"))
            except json.JSONDecodeError as exc:
                self._send_json({"error": f"Invalid JSON: {exc}"}, HTTPStatus.BAD_REQUEST)
                return
            self._send_json(calculate_quote(payload))
        else:
            self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)


def main() -> None:
    port = DEFAULT_PORT
    server = ThreadingHTTPServer(("0.0.0.0", port), QuoteRequestHandler)
    print(f"Car Insurance Renewal Quote Generator running at http://localhost:{port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
