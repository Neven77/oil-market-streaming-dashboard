# Oil Market Streaming Dashboard 🛢️

Ein professionelles Portfolio-Projekt mit Streamlit und Python zur Analyse des Zusammenhangs zwischen Rohoel-Benchmark-Preisen (Brent/WTI) und grossen Energieaktien.

---

## 🎯 Projektziel

Die Anwendung demonstriert praxisnahe Data-Engineering- und Analysefaehigkeiten:

| Kompetenzbereich | Demonstration |
|---|---|
| **Data Engineering** | Abrufen, Ausrichten und Bereinigen von Zeitreihendaten via Yahoo Finance |
| **Quantitative Analyse** | Korrelationsanalyse, Lag-Analyse, gleitende Durchschnitte, lineare Regression |
| **Datenvisualisierung** | Interaktive Plotly-Charts in einem Streamlit-Dashboard |
| **Softwarearchitektur** | Modularer, gut dokumentierter und leicht erweiterbarer Code |

---

## 📦 Tech-Stack

| Bibliothek | Verwendungszweck |
|---|---|
| streamlit | Interaktives Web-Dashboard |
| yfinance | Abruf historischer Marktdaten |
| pandas | Datenverarbeitung und Zeitreihen-Ausrichtung |
| numpy | Numerische Berechnungen |
| plotly | Interaktive Visualisierungen |

---

## ✨ Features

- **Dynamisches Datenladen** - Beliebiger Zeitraum und frei waehlbare Aktien
- **Preisverlauf** - Ueberlagerte Liniendiagramme; optionale Normalisierung auf Basis 100
- **Korrelationsanalyse** - Pearson-Korrelationsmatrix (Heatmap) und rollierende Korrelation
- **Lag-Analyse** - Erkennung, ob der Oelpreis der Aktie vor- oder nachlaeuft (slider-gesteuert)
- **Gleitende Durchschnitte** - 7- und 30-Tage-SMA
- **Scatter / Regression** - Tagesrendite-Streudiagramm mit linearer Trendlinie
- **Kennzahlen** - Durchschnittspreis, Standardabweichung, Gesamtrendite je Asset

---

## 🚀 Schnellstart

```bash
# 1. Virtuelle Umgebung erstellen
python -m venv .venv

# 2. Umgebung aktivieren
# Windows PowerShell:
.venv\Scripts\Activate.ps1

# 3. Abhaengigkeiten installieren
pip install -r requirements.txt

# 4. Dashboard starten
streamlit run app.py
```

Oeffne http://localhost:8501 im Browser.

---

## 🏗️ Projektstruktur

```text
oil-market-streaming-dashboard/
|- app.py
|- requirements.txt
|- README.md
|- README_DE.md
`- src/
   |- data/
   |  `- data_loader.py
   |- analysis/
   |  |- correlation.py
   |  `- lag_analysis.py
   |- visualization/
   |  `- charts.py
   `- utils/
      `- helpers.py
```

---

## 📊 Datenquellen

- Brent Crude (BZ=F) und WTI Crude (CL=F) Futures via Yahoo Finance
- ExxonMobil (XOM), Chevron (CVX), Shell (SHEL), Occidental (OXY)

---

## 🔌 Datenschicht erweitern

Die Datenschicht verwendet eine abstrakte Basisklasse BaseDataLoader.

Um eine andere Datenquelle (z. B. Alpha Vantage, Quandl oder eine proprietaere API) einzubinden:

1. Neue Unterklasse von BaseDataLoader in [src/data/data_loader.py](src/data/data_loader.py) erstellen.
2. Methode fetch_price_series(symbol, start_date, end_date) implementieren.
3. Den Loader in load_market_data(..., loader=MeinLoader()) uebergeben.

---

## 📌 Portfolio-Begruendung

Dieses Projekt wurde entwickelt, um zu zeigen, wie Data-Engineering-Grundlagen und analytisches Denken auf reale Finanzdaten angewendet werden koennen. Der Zusammenhang zwischen Oelpreisen und Energieaktien ist ein bekanntes makrooekonomisches Phaenomen und bietet einen ueberzeugenden, praxisnahen Anwendungsfall.

---

## 📝 Lizenz

[MIT](LICENSE)
