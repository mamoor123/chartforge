# Contributing to ChartForge

Thanks for your interest in contributing! 🔥

## Getting Started

```bash
git clone https://github.com/mamoor123/chartforge.git
cd chartforge
pip install -r requirements.txt
streamlit run app.py
```

## How to Contribute

### 🐛 Report Bugs
Open an issue with steps to reproduce, Python version, and screenshots.

### ✨ Suggest Features
Open an issue with the `enhancement` label.

### 🔧 Submit Code
1. Fork & clone
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make changes
4. Run tests: `pytest tests/`
5. Commit: `git commit -m "Add: description"`
6. Push & open a Pull Request

## Adding New Chart Types

1. Add the type to `CHART_TYPES` dict
2. Add rendering logic in `build_chart()`
3. Update column selection UI in sidebar
4. Add tests
5. Update README

## Code Style
- PEP 8
- Type hints where possible
- Docstrings for new functions
