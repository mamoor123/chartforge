# 🔥 ChartForge — Publication-Quality Chart Generator

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-FF4B4B.svg)](https://streamlit.io)

> Upload data → pick chart type → customize style → export PNG/SVG/HTML

---

## ✨ Features

- 📊 **11 Chart Types** — Bar, Line, Scatter, Pie, Donut, Stacked Bar, Grouped Bar, Area, Heatmap, Box, Histogram
- 🎨 **5 Color Palettes** — Vibrant, Corporate, Pastel, Neon, Monochrome
- 📐 **Multiple Themes** — plotly_white, plotly_dark, ggplot2, seaborn, simple_white
- 📸 **Export** — PNG, SVG, and interactive HTML downloads
- 📁 **Multi-Format** — CSV, Excel, JSON, Parquet, TSV support
- 🔢 **Auto-Detection** — Numeric vs categorical columns detected automatically
- 📈 **Quick Stats** — Instant descriptive statistics for numeric columns
- 🌙 **Dark Mode** — Automatic theme support
- ⚡ **Fast** — Plotly rendering with kaleido export engine

---

## 📸 Screenshots

| Chart Gallery | Data Upload | Export Options |
|:---:|:---:|:---:|
| ![Charts](https://via.placeholder.com/400x250/f97316/ffffff?text=11+Chart+Types) | ![Upload](https://via.placeholder.com/400x250/ef4444/ffffff?text=Multi-Format+Upload) | ![Export](https://via.placeholder.com/400x250/ec4899/ffffff?text=PNG+SVG+HTML) |

---

## 🚀 Quick Start

```bash
# Clone & install
git clone https://github.com/mamoor123/chartforge.git
cd chartforge
pip install -r requirements.txt

# Run
streamlit run app.py
```

Open `http://localhost:8501`.

---

## 🐳 Deployment

### Docker

```bash
docker build -t chartforge .
docker run -p 8501:8501 chartforge
```

### Streamlit Cloud

1. Push to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Deploy

### HuggingFace Spaces

1. Create a Space → select **Streamlit**
2. Push code → auto-deploys

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────┐
│              Streamlit UI                    │
│  ┌──────────┐  ┌──────────────────────────┐ │
│  │ Sidebar   │  │  Chart Display          │ │
│  │ - Upload  │  │  - Plotly rendering     │ │
│  │ - Config  │  │  - Export buttons       │ │
│  │ - Style   │  │  - Quick stats          │ │
│  └────┬─────┘  └──────────┬──────────────┘ │
│       │                    │                │
│  ┌────▼────────────────────▼──────────────┐ │
│  │           Chart Engine                  │ │
│  │  11 types × 5 palettes × 5 themes     │ │
│  │  Plotly + kaleido export               │ │
│  └────────────────────────────────────────┘ │
└──────────────────────────────────────────────┘
```

---

## 📊 Chart Types

| Type | Best For |
|------|----------|
| 📊 Bar | Comparing categories |
| 📈 Line | Trends over time |
| 🔵 Scatter | Correlations |
| 🥧 Pie | Proportions |
| 🍩 Donut | Proportions (modern) |
| 📊 Stacked Bar | Part-to-whole over time |
| 📊 Grouped Bar | Multi-series comparison |
| 📉 Area | Cumulative trends |
| 🔥 Heatmap | Correlation matrices |
| 📦 Box | Distribution + outliers |
| 📊 Histogram | Frequency distribution |

---

## 📁 Supported File Types

| Format | Extension | Notes |
|--------|-----------|-------|
| CSV | `.csv` | Auto-detect encoding |
| Excel | `.xlsx`, `.xls` | Requires openpyxl |
| JSON | `.json` | Auto-flatten nested |
| Parquet | `.parquet` | Requires pyarrow |
| TSV | `.tsv` | Tab-separated |

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| UI | [Streamlit](https://streamlit.io) |
| Data | [Pandas](https://pandas.pydata.org) |
| Charts | [Plotly](https://plotly.com/python) |
| Export | [Kaleido](https://github.com/plotly/Kaleido) |
| Arrays | [NumPy](https://numpy.org) |

---

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

```bash
git clone https://github.com/mamoor123/chartforge.git
cd chartforge
pip install -r requirements.txt
pytest tests/
streamlit run app.py
```

---

## 📄 License

MIT — see [LICENSE](LICENSE).

---

<p align="center">
  Built with 🔥 using Streamlit and Plotly
</p>
