import os
from datetime import datetime
import firebase_admin
from firebase_admin import credentials, firestore
from products import products

if not firebase_admin._apps:
    if os.path.exists("serviceAccountKey.json"):          # kendi bilgisayarinda
        cred = credentials.Certificate("serviceAccountKey.json")
    else:                                                  # Streamlit Cloud'da
        import streamlit as st
        cred = credentials.Certificate(dict(st.secrets["firebase"]))
    firebase_admin.initialize_app(cred)
db = firestore.client()


def upload_products():
    for p in products:
        db.collection("products").document(p["sku"]).set(p)


def get_stock(sku):
    return db.collection("products").document(sku).get().to_dict()["stock"]


def update_stock(sku, new_stock, mode, qty):
    db.collection("products").document(sku).update({"stock": new_stock})
    db.collection("transactions").add({
        "sku": sku, "type": mode, "qty": qty,
        "stock_after": new_stock, "time": datetime.now(),
    })


if __name__ == "__main__":
    upload_products()
    print("Urunler Firebase'e yuklendi!")