import streamlit as st
import pandas as pd
import psycopg2
from datetime import datetime
import plotly.express as px

# Setup connection
@st.cache_resource
def init_connection():
    return psycopg2.connect(
        host="localhost",
        port=5433,
        database="postgres",
        user="postgres",
        password="25112004"
    )

conn = init_connection()

@st.cache_data(ttl=60)
def run_query(query, params=None):
    return pd.read_sql(query, conn, params=params)

# Config Page
st.set_page_config(page_title="User Behavior Dashboard (Star Schema)", layout="wide")
st.title("📊 Khảo sát Hành vi Người dùng (Star Schema)")

# Current Date Key Logic
st.sidebar.header("Cài đặt chung")
try:
    dates_df = run_query("SELECT DISTINCT date_id FROM fact_events ORDER BY date_id DESC")
    date_list = dates_df['date_id'].tolist()
except:
    date_list = [20260709]

current_date_key = st.sidebar.selectbox("Chọn Ngày phân tích:", date_list, index=0)

# --- Requirement 1: Top 10 Product_ID ---
st.header("1. Top 10 Sản phẩm xem nhiều nhất trong ngày")
q1 = """
SELECT product_id, COUNT(*) as views 
FROM fact_events 
WHERE date_id = %s
GROUP BY product_id 
ORDER BY views DESC LIMIT 10
"""
df1 = run_query(q1, (current_date_key,))
col1, col2 = st.columns(2)
with col1:
    st.dataframe(df1, use_container_width=True)
with col2:
    if not df1.empty:
        fig1 = px.bar(df1, x='product_id', y='views', title="Top 10 Product Views")
        fig1.update_xaxes(type='category')
        st.plotly_chart(fig1, use_container_width=True)

# --- Requirement 2: Top 10 Quốc gia ---
st.header("2. Top 10 Quốc gia xem nhiều nhất trong ngày")
q2 = """
SELECT dl.country_name, COUNT(*) as views 
FROM fact_events f
JOIN dim_location dl ON f.ip_address = dl.ip
WHERE f.date_id = %s AND dl.country_name IS NOT NULL AND dl.country_name != '' AND dl.country_name != '-'
GROUP BY dl.country_name 
ORDER BY views DESC LIMIT 10
"""
df2 = run_query(q2, (current_date_key,))
col3, col4 = st.columns(2)
with col3:
    st.dataframe(df2, use_container_width=True)
with col4:
    if not df2.empty:
        fig2 = px.bar(df2, x='country_name', y='views', title="Top 10 Countries by View")
        st.plotly_chart(fig2, use_container_width=True)

# --- Requirement 3: Top 5 Referrer URL ---
st.header("3. Top 5 Nguồn (Referrer URL) trong ngày")
q3 = """
SELECT dr.referrer_url, COUNT(*) as views 
FROM fact_events f
JOIN dim_referrer dr ON f.referrer_id = dr.referrer_id
WHERE f.date_id = %s AND dr.referrer_url IS NOT NULL AND dr.referrer_url != ''
GROUP BY dr.referrer_url 
ORDER BY views DESC LIMIT 5
"""
df3 = run_query(q3, (current_date_key,))
st.table(df3)

# --- Requirement 4: Store ID theo quốc gia ---
st.header("4. Lượt xem theo Store ID của một quốc gia (Từ IP)")
try:
    all_countries = run_query("SELECT DISTINCT country_name FROM dim_location WHERE country_name IS NOT NULL AND country_name != '' AND country_name != '-'")
    country_list = all_countries['country_name'].tolist()
    if not country_list:
        country_list = ["United States", "Vietnam", "Chile", "Australia"]
except:
    country_list = ["United States", "Vietnam", "Chile", "Australia"]

selected_country = st.selectbox("Chọn quốc gia:", country_list, index=0)
q4 = """
SELECT f.store_id, COUNT(*) as views 
FROM fact_events f
JOIN dim_location dl ON f.ip_address = dl.ip
WHERE dl.country_name = %s
GROUP BY f.store_id 
ORDER BY views DESC LIMIT 10
"""
df4 = run_query(q4, (selected_country,))
if not df4.empty:
    st.dataframe(df4, use_container_width=True)
else:
    st.write(f"Không có dữ liệu cho quốc gia {selected_country}.")

# --- Requirement 5: Phân bổ giờ của Product ---
st.header("5. Phân bổ lượt xem theo giờ của một Sản phẩm")
try:
    all_products = run_query("SELECT product_id FROM fact_events GROUP BY product_id ORDER BY COUNT(*) DESC LIMIT 100")
    product_list = all_products['product_id'].tolist()
except:
    product_list = []

if product_list:
    selected_product = st.selectbox("Chọn Product ID:", product_list)
    q5 = """
    SELECT hour_of_day, COUNT(*) as views 
    FROM fact_events 
    WHERE product_id = %s AND date_id = %s
    GROUP BY hour_of_day 
    ORDER BY hour_of_day
    """
    df5 = run_query(q5, (selected_product, current_date_key))
    if not df5.empty:
        df5 = df5.set_index('hour_of_day').reindex(range(24), fill_value=0).reset_index()
        fig5 = px.line(df5, x='hour_of_day', y='views', title=f"Views by Hour for {selected_product}")
        st.plotly_chart(fig5, use_container_width=True)
    else:
        st.write("Không có dữ liệu")

# --- Requirement 6: Browser & OS theo giờ ---
st.header("6. Dữ liệu view theo giờ của Browser, OS")
q6 = """
SELECT d.browser, d.os, f.hour_of_day, COUNT(*) as views 
FROM fact_events f
JOIN dim_device d ON f.device_id = d.device_id
WHERE f.date_id = %s
GROUP BY d.browser, d.os, f.hour_of_day 
ORDER BY d.browser, d.os, f.hour_of_day
"""
df6 = run_query(q6, (current_date_key,))
if not df6.empty:
    df6['browser'] = df6['browser'].fillna('Unknown')
    df6['os'] = df6['os'].fillna('Unknown')
    fig6_browser = px.line(df6.groupby(['hour_of_day', 'browser'])['views'].sum().reset_index(), 
                   x='hour_of_day', y='views', color='browser', title="Views by Hour (Browser)")
    fig6_os = px.line(df6.groupby(['hour_of_day', 'os'])['views'].sum().reset_index(), 
                   x='hour_of_day', y='views', color='os', title="Views by Hour (OS)")
    
    col5, col6 = st.columns(2)
    with col5:
        st.plotly_chart(fig6_browser, use_container_width=True)
    with col6:
        st.plotly_chart(fig6_os, use_container_width=True)
else:
    st.write("Không có dữ liệu")

st.markdown("---")
st.write("✅ Star Schema queries successfully completed.")
