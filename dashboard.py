import pandas as pd
import streamlit as st
from firebase_admin import firestore
from products import products, safety_stock, reorder_point
from firebase_db import db

st.set_page_config(page_title="Cafe Stock Dashboard", page_icon="☕", layout="wide")
st.title("☕ Cafe Smart Inventory - e-Kanban Dashboard")
st.caption("Live data from Google Firebase Cloud Firestore. Updates every 3 seconds.")


@st.fragment(run_every="3s")
def live_panel():
    rows = []
    for p in products:
        stock = db.collection("products").document(p["sku"]).get().to_dict()["stock"]
        ss, rop = safety_stock(p), reorder_point(p)
        rows.append({"Product": p["name"], "Stock": stock, "Unit": p["unit"],
                     "Safety Stock": ss, "Reorder Point": rop, "Order Qty": p["order"],
                     "Status": "REORDER" if stock <= rop else "OK"})
    df = pd.DataFrame(rows)

    c1, c2, c3 = st.columns(3)
    c1.metric("Products tracked", len(df))
    c2.metric("Products OK", int((df["Status"] == "OK").sum()))
    c3.metric("At or below reorder point", int((df["Status"] == "REORDER").sum()))

    def color(row):
        c = "#f8d7da" if row["Status"] == "REORDER" else "#d4edda"
        return [f"background-color: {c}; color: black"] * len(row)

    st.subheader("Live stock")
    st.dataframe(df.style.apply(color, axis=1), hide_index=True, width="stretch")

    st.subheader("Stock vs. reorder point (% of ROP)")
    df["% of ROP"] = (df["Stock"] / df["Reorder Point"] * 100).round()
    st.bar_chart(df.set_index("Product")["% of ROP"])

    st.subheader("Last scans")
    q = (db.collection("transactions")
         .order_by("time", direction=firestore.Query.DESCENDING).limit(10))
    tx = [d.to_dict() for d in q.stream()]
    if tx:
        log = pd.DataFrame(tx)[["time", "sku", "type", "qty", "stock_after"]]
        log["time"] = pd.to_datetime(log["time"]).dt.strftime("%H:%M:%S")
        st.dataframe(log, hide_index=True, width="stretch")
    else:
        st.info("No scans yet.")


live_panel()