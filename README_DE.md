# Oil Market Streaming Dashboard 🛢️

Ein professionelles Portfolio-Projekt, das mit **Streamlit** und **Python** entwickelt wurde und den Zusammenhang zwischen Rohöl-Benchmark-Preisen (Brent/WTI) und großen Energieaktien analysiert.

---

## 🎯 Projektziel

Die Anwendung demonstriert praxisnahe Data-Engineering- und Analysefähigkeiten:

| Kompetenzbereich | Demonstration |
|---|---|
| **Data Engineering** | Abrufen, Ausrichten und Bereinigen von Zeitreihendaten via Yahoo Finance |
| **Quantitative Analyse** | Korrelationsanalyse, Lag-Analyse, gleitende Durchschnitte, OLS-Regression |
| **Datenvisualisierung** | Interaktive Plotly-Charts in einem Streamlit-Dashboard |
| **Softwarearchitektur** | Modularer, gut dokumentierter und leicht erweiterbarer Code |

---

## 📦 Tech-Stack

| Bibliothek | Verwendungszweck |
|---|---|
| `streamlit` | Interaktives Web-Dashboard |
| `yfinance` | Abruf historischer Marktdaten |
| `pandas` | Datenverarbeitung und Zeitreihen-Ausrichtung |
| `numpy` | Numerische Berechnungen |
| `plotly` | Interaktive Visualisierungen |

---

## ✨ Features

- **Dynamisches Datenladen** – Beliebiger Zeitraum und frei wählbare Aktien
- **Preisverlauf** – Überlagerte Liniendiagramme; optionale Normalisierung auf Basis 100
- **Korrelationsanalyse** – Pearson-Korrelationsmatrix (Heatmap) und rollierende Korrelation
- **Lag-Analyse** – Erkennung, ob der Ölpreis der Aktie vor- oder nachläuft (Slider-gesteuert)
- **Gleitende Durchschnitte** – 7- und 30-Tage-SMA (konfigurierbar)
- **Scatter / Regression** – Tagesrendite-Streudiagramm mit OLS-Trendlinie
- **Kennzahlen** – Durchschnittspreis, Standardabweichung, Gesamtrendite je Asset

---

## 🚀 Schnellstart

```bash
# 1. Repository klonen
git clone https://github.com/Neven77/oil-market-streaming-dashboard.git
cd oil-market-streaming-dashboard

# 2. Virtuelle Umgebung erstellen und aktivieren
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

# 3. Abhängigkeiten installieren
pip install -r requirements.txt

# 4. Dashboard starten
streamlit run app.py
```

Öffne <http://localhost:8501> im Browser.

---

## 🏗️ Projektstruktur

```
oil-market-streaming-dashboard/
├── app.py                     ← Streamlit-Einstiegspunkt
├── requirements.txt
├── README.md
├── README_DE.md
└── src/
    ├── data/
    │   └── data_loader.py     ← Datenabruf (yfinance; erweiterbar)
    ├── analysis/
    │   ├── correlation.py     ← Pearson-Korrelation, rollierende Korrelation
    │   └── lag_analysis.py    ← Lag-/Lead-Analyse über Renditezeitreihen
    ├── visualization/
    │   └── charts.py          ← Plotly-Chart-Builder
    └── utils/
        └── helpers.py         ← Normalisierung, gleitende Durchschnitte, Statistiken
```

---

## 📊 Datenquellen

- **Brent Crude** (`BZ=F`) und **WTI Crude** (`CL=F`) Futures via Yahoo Finance
- **ExxonMobil** (`XOM`), **Chevron** (`CVX`), **Shell** (`SHEL`), **Occidental** (`OXY`)

---

## 🔌 Datenschicht erweitern

Die Datenschicht verwendet eine abstrakte Basisklasse `BaseDataLoader`. Um eine andere Datenquelle (z. B. Alpha Vantage, Quandl oder eine proprietäre API) einzubinden:

1. Unterklasse von `BaseDataLoader` in `src/data/data_loader.py` erstellen.
2. Methode `fetch_price_series(ticker, start_date, end_date) -> pd.Series` implementieren.
3. Instanz des eigenen Loaders an `load_all_data(..., loader=MeinLoader())` übergeben.

---

## 📌 Portfolio-Begründung

Dieses Projekt wurde entwickelt, um zu zeigen, wie Data-Engineering-Grundlagen und analytisches Denken auf reale Finanzdaten angewendet werden können. Der Zusammenhang zwischen Ölpreisen und Energieaktien ist ein bekanntes makroökonomisches Phänomen und bietet einen überzeugenden, praxisnahen Anwendungsfall jenseits einfacher Beispielprojekte.

---

## 📝 Lizenz

[MIT](LICENSE)
