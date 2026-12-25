# Car Insurance Renewal Quote Card Builder

A single-page HTML/CSS/JS application powered by a zero-dependency **Python 3** backend (`app.py`) for generating high-resolution car insurance renewal quote cards.

## Features
- **Left-side editor form** to edit every field: branding, custom logo upload, customer/vehicle details, expiry date, NCB %, GST rate, 2–6 insurers, add-on labels & toggles, callout boxes, CTA banner, disclaimer, and footer.
- **Automatic 18% GST & Combo Total calculation** powered by Python's `Decimal` (`ROUND_HALF_UP`) via `/api/calculate`, with instant local-engine parity fallback if opened offline as a static HTML file.
- **Input mode toggle**: enter **Pre-GST Base** (auto-adds 18% GST) or **GST-Inclusive Final** (shows base breakdown).
- **Best Price detection**: automatically highlights the lowest combo premium column with the gold ribbon badge and accent rows (or pick manually).
- **Live right-side preview** scaled cleanly to fit any viewport.
- **High-res PNG export** (`2×`, `3×`, `4×` up to `3412 × 5120 px`) using a pure HTML5 Canvas renderer — zero external CDN dependencies.

## Run with Python

```bash
cd car-insurance-quote
python3 app.py
```

Open **http://localhost:8080** in your browser.
(To change the port, run `PORT=5000 python3 app.py`.)

## API Endpoints
- `GET /` — Serves the single-page `index.html` app
- `GET /api/default-quote` — Returns the default sample quote and calculated totals
- `POST /api/calculate` — Computes GST, combo totals, days remaining, NCB savings, and best-price winner
- `GET /api/health` — Returns server status and Python version
