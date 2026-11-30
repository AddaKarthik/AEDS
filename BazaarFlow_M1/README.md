# BazaarFlow — Python + Streamlit

**Smart Marketplace Search and Real-Time Analytics System**  
AEDS · Milestone 1 · Sessions 1–6

## Run on Windows

1. Install Python 3.10 or newer from https://www.python.org/downloads/ .
2. During installation, tick **Add Python to PATH**.
3. Extract the complete ZIP file.
4. Open the `BazaarFlow_M1` folder.
5. Double-click `OPEN_DASHBOARD.bat`.
6. On the first run, the launcher installs Streamlit, Pandas and NumPy. Keep the Command Prompt open.
7. Streamlit opens the dashboard in your browser. Stop it with `Ctrl+C` in the Command Prompt.

## Run manually

Open Command Prompt in this folder and run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If `python` is not recognised, try:

```bash
py -3 -m pip install -r requirements.txt
py -3 -m streamlit run app.py
```

## Features

- Overview dashboard with catalogue and activity metrics
- Product catalogue with category, keyword and stock filters
- Stock editing with product version increments
- Exact search and filter execution timing
- AEDS Sessions 1–6 interactive algorithm experiments:
  1. Linear scan, correctness and computational cost models
  2. Memory layout, branch and vectorisation timing
  3. Dynamic array doubling and amortised analysis
  4. Fingerprint candidate generation and exact duplicate verification
  5. Profile-guided text normalisation
  6. Scan versus sorted price index
- Event analytics with time series and product activity
- Project evidence tabs for the milestone notes and schema
- CSV export from the catalogue view

## Data

- `data/products_20.csv`: curated hand-trace fixture
- `data/products_1000.csv`: 1,000-record synthetic catalogue
- `data/events_360.csv`: seeded event records
- `data/schema.json`: field definitions

All data is synthetic and local. This is a course prototype, not a production marketplace. No payments, external APIs or real customer data are used.
