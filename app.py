import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from database import init_db, register_user, login_user, add_food, get_food, update_food_status, get_report
from ai_model import predict_surplus, recommendation

st.set_page_config(page_title="AI Food Waste Management", page_icon="🥗", layout="wide")
init_db()

if "user" not in st.session_state:
    st.session_state.user = None

def show_login():
    st.title("🥗 AI-Based Food Waste Management System")
    st.write("Reduce food waste by predicting surplus and connecting extra meals with people who need them.")
    tab1, tab2 = st.tabs(["Login", "Register"])
    with tab1:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login")
        if submitted:
            user = login_user(username, password)
            if user:
                st.session_state.user = user
                st.rerun()
            else:
                st.error("Incorrect username or password.")
    with tab2:
        with st.form("register_form"):
            name = st.text_input("Full name")
            new_username = st.text_input("Choose username")
            new_password = st.text_input("Choose password", type="password")
            role = st.selectbox("Account type", ["Restaurant/Canteen", "Individual", "Charitable Organization"])
            submitted = st.form_submit_button("Create account")
        if submitted:
            if not name.strip() or not new_username.strip() or len(new_password) < 4:
                st.error("Enter all details. Password must contain at least 4 characters.")
            elif register_user(name, new_username, new_password, role):
                st.success("Account created. You can now log in.")
            else:
                st.error("That username is already registered.")

if not st.session_state.user:
    show_login()
    st.stop()

user = st.session_state.user
st.sidebar.title("🥗 Food Waste Manager")
st.sidebar.write(f"Signed in: **{user['name']}**")
menu = st.sidebar.radio("Navigation", ["Dashboard", "Add Food", "Available Food", "AI Predictions", "Reports"])
if st.sidebar.button("Logout"):
    st.session_state.user = None
    st.rerun()

foods = get_food()
if menu == "Dashboard":
    st.title("Dashboard")
    total = len(foods)
    available = sum(1 for x in foods if x["status"] == "Available")
    saved = sum(x["quantity"] for x in foods if x["status"] in ("Donated", "Sold", "Claimed"))
    c1, c2, c3 = st.columns(3)
    c1.metric("Food listings", total)
    c2.metric("Currently available", available)
    c3.metric("Portions saved", saved)
    st.subheader("Recent food listings")
    if foods:
        st.dataframe(pd.DataFrame(foods).sort_values("id", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("No food has been added yet. Open Add Food to create your first listing.")

elif menu == "Add Food":
    st.title("Add Available Food")
    with st.form("food_form"):
        item = st.text_input("Food item", placeholder="e.g. Vegetable rice")
        quantity = st.number_input("Quantity (portions)", min_value=1, value=10, step=1)
        expiry_date = st.date_input("Expiry date", value=datetime.now().date())
        expiry_time = st.time_input("Expiry time", value=(datetime.now() + timedelta(hours=4)).time().replace(second=0, microsecond=0))
        historical = st.number_input("Typical portions consumed (historical average)", min_value=0, value=6, step=1)
        price = st.number_input("Normal price per portion (optional)", min_value=0.0, value=0.0, step=10.0)
        submitted = st.form_submit_button("Save food listing")
    if submitted:
        if not item.strip():
            st.error("Please enter a food item.")
        else:
            expiry = datetime.combine(expiry_date, expiry_time).isoformat(timespec="minutes")
            add_food(item.strip(), int(quantity), expiry, int(historical), float(price), user["name"])
            st.success("Food listing saved.")
            st.rerun()

elif menu == "Available Food":
    st.title("Available Surplus Food")
    available_food = [x for x in foods if x["status"] == "Available"]
    if not available_food:
        st.info("There are no available food listings right now.")
    for food in available_food:
        with st.container(border=True):
            st.subheader(food["item"])
            st.write(f"**Quantity:** {food['quantity']} portions  |  **Expires:** {food['expiry']}  |  **Added by:** {food['added_by']}")
            if food["price"] > 0:
                st.write(f"**Listed price:** Rs. {food['price']:.0f} per portion")
            if st.button(f"Mark as claimed / donated — listing #{food['id']}", key=f"claim{food['id']}"):
                update_food_status(food["id"], "Claimed")
                st.success("Listing marked as claimed.")
                st.rerun()

elif menu == "AI Predictions":
    st.title("AI Food Surplus Prediction")
    st.caption("A machine-learning model estimates surplus using available quantity and historical consumption.")
    if not foods:
        st.info("Add food listings first to see predictions.")
    for food in foods:
        if food["status"] == "Available":
            predicted = predict_surplus(food["quantity"], food["historical"])
            advice = recommendation(predicted, food["expiry"])
            with st.container(border=True):
                st.subheader(food["item"])
                a, b, c = st.columns(3)
                a.metric("Available", f"{food['quantity']} portions")
                b.metric("Predicted demand", f"{food['quantity'] - predicted} portions")
                c.metric("Potential surplus", f"{predicted} portions")
                st.info(advice)
                if predicted > 0 and food["price"] > 0:
                    st.write(f"Suggested discounted price (30% off): **Rs. {food['price'] * 0.7:.0f}** per portion.")

elif menu == "Reports":
    st.title("Food Saved Report")
    report = get_report()
    total_saved = sum(x["quantity"] for x in report)
    st.metric("Portions marked as saved (claimed, sold or donated)", total_saved)
    if report:
        st.dataframe(pd.DataFrame(report), use_container_width=True, hide_index=True)
        st.download_button("Download report as CSV", pd.DataFrame(report).to_csv(index=False).encode("utf-8"), "food_saved_report.csv", "text/csv")
    else:
        st.info("When listings are marked as claimed, sold or donated, they will appear here.")
st.caption("Educational project prototype. Check food safety and local donation rules before distributing food.")
