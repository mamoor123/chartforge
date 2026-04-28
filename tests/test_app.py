"""Unit tests for ChartForge core functions."""

import io
import json
import pytest
import pandas as pd
import numpy as np


# ── Pure functions extracted for testing ──

def load_data(file_bytes: bytes, filename: str) -> pd.DataFrame:
    ext = filename.rsplit(".", 1)[-1].lower()
    if ext == "csv":
        try:
            return pd.read_csv(io.BytesIO(file_bytes))
        except UnicodeDecodeError:
            return pd.read_csv(io.BytesIO(file_bytes), encoding="latin-1")
    elif ext in ("xlsx", "xls"):
        return pd.read_excel(io.BytesIO(file_bytes), engine="openpyxl")
    elif ext == "json":
        data = json.loads(file_bytes.decode("utf-8"))
        if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
            return pd.DataFrame(data)
        else:
            return pd.json_normalize(data)
    elif ext == "parquet":
        return pd.read_parquet(io.BytesIO(file_bytes))
    elif ext == "tsv":
        return pd.read_csv(io.BytesIO(file_bytes), sep="\t")
    else:
        raise ValueError(f"Unsupported: {ext}")


PALETTES = {
    "Vibrant": ["#667eea", "#764ba2", "#f093fb", "#f5576c", "#4facfe"],
    "Corporate": ["#264653", "#2a9d8f", "#e9c46a", "#f4a261", "#e76f51"],
}

CHART_TYPES = {
    "📊 Bar": "bar",
    "📈 Line": "line",
    "🔵 Scatter": "scatter",
    "🥧 Pie": "pie",
    "🍩 Donut": "donut",
    "📊 Stacked Bar": "stacked_bar",
    "📉 Area": "area",
    "📊 Grouped Bar": "grouped_bar",
    "🔥 Heatmap": "heatmap",
    "📦 Box": "box",
    "📊 Histogram": "histogram",
}


# ── Tests ──

class TestLoadData:
    def test_csv(self):
        csv_data = b"a,b,c\n1,2,3\n4,5,6\n"
        df = load_data(csv_data, "test.csv")
        assert len(df) == 2
        assert list(df.columns) == ["a", "b", "c"]

    def test_json(self):
        json_data = json.dumps([{"x": 1, "y": 2}, {"x": 3, "y": 4}]).encode()
        df = load_data(json_data, "test.json")
        assert len(df) == 2
        assert "x" in df.columns

    def test_tsv(self):
        tsv_data = b"name\tage\nAlice\t30\nBob\t25\n"
        df = load_data(tsv_data, "test.tsv")
        assert len(df) == 2
        assert "name" in df.columns

    def test_unsupported(self):
        with pytest.raises(ValueError, match="Unsupported"):
            load_data(b"hello", "test.xyz")

    def test_csv_encoding_fallback(self):
        # Latin-1 encoded CSV
        csv_data = "name,desc\ncafé,résumé\n".encode("latin-1")
        df = load_data(csv_data, "test.csv")
        assert len(df) == 1


class TestChartTypes:
    def test_all_types_defined(self):
        assert len(CHART_TYPES) == 11
        assert "bar" in CHART_TYPES.values()
        assert "line" in CHART_TYPES.values()
        assert "heatmap" in CHART_TYPES.values()

    def test_palettes_have_colors(self):
        for name, colors in PALETTES.items():
            assert len(colors) >= 5
            for c in colors:
                assert c.startswith("#")


class TestDataProcessing:
    def test_numeric_detection(self):
        df = pd.DataFrame({"name": ["a", "b"], "value": [1, 2], "price": [1.5, 2.5]})
        numeric = list(df.select_dtypes(include=[np.number]).columns)
        assert "value" in numeric
        assert "price" in numeric
        assert "name" not in numeric

    def test_categorical_detection(self):
        df = pd.DataFrame({"city": ["NYC", "LA"], "pop": [8000000, 4000000]})
        cat = list(df.select_dtypes(include=["object", "category"]).columns)
        assert "city" in cat
        assert "pop" not in cat

    def test_value_counts(self):
        df = pd.DataFrame({"color": ["red", "blue", "red", "green", "red"]})
        vc = df["color"].value_counts()
        assert vc.iloc[0] == 3  # red appears 3 times
        assert len(vc) == 3

    def test_correlation(self):
        df = pd.DataFrame({"a": [1, 2, 3, 4, 5], "b": [2, 4, 6, 8, 10]})
        corr = df.corr()
        assert abs(corr.loc["a", "b"] - 1.0) < 0.001  # perfect correlation
