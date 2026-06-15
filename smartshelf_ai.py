# smartshelf_ai.py

import streamlit as st
import pandas as pd
from sklearn.linear_model import LinearRegression
from datetime import datetime
import plotly.express as px

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="SmartShelf AI",
    page_icon="🥫",
    layout="wide"
)

TODAY = datetime(2026, 6, 15)

# --------------------------------------------------
# DEFAULT INVENTORY
# --------------------------------------------------

DEFAULT_INVENTORY = [
    {
        "name": "Milk",
        "category": "Dairy",
        "stock": 50,
        "price": 60,
        "expiry": "2026-06-18",
        "sales_history": [10, 12, 9, 11, 13, 12, 14]
    },
    {
        "name": "Bread",
        "category": "Bakery",
        "stock": 40,
        "price": 35,
        "expiry": "2026-06-16",
        "sales_history": [8, 9, 10, 9, 8, 11, 12]
    },
    {
        "name": "Bananas",
        "category": "Produce",
        "stock": 80,
        "price": 40,
        "expiry": "2026-06-17",
        "sales_history": [15, 16, 14, 17, 18, 16, 19]
    },
    {
        "name": "Chicken",
        "category": "Meat",
        "stock": 35,
        "price": 220,
        "expiry": "2026-06-19",
        "sales_history": [5, 6, 5, 7, 6, 8, 7]
    },
    {
        "name": "Yogurt",
        "category": "Dairy",
        "stock": 45,
        "price": 30,
        "expiry": "2026-06-20",
        "sales_history": [7, 8, 6, 9, 8, 10, 9]
    },
    {
        "name": "Apples",
        "category": "Produce",
        "stock": 70,
        "price": 120,
        "expiry": "2026-06-25",
        "sales_history": [9, 10, 11, 12, 11, 13, 12]
    }
]

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "inventory" not in st.session_state:
    st.session_state.inventory = DEFAULT_INVENTORY.copy()

# --------------------------------------------------
# EMISSION FACTORS
# --------------------------------------------------

EMISSION_FACTORS = {
    "Dairy": 1.5,
    "Bakery": 0.8,
    "Produce": 0.6,
    "Meat": 5.0
}

# --------------------------------------------------
# FUNCTIONS
# --------------------------------------------------

def predict_demand(sales_history):
    X = [[1], [2], [3], [4], [5], [6], [7]]

    model = LinearRegression()
    model.fit(X, sales_history)

    prediction = model.predict([[8]])[0]

    return max(round(prediction, 2), 0)


def analyze_inventory():
    results = []

    for item in st.session_state.inventory:

        predicted = predict_demand(item["sales_history"])

        expiry_date = datetime.strptime(
            item["expiry"],
            "%Y-%m-%d"
        )

        days_left = max(
            (expiry_date - TODAY).days,
            0
        )

        expected_sales = predicted * days_left

        unsold_units = max(
            item["stock"] - expected_sales,
            0
        )

        risk_score = round(
            (unsold_units / item["stock"]) * 100,
            2
        )

        if risk_score >= 70:
            risk_level = "HIGH"
            discount = 50
            action = "Donate / Emergency Sale"

        elif risk_score >= 40:
            risk_level = "MEDIUM"
            discount = 30
            action = "Promotional Discount"

        elif risk_score >= 20:
            risk_level = "LOW"
            discount = 15
            action = "Monitor Closely"

        else:
            risk_level = "SAFE"
            discount = 0
            action = "Normal Sale"

        reorder_qty = max(
            round((predicted * 3) - item["stock"]),
            0
        )

        co2 = round(
            unsold_units *
            EMISSION_FACTORS[item["category"]],
            2
        )

        revenue_recovery = round(
            unsold_units *
            item["price"] *
            (1 - discount / 100),
            2
        )

        results.append({
            "Product": item["name"],
            "Category": item["category"],
            "Stock": item["stock"],
            "Price (₹)": item["price"],
            "Expiry Date": item["expiry"],
            "Days Left": days_left,
            "Predicted Daily Demand": predicted,
            "Expected Sales Before Expiry": round(expected_sales, 2),
            "Potential Waste Units": round(unsold_units, 2),
            "Risk Score %": risk_score,
            "Risk Level": risk_level,
            "Discount %": discount,
            "Reorder Qty": reorder_qty,
            "CO2 Impact (kg)": co2,
            "Recoverable Revenue (₹)": revenue_recovery,
            "Recommended Action": action
        })

    return pd.DataFrame(results)

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("SmartShelf AI")
st.subheader(
    "AI-Driven Food Waste Prediction & Inventory Optimization Dashboard"
)

st.markdown(
    """
Supports **UN SDG 12 – Responsible Consumption and Production**
by helping retailers reduce food waste through demand forecasting,
waste prediction, discount recommendations and donation planning.
"""
)

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.header("Inventory Management")

# ADD PRODUCT

with st.sidebar.form("add_product"):

    st.subheader("Add Product")

    product_name = st.text_input("Product Name")

    category = st.selectbox(
        "Category",
        ["Dairy", "Bakery", "Produce", "Meat"]
    )

    stock = st.number_input(
        "Stock Quantity",
        min_value=1,
        value=10
    )

    price = st.number_input(
        "Unit Price (₹)",
        min_value=1,
        value=50
    )

    expiry = st.date_input(
        "Expiry Date",
        value=datetime(2026, 6, 30)
    )

    history_text = st.text_input(
        "Sales History (7 values comma separated)",
        value="5,6,7,8,7,9,10"
    )

    add_btn = st.form_submit_button(
        "Add Product"
    )

    if add_btn:

        try:

            sales_history = [
                int(x.strip())
                for x in history_text.split(",")
            ]

            if len(sales_history) != 7:
                st.sidebar.error(
                    "Please enter exactly 7 sales values."
                )
            else:

                st.session_state.inventory.append({
                    "name": product_name,
                    "category": category,
                    "stock": stock,
                    "price": price,
                    "expiry": expiry.strftime("%Y-%m-%d"),
                    "sales_history": sales_history
                })

                st.sidebar.success(
                    f"{product_name} added successfully."
                )

        except Exception:
            st.sidebar.error(
                "Invalid sales history format."
            )

# DELETE PRODUCT

st.sidebar.subheader("Delete Product")

if len(st.session_state.inventory) > 0:

    product_names = [
        item["name"]
        for item in st.session_state.inventory
    ]

    delete_product = st.sidebar.selectbox(
        "Select Product",
        product_names
    )

    if st.sidebar.button("🗑 Delete Product"):

        st.session_state.inventory = [
            item
            for item in st.session_state.inventory
            if item["name"] != delete_product
        ]

        st.sidebar.success(
            f"{delete_product} removed."
        )

# RESET

if st.sidebar.button("Reset Inventory"):

    st.session_state.inventory = DEFAULT_INVENTORY.copy()

    st.sidebar.success(
        "Inventory reset successfully."
    )

# --------------------------------------------------
# ANALYSIS
# --------------------------------------------------

df = analyze_inventory()

# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

high_risk = len(
    df[df["Risk Level"] == "HIGH"]
)

waste_units = round(
    df["Potential Waste Units"].sum(),
    2
)

co2_total = round(
    df["CO2 Impact (kg)"].sum(),
    2
)

revenue_total = round(
    df["Recoverable Revenue (₹)"].sum(),
    2
)

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Products Tracked",
    len(df)
)

c2.metric(
    "High Risk Products",
    high_risk
)

c3.metric(
    "Potential Waste",
    waste_units
)

c4.metric(
    "CO₂ Impact (kg)",
    co2_total
)

# --------------------------------------------------
# SEARCH
# --------------------------------------------------

st.divider()

search = st.text_input(
    "Search Product"
)

filtered_df = df

if search:
    filtered_df = df[
        df["Product"]
        .str.contains(
            search,
            case=False
        )
    ]

# --------------------------------------------------
# INVENTORY TABLE
# --------------------------------------------------

st.subheader("Inventory Analysis")

st.dataframe(
    filtered_df,
    use_container_width=True
)

# --------------------------------------------------
# AI INSIGHTS
# --------------------------------------------------

st.divider()

st.subheader("AI Insights")

if high_risk > 0:

    highest = (
        df.sort_values(
            "Risk Score %",
            ascending=False
        )
        .iloc[0]
    )

    st.warning(
        f"{high_risk} product(s) are at HIGH waste risk."
    )

    st.error(
        f"Highest Risk Product: "
        f"{highest['Product']} "
        f"({highest['Risk Score %']}%)"
    )

else:

    st.success(
        "Inventory health is good. No critical risks detected."
    )

# --------------------------------------------------
# DONATION SECTION
# --------------------------------------------------

st.divider()

st.subheader("Donation Recommendations")

donation_df = df[
    df["Risk Level"] == "HIGH"
]

if len(donation_df) > 0:

    st.dataframe(
        donation_df[
            [
                "Product",
                "Potential Waste Units",
                "Risk Score %",
                "Recommended Action"
            ]
        ],
        use_container_width=True
    )

else:

    st.success(
        "No products currently require donation."
    )

# --------------------------------------------------
# REORDER SECTION
# --------------------------------------------------

st.divider()

st.subheader("Smart Reorder Recommendations")

st.dataframe(
    df[
        [
            "Product",
            "Stock",
            "Predicted Daily Demand",
            "Reorder Qty"
        ]
    ],
    use_container_width=True
)

# --------------------------------------------------
# CHARTS
# --------------------------------------------------

st.divider()

col1, col2 = st.columns(2)

with col1:

    fig1 = px.bar(
        df,
        x="Product",
        y="Risk Score %",
        title="Waste Risk Score by Product"
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )

with col2:

    fig2 = px.bar(
        df,
        x="Product",
        y="CO2 Impact (kg)",
        title="Estimated CO₂ Impact"
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

# --------------------------------------------------
# SUSTAINABILITY METRICS
# --------------------------------------------------

st.divider()

st.subheader("Sustainability Analytics")

st.info(
    f"""
Potential Waste Units: {waste_units}

Estimated CO₂ Impact: {co2_total} kg

Potential Recoverable Revenue: ₹{revenue_total:,.2f}
"""
)

# --------------------------------------------------
# PRODUCT DETAILS
# --------------------------------------------------

st.divider()

st.subheader("Product Details")

for _, row in df.iterrows():

    with st.expander(
        f"{row['Product']} ({row['Risk Level']})"
    ):

        st.write(
            f"Category: {row['Category']}"
        )

        st.write(
            f"Predicted Daily Demand: "
            f"{row['Predicted Daily Demand']}"
        )

        st.write(
            f"Risk Score: "
            f"{row['Risk Score %']}%"
        )

        st.write(
            f"Discount Recommendation: "
            f"{row['Discount %']}%"
        )

        st.write(
            f"Recommended Action: "
            f"{row['Recommended Action']}"
        )

# --------------------------------------------------
# DOWNLOAD REPORT
# --------------------------------------------------

st.divider()

csv = df.to_csv(index=False)

st.download_button(
    label="Download Analysis Report (CSV)",
    data=csv,
    file_name="SmartShelf_AI_Report.csv",
    mime="text/csv"
)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.caption(
    "SmartShelf AI | SDG 12 Responsible Consumption & Production | AI Final Project"
)