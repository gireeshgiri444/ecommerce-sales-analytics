import streamlit as st
import pandas as pd
import sqlite3

st.set_page_config(
    page_title="E-Commerce Analytics",
    page_icon="🛒",
    layout="wide"
)

# Currency conversion: 1 Brazilian Real = 16.53 INR
BRL_TO_INR = 16.53

conn = sqlite3.connect("ecommerce_analytics.db")

def money(value):
    return f"₹{value:,.2f}"

def convert_currency(value):
    return value * BRL_TO_INR

def load_data(query):
    return pd.read_sql(query, conn)

# Header
st.title("🛒 E-Commerce Sales & Customer Analytics")
st.caption("Business intelligence dashboard | Brazilian Olist Dataset")

st.sidebar.title("📊 Navigation")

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

st.sidebar.markdown("---")
st.sidebar.caption("Currency: Indian Rupee (INR)")
st.sidebar.caption("Conversion: R$1 = ₹16.53")

# KPI calculations
total_customers = load_data(
    "SELECT COUNT(*) AS total FROM customers"
).iloc[0, 0]

total_orders = load_data(
    "SELECT COUNT(*) AS total FROM orders"
).iloc[0, 0]

total_revenue_brl = load_data(
    "SELECT SUM(payment_value) AS total FROM payments"
).iloc[0, 0]

total_revenue_brl = total_revenue_brl or 0
total_revenue = convert_currency(total_revenue_brl)

average_order = (
    total_revenue / total_orders if total_orders else 0
)

average_rating = load_data(
    "SELECT AVG(review_score) AS rating FROM reviews"
).iloc[0, 0]

# OVERVIEW
if page == "Overview":

    st.header("📈 Business Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Customers", f"{total_customers:,}")
    c2.metric("Total Orders", f"{total_orders:,}")
    c3.metric("Total Revenue", money(total_revenue))
    c4.metric("Revenue per Order*", money(average_order))

    st.markdown("---")

    c5, c6 = st.columns(2)

    c5.metric(
        "Average Customer Rating",
        f"{average_rating:.2f} / 5"
        if pd.notna(average_rating) else "N/A"
    )

    c6.metric(
        "Currency",
        "Indian Rupee (INR)"
    )

    st.subheader("Business Summary")

    st.info(
        "This dashboard analyzes e-commerce sales, customer locations, "
        "product categories, payment methods and customer reviews."
    )

    st.warning(
        "Revenue is converted from Brazilian Real to INR using a fixed "
        "reference rate of 16.53. Historical exchange-rate differences "
        "are not included. Revenue per Order is an approximate KPI."
    )

# SALES ANALYSIS
elif page == "Sales Analysis":

    st.header("📅 Monthly Sales Analysis")

    query = """
    SELECT
        strftime('%Y-%m', o.order_purchase_timestamp) AS month,
        SUM(p.payment_value) AS revenue_brl,
        COUNT(DISTINCT o.order_id) AS total_orders
    FROM orders o
    JOIN payments p ON o.order_id = p.order_id
    WHERE o.order_purchase_timestamp IS NOT NULL
    GROUP BY month
    ORDER BY month
    """

    df = load_data(query)

    df["month"] = pd.to_datetime(df["month"], errors="coerce")
    df = df.dropna(subset=["month"])

    df["Month"] = df["month"].dt.strftime("%b %Y")
    df["Revenue (INR)"] = df["revenue_brl"].apply(convert_currency)

    st.subheader("Monthly Revenue Trend")

    st.caption(
        "Each point represents total order payment revenue for that month."
    )

    st.line_chart(
        df.set_index("Month")["Revenue (INR)"]
    )

    st.subheader("Monthly Orders")

    st.bar_chart(
        df.set_index("Month")["total_orders"]
    )

    if not df.empty:

        c1, c2 = st.columns(2)

        best = df.loc[df["Revenue (INR)"].idxmax()]
        worst = df.loc[df["Revenue (INR)"].idxmin()]

        c1.metric(
            "Highest Revenue Month",
            best["Month"],
            money(best["Revenue (INR)"])
        )

        c2.metric(
            "Lowest Revenue Month",
            worst["Month"],
            money(worst["Revenue (INR)"])
        )

        display_df = df[
            ["Month", "total_orders", "Revenue (INR)"]
        ].copy()

        display_df.columns = [
            "Month",
            "Total Orders",
            "Revenue (INR)"
        ]

        st.subheader("Monthly Sales Details")
        st.dataframe(display_df, use_container_width=True)

# PRODUCT ANALYSIS
elif page == "Product Analysis":

    st.header("📦 Product Analysis")

    query = """
    SELECT
        COALESCE(
            t.product_category_name_english,
            p.product_category_name,
            'Unknown Category'
        ) AS category,
        COUNT(*) AS units_sold,
        SUM(i.price) AS sales_brl
    FROM order_items i
    LEFT JOIN products p ON i.product_id = p.product_id
    LEFT JOIN category_translation t
        ON p.product_category_name = t.product_category_name
    GROUP BY category
    ORDER BY units_sold DESC
    LIMIT 10
    """

    df = load_data(query)

    df["Sales (INR)"] = df["sales_brl"].fillna(0).apply(
        convert_currency
    )

    st.subheader("Top 10 Product Categories")

    st.caption(
        "Actual product names are not available in the dataset. "
        "This chart uses translated product categories instead."
    )

    st.bar_chart(
        df.set_index("category")["units_sold"]
    )

    display_df = df[
        ["category", "units_sold", "Sales (INR)"]
    ].copy()

    display_df.columns = [
        "Product Category",
        "Units Sold",
        "Sales (INR)"
    ]

    st.dataframe(display_df, use_container_width=True)

# CUSTOMER ANALYSIS
elif page == "Customer Analysis":

    st.header("👥 Customer Analysis")

    query = """
    SELECT
        customer_city,
        customer_state,
        COUNT(*) AS total_customers
    FROM customers
    GROUP BY customer_city, customer_state
    ORDER BY total_customers DESC
    LIMIT 10
    """

    df = load_data(query)

    st.subheader("Top 10 Customer Cities")

    st.bar_chart(
        df.set_index("customer_city")["total_customers"]
    )

    df = df.rename(columns={
        "customer_city": "Customer City",
        "customer_state": "State",
        "total_customers": "Total Customers"
    })

    st.dataframe(df, use_container_width=True)

    st.info(
        "The dataset does not contain actual customer names. "
        "This analysis uses city and state information."
    )

# PAYMENT ANALYSIS
elif page == "Payment Analysis":

    st.header("💳 Payment Analysis")

    query = """
    SELECT
        payment_type,
        COUNT(*) AS transactions,
        SUM(payment_value) AS revenue_brl
    FROM payments
    GROUP BY payment_type
    ORDER BY transactions DESC
    """

    df = load_data(query)

    df["Revenue (INR)"] = df["revenue_brl"].fillna(0).apply(
        convert_currency
    )

    st.subheader("Transactions by Payment Method")

    st.bar_chart(
        df.set_index("payment_type")["transactions"]
    )

    st.subheader("Revenue by Payment Method")

    st.bar_chart(
        df.set_index("payment_type")["Revenue (INR)"]
    )

    display_df = df[
        ["payment_type", "transactions", "Revenue (INR)"]
    ].copy()

    display_df.columns = [
        "Payment Method",
        "Transactions",
        "Revenue (INR)"
    ]

    st.dataframe(display_df, use_container_width=True)

# REVIEWS ANALYSIS
elif page == "Reviews Analysis":

    st.header("⭐ Customer Review Analysis")

    query = """
    SELECT
        review_score,
        COUNT(*) AS total_reviews
    FROM reviews
    WHERE review_score BETWEEN 1 AND 5
    GROUP BY review_score
    ORDER BY review_score
    """

    df = load_data(query)

    st.subheader("Customer Rating Distribution")

    st.bar_chart(
        df.set_index("review_score")["total_reviews"]
    )

    total_reviews = df["total_reviews"].sum()

    st.metric("Total Reviews", f"{total_reviews:,}")

    st.subheader("Review Details")

    display_df = df.rename(columns={
        "review_score": "Rating (out of 5)",
        "total_reviews": "Number of Reviews"
    })

    st.dataframe(display_df, use_container_width=True)

    st.info(
        "Higher ratings indicate better customer satisfaction."
    )

conn.close()

st.markdown("---")
st.caption(
    "E-Commerce Sales & Customer Analytics | Academic Project"
)
