# Oil Market Streaming Dashboard 🛢️

A professional portfolio project built with Streamlit and Python to analyze the relationship between crude-oil benchmark prices (Brent/WTI) and major energy stocks.

---

## 🎯 Project Goal

The application demonstrates end-to-end data-engineering and analytical skills:

| Skill area | What is shown |
|---|---|
| **Data Engineering** | Fetching, aligning, and cleaning time-series data from Yahoo Finance |
| **Quantitative Analysis** | Correlation analysis, lag analysis, moving averages, OLS regression |
| **Data Visualisation** | Interactive Plotly charts embedded in a Streamlit dashboard |
| **Software Architecture** | Modular, well-documented, easily extensible codebase |

---

## 📦 Tech Stack

| Library | Purpose |
|---|---|
| `streamlit` | Interactive web dashboard |
| `yfinance` | Historical market data retrieval |
| `pandas` | Data manipulation and time-series alignment |
| `numpy` | Numerical computations |
| `plotly` | Interactive visualisations |

---

## ✨ Features

- **Dynamic data loading** – Choose any date range and any combination of stocks
- **Price history** – Overlaid line charts; optional normalisation to base 100
- **Correlation analysis** – Pearson correlation matrix (heatmap) and rolling correlation over time
- **Lag analysis** – Identify whether the oil price leads or lags each stock (slider-controlled max lag)
- **Moving averages** – 7-day and 30-day SMAs (configurable)
- **Scatter / regression** – Daily-return scatter with OLS trend line
- **Key metrics** – Mean price, standard deviation, total return per asset

---

## 🚀 Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/Neven77/oil-market-streaming-dashboard.git
cd oil-market-streaming-dashboard

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the dashboard
streamlit run app.py
```

Open <http://localhost:8501> in your browser.

---

## 🏗️ Project Structure

```
oil-market-streaming-dashboard/
├── app.py                     ← Streamlit dashboard entry point
├── requirements.txt
├── README.md
├── README_DE.md
└── src/
    ├── data/
    │   └── data_loader.py     ← Data fetching (yfinance; extensible)
    ├── analysis/
    │   ├── correlation.py     ← Pearson correlation, rolling correlation
    │   └── lag_analysis.py    ← Lag / lead analysis using return series
    ├── visualization/
    │   └── charts.py          ← Plotly chart builders
    └── utils/
        └── helpers.py         ← Normalisation, moving averages, lag labels
```

---

## 📊 Data Sources

- **Brent Crude** (`BZ=F`) and **WTI Crude** (`CL=F`) futures via Yahoo Finance
- **ExxonMobil** (`XOM`), **Chevron** (`CVX`), **Shell** (`SHEL`), **Occidental** (`OXY`)

---

## 🔌 Extending the Data Layer

The data layer uses a `BaseDataLoader` abstract class.  To plug in a different
data source (e.g. Alpha Vantage, Quandl, or a proprietary API):

1. Subclass BaseDataLoader in [src/data/data_loader.py](src/data/data_loader.py).
2. Implement fetch_price_series(symbol, start_date, end_date) -> pd.Series.
3. Pass an instance of your loader to load_market_data(..., loader=MyLoader()).

---

## 📌 Portfolio Rationale

This project was created to demonstrate how data-engineering fundamentals and
analytical thinking apply to real-world financial data.  The oil–equity
relationship is a well-known macro-economic dynamic and provides a compelling,
business-relevant use case that goes beyond a simple "hello world" application.

---

## 📝 Licence

[MIT](LICENSE)
