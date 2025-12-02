import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Crop Yield Dashboard", layout="wide")

@st.cache_data
def load_data():
    # 换成你的真实文件名
    df = pd.read_csv("crop_yield.csv")
    
    # 解析日期，提取年份
    df["Date"] = pd.to_datetime(df["Date"])
    df["Year"] = df["Date"].dt.year
    
    return df

df = load_data()

st.title("Crop Yield and Environmental Factors")

st.markdown("""
This dashboard explores how crop yield varies with time and how it relates
to environmental and soil factors in the dataset.
""")

# ========== 侧边栏筛选 ==========
with st.sidebar:
    st.header("Filters")

    years = sorted(df["Year"].unique())
    year_min, year_max = int(min(years)), int(max(years))

    year_range = st.slider(
        "Year range",
        min_value=year_min,
        max_value=year_max,
        value=(year_min, year_max),
        step=1
    )

    crops = sorted(df["Crop_Type"].dropna().unique())
    crop_sel = st.multiselect(
        "Select crop type(s)",
        crops,
        default=crops[:3] if len(crops) >= 3 else crops
    )

    soil_types = sorted(df["Soil_Type"].dropna().unique())
    soil_sel = st.multiselect(
        "Select soil type(s)",
        soil_types,
        default=soil_types
    )

# 根据筛选条件过滤
mask = (
    (df["Year"] >= year_range[0]) &
    (df["Year"] <= year_range[1]) &
    (df["Crop_Type"].isin(crop_sel)) &
    (df["Soil_Type"].isin(soil_sel))
)

df_f = df[mask].copy()

if df_f.empty:
    st.warning("No data under current filters. Please adjust filters.")
    st.stop()

# ========== 图1：时间序列（按作物的平均产量随年份变化） ==========
st.subheader("1. Crop yield trend over time")

ts = (
    df_f
    .groupby(["Year", "Crop_Type"], as_index=False)["Crop_Yield"]
    .mean()
)

fig_ts = px.line(
    ts,
    x="Year",
    y="Crop_Yield",
    color="Crop_Type",
    markers=True,
    labels={"Crop_Yield": "Average crop yield"},
    title="Average crop yield by year and crop type"
)
st.plotly_chart(fig_ts, use_container_width=True)

# ========== 两列布局：图2 + 图3 ==========
col1, col2 = st.columns(2)

# 图2：温度 vs 产量（环境因子与产量关系）
with col1:
    st.subheader("2. Relationship between temperature and yield")

    fig_temp = px.scatter(
        df_f,
        x="Temperature",
        y="Crop_Yield",
        color="Crop_Type",
        hover_data=["Date", "Soil_Type"],
        trendline="ols",
        labels={"Temperature": "Temperature (°C)", "Crop_Yield": "Crop yield"},
        title="Temperature vs crop yield"
    )
    st.plotly_chart(fig_temp, use_container_width=True)

# 图3：按作物类型的平均产量柱状图
with col2:
    st.subheader("3. Average yield by crop type")

    bar = (
        df_f
        .groupby("Crop_Type", as_index=False)["Crop_Yield"]
        .mean()
        .sort_values("Crop_Yield", ascending=False)
    )

    fig_bar = px.bar(
        bar,
        x="Crop_Type",
        y="Crop_Yield",
        labels={"Crop_Type": "Crop type", "Crop_Yield": "Average yield"},
        title="Average crop yield by crop type (filtered)"
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# ========== 可选：土壤/养分的额外图 ==========
st.markdown("---")
st.subheader("4. Soil and nutrient factors")

tab1, tab2, tab3 = st.tabs(["Soil pH vs yield", "Soil quality vs yield", "N-P-K vs yield"])

with tab1:
    fig_ph = px.scatter(
        df_f,
        x="Soil_pH",
        y="Crop_Yield",
        color="Crop_Type",
        hover_data=["Soil_Type"],
        trendline="ols",
        labels={"Soil_pH": "Soil pH", "Crop_Yield": "Crop yield"},
        title="Soil pH vs crop yield"
    )
    st.plotly_chart(fig_ph, use_container_width=True)

with tab2:
    fig_sq = px.scatter(
        df_f,
        x="Soil_Quality",
        y="Crop_Yield",
        color="Crop_Type",
        hover_data=["Soil_Type"],
        trendline="ols",
        labels={"Soil_Quality": "Soil quality index", "Crop_Yield": "Crop yield"},
        title="Soil quality vs crop yield"
    )
    st.plotly_chart(fig_sq, use_container_width=True)

with tab3:
    fig_np = px.scatter(
        df_f,
        x="N",
        y="Crop_Yield",
        color="Crop_Type",
        hover_data=["P", "K", "Soil_Type"],
        trendline="ols",
        labels={"N": "Nitrogen (N)", "Crop_Yield": "Crop yield"},
        title="Nitrogen vs crop yield (with P and K as hover info)"
    )
    st.plotly_chart(fig_np, use_container_width=True)
