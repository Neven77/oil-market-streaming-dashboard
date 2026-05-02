# Changelog

All notable changes to this project will be documented in this file.

## [0.1.0] - 2026-05-02

### Added
- Initial professional portfolio starter architecture with modular folders under src.
- Streamlit dashboard in app.py with sidebar controls for date range, stock selection, normalization, and lag window.
- Data ingestion module using yfinance with oil benchmark and energy stock ticker mappings.
- Analysis modules for return correlations and lag-effect analysis.
- Visualization module with interactive Plotly charts for time series, heatmap, lag plot, moving averages, and regression scatter.
- Utility helpers for normalization, moving average generation, and lag metric formatting.
- requirements.txt with core dependencies.
- README.md in English and README_DE.md in German.
- Project .gitignore for Python and local environment artifacts.

### Changed
- Introduced a pluggable data-loader abstraction (`BaseDataLoader`) with a default Yahoo Finance implementation.
- Added rolling correlation controls and visualization to the Streamlit dashboard.
- Added a key metrics table with average price, standard deviation, and total return per asset.
- Reworked README_DE.md with a more portfolio-focused structure and aligned README.md with the expanded feature set.
- Fixed minor README consistency issues (loader function naming/signature and helper description) and corrected German wording typo.
- Refined README_DE styling to match the expressive English layout (emoji sections and emphasized key terms).
- Reworked stepbystep.md into a structured beginner guide with setup, manual test checklist, and troubleshooting notes.
- Improved stepbystep.md readability with explanatory text per step and proper umlaut spelling.
