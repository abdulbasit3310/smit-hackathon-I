import streamlit as st
import snowflake.connector
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
from dotenv import load_dotenv

# 1. Page Config
st.set_page_config(page_title="AQI Command Center", layout="wide", page_icon="🌍")

load_dotenv()

# 2. Data Fetching
@st.cache_data(ttl=30)
def get_data(query):
    conn = snowflake.connector.connect(
        user=os.environ.get("SNOWFLAKE_USER"),
        password=os.environ.get("SNOWFLAKE_PASSWORD"),
        account=os.environ.get("SNOWFLAKE_ACCOUNT"),
        warehouse="COMPUTE_WH",
        database="SMART_CITY_AQI"
    )
    return pd.read_sql(query, conn)

df = get_data("SELECT * FROM SMART_CITY_AQI.ANALYTICS.CITY_DAILY")

# 3. Creative Sidebar
st.sidebar.title("🛠️ Controls")
selected_cities = st.sidebar.multiselect("Filter Cities", options=df["CITY"].unique(), default=df["CITY"].unique())
filtered_df = df[df["CITY"].isin(selected_cities)]

# 4. Dashboard Header
st.title("Smart City Air Quality Dashboard")
st.markdown("Real-time pollution monitoring and health risk analysis.")

# 5. Top Row: Metric Cards with conditional delta colors
col1, col2, col3, col4 = st.columns(4)
col1.metric("Avg AQI (Global)", f"{df['AVG_AQI'].mean():.1f}")
col2.metric("Total Cities", len(df['CITY'].unique()))
col3.metric("Peak Pollution", f"{df['MAX_AQI'].max():.1f}")
col4.metric("Dominant Risk", df['DOMINANT_RISK'].mode()[0])

st.markdown("---")

# 6. Middle Row: Creative Charts
c1, c2 = st.columns([2, 1])

with c1:
    st.subheader("AQI Intensity Map")
    # Using a Gauge Chart for a more "Dashboard-y" feel
    fig = px.bar(filtered_df, x='CITY', y='AVG_AQI', color='AVG_AQI', 
                 color_continuous_scale='RdYlGn_r',
                 template="plotly_dark")
    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.subheader("Risk Distribution")
    risk_counts = filtered_df['DOMINANT_RISK'].value_counts()
    fig_pie = px.pie(values=risk_counts, names=risk_counts.index, 
                     hole=0.4, template="plotly_dark",
                     color_discrete_sequence=px.colors.qualitative.Pastel)
    st.plotly_chart(fig_pie, use_container_width=True)

# 7. Bottom Row: Enhanced Table
st.subheader("📋 Detailed Statistics")
# Styled table
st.dataframe(
    filtered_df.style.background_gradient(subset=['AVG_AQI', 'MAX_AQI'], cmap='Reds'),
    use_container_width=True
)