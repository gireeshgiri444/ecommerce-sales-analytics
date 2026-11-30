
import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="E-Commerce Analytics",
    page_icon="🛒",
    layout="wide"
)

conn = sqlite3.connect("ecommerce_analytics.db")

st.title("🛒 E-Commerce Sales & Customer Analytics")
st.caption("Sales performance and customer behaviour analysis")

# Sidebar
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Dashboard",
    [
        "Overview",
        "Sales Analysis",
        "Product Analysis",
        "Customer Analysis",
        "Payment Analysis",
        "Reviews Analysis"
    ]
)

# KPI calculations
total_customers = pd.read_sql(
    "SELECT COUNT(*) AS total FROM customers", conn
).iloc[0, 0]

total_orders = pd.read_sql(
    "SELECT COUNT(*) AS total FROM orders", conn
).iloc[0, 0]

total_revenue = pd.read_sql(
    "SELECT SUM(payment_value) AS total FROM payments", conn
).iloc[0, 0]

average_order = total_revenue / total_orders if total_orders else 0

# Overview
if page == "Overview":

    st.subheader("Business Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Customers", f"{total_customers:,}")
    c2.metric("Total Orders", f"{total_orders:,}")
    c3.metric("Total Revenue", f"R$ {total_revenue:,.2f}")
    c4.metric("Average Order Value", f"R$ {average_order:,.2f}")

    st.success("Welcome to your E-Commerce Analytics Dashboard!")

    st.info(
        "Use the navigation menu to explore sales, products, "
        "customers, payments and customer reviews."
    )

# Sales Analysis
elif page == "Sales Analysis":

    st.subheader("Monthly Sales Analysis")

    query = """
    SELECT
        strftime('%Y-%m', o.order_purchase_timestamp) AS month,
        ROUND(SUM(p.payment_value), 2) AS revenue
    FROM orders o
    JOIN payments p ON o.order_id = p.order_id
    GROUP BY month
    ORDER BY month
    """

    df = pd.read_sql(query, conn)

    st.line_chart(df.set_index("month")["revenue"])
    st.dataframe(df, use_container_width=True)

# Product Analysis
elif page == "Product Analysis":

    st.subheader("Top 10 Selling Products")

    query = """
    SELECT
        product_id,
        COUNT(*) AS units_sold,
        ROUND(SUM(price), 2) AS total_sales
    FROM order_items
    GROUP BY product_id
    ORDER BY units_sold DESC
    LIMIT 10
    """

    df = pd.read_sql(query, conn)

    st.bar_chart(df.set_index("product_id")["units_sold"])
    st.dataframe(df, use_container_width=True)

# Customer Analysis
elif page == "Customer Analysis":

    st.subheader("Top 10 Customer Cities")

    query = """
    SELECT customer_city,
           COUNT(*) AS total_customers
    FROM customers
    GROUP BY customer_city
    ORDER BY total_customers DESC
    LIMIT 10
    """

    df = pd.read_sql(query, conn)

    st.bar_chart(df.set_index("customer_city"))
    st.dataframe(df, use_container_width=True)

# Payment Analysis
elif page == "Payment Analysis":

    st.subheader("Payment Method Analysis")

    query = """
    SELECT payment_type,
           COUNT(*) AS transactions,
           ROUND(SUM(payment_value), 2) AS total_revenue
    FROM payments
    GROUP BY payment_type
    ORDER BY total_revenue DESC
    """

    df = pd.read_sql(query, conn)

    st.bar_chart(df.set_index("payment_type")["total_revenue"])
    st.dataframe(df, use_container_width=True)

# Reviews Analysis
elif page == "Reviews Analysis":

    st.subheader("Customer Review Analysis")

    query = """
    SELECT review_score,
           COUNT(*) AS total_reviews
    FROM reviews
    GROUP BY review_score
    ORDER BY review_score
    """

    df = pd.read_sql(query, conn)

    st.bar_chart(df.set_index("review_score"))
    st.dataframe(df, use_container_width=True)

conn.close()

st.markdown("---")
st.caption("E-Commerce Sales & Customer Analytics | Academic Project")
