"""
ChartForge — Publication-Quality Chart Generator
Upload data, customize charts, export PNG/SVG.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import io
import json
import numpy as np
from datetime import datetime

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ChartForge",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Color Palettes ───────────────────────────────────────────────────────────
PALETTES = {
    "Vibrant": ["#667eea", "#764ba2", "#f093fb", "#f5576c", "#4facfe",
                "#43e97b", "#fa709a", "#fee140", "#a18cd1", "#fbc2eb"],
    "Corporate": ["#264653", "#2a9d8f", "#e9c46a", "#f4a261", "#e76f51",
                   "#606c38", "#283618", "#dda15e", "#bc6c25", "#6b705c"],
    "Pastel": ["#a8dadc", "#457b9d", "#1d3557", "#e63946", "#f1faee",
               "#ffd6a5", "#caffbf", "#9bf6ff", "#a0c4ff", "#bdb2ff"],
    "Neon": ["#00f5d4", "#00bbf9", "#9b5de5", "#f15bb5", "#fee440",
             "#00f5d4", "#00bbf9", "#9b5de5", "#f15bb5", "#fee440"],
    "Monochrome": ["#1a1a2e", "#16213e", "#0f3460", "#533483", "#e94560",
                   "#1b262c", "#0f4c75", "#3282b8", "#bbe1fa", "#3282b8"],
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

# ── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .main-header {
        background: linear-gradient(135deg, #f97316 0%, #ef4444 50%, #ec4899 100%);
        padding: 1.5rem 2rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        color: white;
        box-shadow: 0 4px 20px rgba(249, 115, 22, 0.3);
    }
    .main-header h1 { color: white !important; font-size: 2rem; margin: 0; font-weight: 700; }
    .main-header p { color: rgba(255,255,255,0.85); margin: 0.3rem 0 0 0; font-size: 0.95rem; }

    .stat-card {
        background: var(--stat-bg, white);
        border-radius: 12px;
        padding: 1.2rem;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06);
        border: 1px solid var(--stat-border, #eef0f5);
        text-align: center;
        transition: transform 0.2s;
    }
    .stat-card:hover { transform: translateY(-2px); }
    .stat-card .stat-value {
        font-size: 1.8rem; font-weight: 700;
        background: linear-gradient(135deg, #f97316, #ef4444);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .stat-card .stat-label {
        font-size: 0.8rem; color: #8892b0;
        text-transform: uppercase; letter-spacing: 0.5px; margin-top: 0.2rem;
    }

    .section-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, #e2e5f1, transparent);
        margin: 1.5rem 0;
    }

    [data-testid="stSidebar"] {
        background: var(--sidebar-bg, linear-gradient(180deg, #fff7ed 0%, #fef3c7 100%));
    }

    .block-container { padding-top: 2rem; }

    [data-theme="dark"] .stat-card { background: #1e1e2e; border-color: #2e2e42; }
    [data-theme="dark"] .stat-card .stat-label { color: #a0a0b8; }
    [data-theme="dark"] [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16162a 100%);
    }
</style>
""", unsafe_allow_html=True)


# ── Session State ────────────────────────────────────────────────────────────
def init_state():
    defaults = {
        "df": None,
        "filename": None,
        "chart_history": [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


# ── Data Loading ─────────────────────────────────────────────────────────────
def load_data(file_bytes: bytes, filename: str) -> pd.DataFrame:
    """Load data from various file formats."""
    ext = filename.rsplit(".", 1)[-1].lower()
    try:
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
            raise ValueError(f"Unsupported file type: {ext}")
    except Exception as e:
        raise ValueError(f"Failed to load {filename}: {e}")


# ── Chart Builder ────────────────────────────────────────────────────────────
def build_chart(df: pd.DataFrame, chart_type: str, x_col: str, y_col: str,
                color_col: str = None, palette: str = "Vibrant",
                title: str = "", template: str = "plotly_white",
                show_values: bool = False, height: int = 500) -> go.Figure:
    """Build a Plotly chart from configuration."""
    colors = PALETTES.get(palette, PALETTES["Vibrant"])

    if chart_type == "bar":
        if color_col:
            fig = px.bar(df, x=x_col, y=y_col, color=color_col,
                        color_discrete_sequence=colors, template=template)
        else:
            fig = go.Figure(go.Bar(
                x=df[x_col], y=df[y_col],
                marker_color=colors[0], opacity=0.85,
                text=df[y_col] if show_values else None,
                textposition="auto" if show_values else None,
            ))
            fig.update_layout(template=template)

    elif chart_type == "line":
        if color_col:
            fig = px.line(df, x=x_col, y=y_col, color=color_col,
                         color_discrete_sequence=colors, template=template)
        else:
            fig = go.Figure(go.Scatter(
                x=df[x_col], y=df[y_col], mode="lines+markers",
                line=dict(color=colors[0], width=2.5),
                marker=dict(size=5),
            ))
            fig.update_layout(template=template)

    elif chart_type == "scatter":
        if color_col:
            fig = px.scatter(df, x=x_col, y=y_col, color=color_col,
                            color_discrete_sequence=colors, template=template,
                            size_max=10)
        else:
            fig = go.Figure(go.Scatter(
                x=df[x_col], y=df[y_col], mode="markers",
                marker=dict(color=colors[0], opacity=0.7, size=7),
            ))
            fig.update_layout(template=template)

    elif chart_type in ("pie", "donut"):
        vc = df[x_col].value_counts().head(15)
        fig = go.Figure(go.Pie(
            labels=vc.index.tolist(), values=vc.values.tolist(),
            hole=0.4 if chart_type == "donut" else 0,
            marker_colors=colors,
            textinfo="label+percent",
        ))
        fig.update_layout(template=template)

    elif chart_type == "stacked_bar":
        if color_col:
            fig = px.bar(df, x=x_col, y=y_col, color=color_col,
                        color_discrete_sequence=colors, template=template,
                        barmode="stack")
        else:
            fig = go.Figure(go.Bar(
                x=df[x_col], y=df[y_col], marker_color=colors[0],
            ))
            fig.update_layout(template=template)

    elif chart_type == "grouped_bar":
        if color_col:
            fig = px.bar(df, x=x_col, y=y_col, color=color_col,
                        color_discrete_sequence=colors, template=template,
                        barmode="group")
        else:
            fig = go.Figure(go.Bar(
                x=df[x_col], y=df[y_col], marker_color=colors[0],
            ))
            fig.update_layout(template=template)

    elif chart_type == "area":
        if color_col:
            fig = px.area(df, x=x_col, y=y_col, color=color_col,
                         color_discrete_sequence=colors, template=template)
        else:
            fig = go.Figure(go.Scatter(
                x=df[x_col], y=df[y_col], mode="lines",
                fill="tozeroy", line=dict(color=colors[0]),
            ))
            fig.update_layout(template=template)

    elif chart_type == "heatmap":
        numeric_df = df.select_dtypes(include=[np.number])
        if numeric_df.shape[1] >= 2:
            corr = numeric_df.corr().round(2)
            fig = go.Figure(go.Heatmap(
                z=corr.values, x=corr.columns.tolist(), y=corr.index.tolist(),
                colorscale="RdBu_r", zmid=0, text=corr.values,
                texttemplate="%{text:.2f}",
            ))
            fig.update_layout(template=template)
        else:
            # Fallback: value counts heatmap
            vc = df[x_col].value_counts().head(20)
            fig = go.Figure(go.Bar(x=vc.index, y=vc.values, marker_color=colors[0]))
            fig.update_layout(template=template)

    elif chart_type == "box":
        if color_col:
            fig = px.box(df, x=x_col, y=y_col, color=color_col,
                        color_discrete_sequence=colors, template=template)
        else:
            fig = go.Figure(go.Box(y=df[y_col], name=y_col, marker_color=colors[0]))
            fig.update_layout(template=template)

    elif chart_type == "histogram":
        fig = go.Figure(go.Histogram(
            x=df[x_col], marker_color=colors[0], opacity=0.85, nbinsx=30,
        ))
        fig.update_layout(template=template)

    else:
        fig = go.Figure()
        fig.update_layout(template=template)

    # Common layout
    fig.update_layout(
        title=dict(text=title, font=dict(size=18)) if title else None,
        height=height,
        margin=dict(l=60, r=30, t=60 if title else 30, b=50),
        font=dict(family="Inter, sans-serif"),
        xaxis_title=x_col if chart_type not in ("pie", "donut", "heatmap") else "",
        yaxis_title=y_col if chart_type not in ("pie", "donut", "heatmap") else "",
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02,
            xanchor="right", x=1,
        ),
    )

    return fig


# ── Main App ─────────────────────────────────────────────────────────────────
def main():
    st.markdown("""
    <div class="main-header">
        <h1>🔥 ChartForge</h1>
        <p>Upload data, customize charts, export publication-quality images</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Sidebar ──
    with st.sidebar:
        st.markdown("### 📁 Upload Data")
        uploaded = st.file_uploader(
            "Drop a data file",
            type=["csv", "xlsx", "xls", "json", "parquet", "tsv"],
            help="Supports CSV, Excel, JSON, Parquet, TSV",
        )

        if uploaded:
            try:
                with st.spinner(f"Loading {uploaded.name}..."):
                    st.session_state.df = load_data(uploaded.read(), uploaded.name)
                    st.session_state.filename = uploaded.name
                st.success(f"✅ Loaded {uploaded.name}")
            except Exception as e:
                st.error(f"❌ {e}")
                st.session_state.df = None

        if st.session_state.df is not None:
            df = st.session_state.df

            st.markdown("---")
            st.markdown("### 📊 Data Info")
            st.markdown(f"**{len(df):,}** rows × **{len(df.columns)}** columns")

            numeric_cols = list(df.select_dtypes(include=[np.number]).columns)
            cat_cols = list(df.select_dtypes(include=["object", "category"]).columns)
            all_cols = list(df.columns)

            st.markdown(f"🔢 Numeric: {len(numeric_cols)}")
            st.markdown(f"📝 Categorical: {len(cat_cols)}")

            st.markdown("---")
            st.markdown("### 🎨 Chart Type")
            chart_label = st.selectbox("Select chart type", list(CHART_TYPES.keys()))
            chart_type = CHART_TYPES[chart_label]

            st.markdown("---")
            st.markdown("### 📐 Columns")

            # Column selection based on chart type
            if chart_type in ("pie", "donut"):
                x_col = st.selectbox("Label column", cat_cols + all_cols, key="x_col")
                y_col = None
                color_col = None
            elif chart_type == "heatmap":
                x_col = st.selectbox("Columns to correlate", all_cols, key="x_col")
                y_col = None
                color_col = None
            elif chart_type == "box":
                y_col = st.selectbox("Value column", numeric_cols, key="y_col")
                x_col = st.selectbox("Group by (optional)", ["(none)"] + cat_cols, key="x_col")
                if x_col == "(none)":
                    x_col = None
                color_col = None
            elif chart_type == "histogram":
                x_col = st.selectbox("Value column", numeric_cols + all_cols, key="x_col")
                y_col = None
                color_col = None
            else:
                x_col = st.selectbox("X axis", all_cols, key="x_col")
                y_col = st.selectbox("Y axis", numeric_cols, key="y_col")
                color_col = st.selectbox("Color (optional)", ["(none)"] + cat_cols, key="color_col")
                if color_col == "(none)":
                    color_col = None

            st.markdown("---")
            st.markdown("### 🎨 Style")
            palette = st.selectbox("Color palette", list(PALETTES.keys()))
            template = st.selectbox("Theme", ["plotly_white", "plotly", "plotly_dark",
                                               "ggplot2", "seaborn", "simple_white"])
            title = st.text_input("Chart title", "")
            height = st.slider("Chart height", 300, 900, 500, 50)
            show_values = st.checkbox("Show values on chart", False)

    # ── Main Content ──
    if st.session_state.df is None:
        st.markdown("""
        <div style="text-align:center; padding:4rem 2rem; color:#8892b0;">
            <div style="font-size:4rem; margin-bottom:1rem;">🔥</div>
            <h3 style="color:#4a5568;">Upload a data file to start forging charts</h3>
            <p>Drag & drop a CSV, Excel, JSON, Parquet, or TSV file into the sidebar.</p>
            <div style="margin-top:2rem; display:flex; justify-content:center; gap:1rem; flex-wrap:wrap;">
                <div style="display:inline-flex;align-items:center;gap:0.5rem;background:#fff7ed;border:1px solid #fed7aa;border-radius:10px;padding:0.6rem 1rem;">
                    <span>📊</span> CSV / Excel / TSV
                </div>
                <div style="display:inline-flex;align-items:center;gap:0.5rem;background:#fff7ed;border:1px solid #fed7aa;border-radius:10px;padding:0.6rem 1rem;">
                    <span>📋</span> JSON / Parquet
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        return

    df = st.session_state.df

    # Stats row
    numeric_cols = list(df.select_dtypes(include=[np.number]).columns)
    cat_cols = list(df.select_dtypes(include=["object", "category"]).columns)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="stat-card"><div class="stat-value">{len(df):,}</div>'
                   f'<div class="stat-label">Rows</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="stat-card"><div class="stat-value">{len(df.columns)}</div>'
                   f'<div class="stat-label">Columns</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="stat-card"><div class="stat-value">{len(numeric_cols)}</div>'
                   f'<div class="stat-label">Numeric</div></div>', unsafe_allow_html=True)
    with c4:
        null_count = df.isnull().sum().sum()
        st.markdown(f'<div class="stat-card"><div class="stat-value">{null_count:,}</div>'
                   f'<div class="stat-label">Null Values</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

    # Data preview
    with st.expander("📋 Data Preview", expanded=False):
        st.dataframe(df.head(20), use_container_width=True)

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

    # ── Chart Display ──
    # Read sidebar values (they're set in the sidebar block above)
    sidebar_vals = {}
    for key in ["x_col", "y_col", "color_col"]:
        sidebar_vals[key] = st.session_state.get(key)

    chart_label = st.session_state.get("chart_label", list(CHART_TYPES.keys())[0])
    chart_type = CHART_TYPES.get(chart_label, "bar")
    palette = st.session_state.get("palette", "Vibrant")
    template = st.session_state.get("template", "plotly_white")
    title = st.session_state.get("title", "")
    height = st.session_state.get("height", 500)
    show_values = st.session_state.get("show_values", False)
    x_col = sidebar_vals.get("x_col")
    y_col = sidebar_vals.get("y_col")
    color_col = sidebar_vals.get("color_col")

    if x_col and (y_col or chart_type in ("pie", "donut", "heatmap", "histogram")):
        try:
            fig = build_chart(
                df, chart_type, x_col, y_col,
                color_col=color_col, palette=palette,
                title=title, template=template,
                show_values=show_values, height=height,
            )

            st.plotly_chart(fig, use_container_width=True)

            # Export buttons
            col1, col2, col3 = st.columns(3)
            with col1:
                try:
                    png_bytes = fig.to_image(format="png", width=1200, height=height, scale=2)
                    st.download_button(
                        label="📸 Download PNG",
                        data=png_bytes,
                        file_name=f"chart_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
                        mime="image/png",
                        use_container_width=True,
                    )
                except Exception:
                    st.info("Install `kaleido` for PNG export: `pip install kaleido`")

            with col2:
                try:
                    svg_bytes = fig.to_image(format="svg", width=1200, height=height)
                    st.download_button(
                        label="🖼️ Download SVG",
                        data=svg_bytes,
                        file_name=f"chart_{datetime.now().strftime('%Y%m%d_%H%M%S')}.svg",
                        mime="image/svg+xml",
                        use_container_width=True,
                    )
                except Exception:
                    st.info("Install `kaleido` for SVG export: `pip install kaleido`")

            with col3:
                html_str = fig.to_html(include_plotlyjs="cdn")
                st.download_button(
                    label="🌐 Download HTML",
                    data=html_str.encode("utf-8"),
                    file_name=f"chart_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                    mime="text/html",
                    use_container_width=True,
                )

        except Exception as e:
            st.error(f"❌ Chart error: {e}")
    else:
        st.info("👆 Select columns in the sidebar to generate a chart.")

    # ── Quick Stats ──
    if numeric_cols:
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        with st.expander("📈 Quick Statistics", expanded=False):
            st.dataframe(df[numeric_cols].describe().round(2), use_container_width=True)


if __name__ == "__main__":
    main()
