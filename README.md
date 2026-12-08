# BazaarFlow — Python + Streamlit

**Smart Marketplace Search and Real Time Analytics System**  
AEDS · Milestones 1 and 2 · **Sessions 1–12**

## Run on Windows
1. Install Python 3.10 or newer and enable **Add Python to PATH**.
2. Extract the complete ZIP.
3. Open `BazaarFlow_M1`.
4. Double-click `OPEN_DASHBOARD.bat`.
5. On first run, required packages are installed. Keep the Command Prompt open while using the app.

## Run manually
```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Features
- Product catalogue, stock editing, exact search and filters
- Event analytics and CSV export
- Interactive AEDS algorithm lab with **Sessions 1–12**
- Sessions 1–12: computational models, hardware-aware performance, amortised analysis, fingerprints, profiling, sorted indexes and batch queries
- Sessions 7–12: Fenwick/lazy segment trees, persistent snapshots, suffix arrays/LCP, suffix automata, HLD/category paths, dynamic-forest trace, Mo's algorithm and sorted-block decomposition
- Session evidence files `L01_T01.md` through `L12_T12.md`
- `artifacts/M2_Sessions_07_to_12.md` milestone summary

## Data
- `data/products_20.csv`: curated hand-trace fixture
- `data/products_1000.csv`: 1,000-record synthetic catalogue
- `data/events_360.csv`: seeded event records
- `data/schema.json`: field definitions

All data is synthetic and local. This is a course prototype, not a production marketplace.
