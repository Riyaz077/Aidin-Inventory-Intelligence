<div align="center">

# AIDIN

### AI Inventory & Demand Intelligence

**Turn your sales and stock CSVs into demand forecasts, reorder recommendations, and supply-chain risk simulations.**

![Python](https://img.shields.io/badge/Python-3.9%2B-d4af37?style=for-the-badge&logo=python&logoColor=white&labelColor=0a1020)
![Streamlit](https://img.shields.io/badge/Streamlit-App-4fd1c5?style=for-the-badge&logo=streamlit&logoColor=white&labelColor=0a1020)
![Plotly](https://img.shields.io/badge/Plotly-Charts-8b5cf6?style=for-the-badge&logo=plotly&logoColor=white&labelColor=0a1020)
![Pandas](https://img.shields.io/badge/Pandas-Data-d4af37?style=for-the-badge&logo=pandas&logoColor=white&labelColor=0a1020)

[Quick start](#quick-start) · [Use your own data](#use-your-own-data) · [Pages](#pages) · [How it works](#how-it-works) · [Deploy](#deploy) · [Troubleshooting](#troubleshooting)

</div>

---

## Overview

AIDIN is a dark-themed Streamlit dashboard for inventory and demand planning. Upload a demand history and an inventory snapshot from the sidebar, and AIDIN cleans the data, estimates anything you left out, and gives you inventory health KPIs, demand forecasts with confidence bands, purchase order recommendations, supplier scorecards, and a scenario simulator for demand spikes, supplier delays, and capacity limits.

No data on hand? The app starts with built-in demo data, so every page works the moment you launch it.

## Highlights

| | |
|---|---|
| **Bring your own data** | Upload demand, inventory, and supplier CSVs from the sidebar. Column names are detected automatically and can be remapped. |
| **Smart defaults** | Missing safety stock, reorder points, lead times, and forecasts are estimated from your demand history. |
| **Inventory health** | Live KPIs for reorder coverage, forecast accuracy, stockout exposure, and excess inventory. |
| **Forecasting** | Ensemble forecast with a confidence band and per-product error (MAPE) comparison. |
| **Replenishment** | Recommended order quantities and urgency per SKU, with a one-click CSV download. |
| **Risk simulation** | Stress-test demand shocks, supplier delays, and warehouse capacity over 30 to 180 days. |
| **Supplier intelligence** | OTIF, lead time, quality, and cost combined into a ranked scorecard. |
| **Procurement assistant** | Identifies the SKU with the largest gap to reorder point and drafts a purchase order. |
| **Landing page** | A static `index.html` that previews and validates CSVs in the browser before you open the app. |

## Quick start

```bash
# 1. Clone or download the project, then enter the folder
cd aidin

# 2. (Recommended) create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch
streamlit run app.py
```

The app opens at `http://localhost:8501`.

## Use your own data

Open the sidebar and upload files under **Your data**. Use **Download CSV templates** in the sidebar if you want a ready-made starting point.

| File | Required columns | Optional columns |
|------|------------------|------------------|
| **Demand history** | `date`, `product`, `quantity` | `forecast` |
| **Inventory snapshot** | `product`, `on_hand` | `reorder_point`, `safety_stock`, `unit_cost`, `supplier`, `lead_time` |
| **Suppliers** | `supplier`, `otif`, `avg_lead_time` | `quality_score`, `cost_index` |

The demand and inventory files are both needed to switch from demo data to your data. The suppliers file is optional, but the Suppliers page needs it.

### Example files

**Demand history**
```csv
date,product,quantity
2026-01-01,Aurora Pro,412
2026-01-02,Aurora Pro,398
2026-01-01,Nimbus Lite,287
```

**Inventory snapshot**
```csv
product,on_hand,reorder_point,safety_stock,unit_cost,supplier
Aurora Pro,540,310,90,42.50,Nordwind
Nimbus Lite,120,260,70,18.75,Kairos
```

**Suppliers**
```csv
supplier,otif,avg_lead_time,quality_score,cost_index
Nordwind,0.94,8.5,96,1.02
Kairos,0.82,14,88,0.94
```

### Automatic column detection

Headers are matched after lowercasing and replacing spaces and symbols with underscores, so `Order Date` and `order-date` both work. Examples of recognized names:

| Field | Recognized headers (examples) |
|-------|-------------------------------|
| Date | `date`, `order_date`, `sale_date`, `invoice_date`, `day`, `timestamp`, `period` |
| Product | `product`, `sku`, `item`, `item_name`, `product_id`, `material`, `part` |
| Quantity | `quantity`, `qty`, `units`, `units_sold`, `demand`, `sales`, `actual` |
| On hand | `on_hand`, `stock`, `inventory`, `qty_on_hand`, `current_stock` |
| Supplier | `supplier`, `vendor`, `supplier_name`, `vendor_name` |
| OTIF | `otif`, `otif_rate`, `on_time_in_full`, `on_time_rate` |

If a header isn't recognized, open the **Map columns** panel under the upload and pick the right column. Required fields are marked with `*`.

### How your data is cleaned

- Rows with invalid dates or non-numeric quantities are dropped.
- Negative quantities are set to zero.
- Multiple rows for the same product and date are summed.
- Multiple inventory rows for the same product (for example, several warehouses) are summed for on-hand stock.
- OTIF given as a percentage (for example `92`) is converted to a rate (`0.92`). Quality scores given as fractions are scaled to 0 to 100.
- Product names are matched exactly after trimming spaces, so make sure they are spelled the same in both files.

### What is estimated when columns are missing

| Missing | Estimate |
|---------|----------|
| Forecast | One-step-ahead exponential smoothing of prior actuals (span of 14 days) |
| Lead time | Supplier average lead time if a suppliers file is uploaded, otherwise 7 days |
| Safety stock | `1.65 × daily demand std. dev. × √lead time` (about a 95% service level) |
| Reorder point | `average daily demand × lead time + safety stock` |
| Unit cost | `1.00`, so dollar figures equal units until you supply costs |
| Supplier (in inventory) | `Unassigned` |
| Quality score / cost index | `90` and `1.0` |

The sidebar tells you which values were estimated.

## Pages

| Page | What you get |
|------|--------------|
| **Command Center** | Four KPIs, demand versus forecast chart, inventory health by SKU, an operational brief for the most urgent SKU, and a data summary. |
| **Demand Forecasting** | Per-product actuals, ensemble forecast and confidence band, plus MAPE for the base forecast, 14-day average, and ensemble. |
| **Replenishment** | Recommended orders and urgency for every SKU, order value allocation, and a CSV download. |
| **Risk & Simulation** | Baseline versus shock scenario against total safety stock, with service-level risk, days below safety stock, and capital at risk. Controls are in the sidebar. |
| **Suppliers** | Lead time versus OTIF bubble chart (size is quality, color is cost index) and a ranked scorecard. |
| **Procurement Assistant** | Finds the SKU with the largest gap to reorder point and drafts a purchase order with quantity, supplier, and estimated cost. |

## How it works

| Metric | Definition |
|--------|------------|
| Forecast accuracy | `100 − MAPE`, where MAPE is calculated over days with positive actual demand |
| Stock status | **Critical** below the reorder point, **Watch** below 1.35× the reorder point, otherwise **Healthy** |
| Stockout exposure | `Σ max(0, reorder point − on hand) × unit cost` |
| Excess inventory | Value of stock above the order-up-to level (1.6× reorder point) |
| Recommended order | `max(0, 1.6 × reorder point − on hand)` |
| Urgency | **Expedite** below 80% of the reorder point, **Order now** below the reorder point, otherwise **Monitor** |
| Ensemble forecast | 55% base forecast plus 45% of the prior 14-day average. The band spans −14% to +16% around the ensemble. |
| Supplier score | `OTIF × 40 + lead-time score × 30 + quality × 30`, where the lead-time score is `100 − 3 × days`, limited to 0 to 100 |
| Service-level risk | `(demand shock + 2.4 × delay days + gap from 100% capacity) × 0.9`, limited to 0 to 100 |

## Project structure

```
aidin/
├── app.py                  # Streamlit app: data upload, cleaning, and all pages
├── index.html              # Static landing page with in-browser CSV preview
├── requirements.txt        # Python dependencies
├── README.md
├── .streamlit/
│   └── config.toml         # Dark theme with gold accent
└── assets/                 # Optional: favicon.png (app) and favicon.ico (landing page)
```

## Tech stack

- **Streamlit** for the app and sidebar uploads
- **Pandas and NumPy** for cleaning, aggregation, and estimation
- **Plotly** for interactive charts
- **Vanilla HTML, CSS, and JavaScript** for the landing page

## Landing page

Open `index.html` in any browser. The **Upload CSV** button opens a sidebar where you can drop in your files to check that the required columns are present and preview the first rows. Files are read locally in your browser and are never uploaded. To run the analysis, launch the Streamlit app and upload the same files there.

## Deploy

**Streamlit Community Cloud**

1. Push the project to a GitHub repository, including `requirements.txt` and `.streamlit/config.toml`.
2. Create a new app at [share.streamlit.io](https://share.streamlit.io) and choose the repository.
3. Set the main file to `app.py` and deploy.

**Static landing page**

Host `index.html` on GitHub Pages, Netlify, or any static host.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Still seeing "Demo data" after uploading | Both the demand and inventory files are required. Check the sidebar for a warning or error. |
| "Map the required columns" error | Open the Map columns panels and select the matching column for each field marked `*`. |
| "No product names match" error | Product names must be spelled identically in the demand and inventory files. |
| Dollar figures look like unit counts | Add a `unit_cost` column to the inventory file. |
| Suppliers page asks for a file | Upload a suppliers CSV with `supplier`, `otif`, and `avg_lead_time`. |
| Dates are misread | Use an unambiguous format such as `YYYY-MM-DD`. |
| Charts or widgets look light-themed | Make sure `.streamlit/config.toml` is in the project folder next to `app.py`. |

## Current scope

AIDIN is a planning and decision-support tool built on transparent, rule-based calculations. A few things to know:

- The forecast is a smoothed baseline and ensemble, not a trained ML model. Supply your own forecast column to evaluate an external model.
- The Risk & Simulation page is a simplified scenario model for comparing relative impact, not a full discrete-event simulation.
- The Procurement Assistant is rule-based, and the approval queue and "Generate approval-ready POs" button are illustrative placeholders for a real approval workflow.
- Uploaded data is processed in your session and is not stored by the app.

## Credits

Designed and Developed by **Mohamed Riyaz S.**
