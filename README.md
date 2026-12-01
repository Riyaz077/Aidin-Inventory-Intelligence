# AIDIN - AI Inventory & Demand Intelligence

## Run
```
pip install -r requirements.txt
streamlit run app.py
```

## Use your own data
Open the sidebar and upload CSV files under **Your data**:

| File | Required columns | Optional columns |
|------|------------------|------------------|
| Demand history | `date`, `product`, `quantity` | `forecast` |
| Inventory snapshot | `product`, `on_hand` | `reorder_point`, `safety_stock`, `unit_cost`, `supplier`, `lead_time` |
| Suppliers (optional) | `supplier`, `otif`, `avg_lead_time` | `quality_score`, `cost_index` |

- Demand and inventory files are both needed to switch from demo data to your data.
- Column names are detected automatically (for example `SKU`, `Qty`, `Order Date`). Use the **Map columns** panels to correct any guess.
- Download ready-made templates from **Download CSV templates** in the sidebar.
- Missing optional values are estimated from your demand history: safety stock (95% service level), reorder point (demand over lead time plus safety stock), and a smoothed baseline forecast. Lead time defaults to 7 days if unknown. Unit cost defaults to 1.00, so dollar figures equal units until you supply costs.
- Duplicate date and product rows are summed. Invalid dates and quantities are dropped.

## Deploy
Push to GitHub, then create a new app on Streamlit Community Cloud with main file `app.py`.

Designed and Developed by Mohamed Riyaz S.
