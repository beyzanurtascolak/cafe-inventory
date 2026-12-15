import cv2
import numpy as np
import streamlit as st
from products import products, reorder_point
from firebase_db import get_stock, update_stock
from alerts import send_kanban_email

st.set_page_config(page_title="Scan QR", page_icon="📷")
st.title("📷 Scan a QR code")

by_sku = {p["sku"]: p for p in products}


def process(code, mode):
    code = code.split("sku=")[-1]          # QR icinde link varsa sadece urun adini al
    if code not in by_sku:
        st.session_state.result = ("error", "No QR code found. Try again a bit closer.")
        return
    p = by_sku[code]
    stock = get_stock(code)
    if mode == "OUT" and stock < p["pack"]:
        st.session_state.result = ("error", f'{p["name"]}: not enough stock!')
        return
    new_stock = stock + p["pack"] if mode == "IN" else stock - p["pack"]
    update_stock(code, new_stock, mode, p["pack"])
    rop = reorder_point(p)
    text = f'{p["name"]} {mode}: stock = {new_stock} {p["unit"]}'
    if new_stock <= rop:
        text += f"  (ROP {rop} - REORDER!)"
    if mode == "OUT" and new_stock <= rop < stock:
        send_kanban_email(p, new_stock, rop)
        text += "  e-Kanban e-mail sent ✉️"
    st.session_state.result = ("success", text)


# 1) Telefon kamerasiyla okutulan link: .../Scan?sku=milk  -> once sor: OUT mu IN mi?
link_sku = st.query_params.get("sku")
if link_sku:
    st.query_params.clear()                # sayfa yenilenirse ikinci kez sormasin
    st.session_state.pending = link_sku.split("sku=")[-1]

if st.session_state.get("pending") in by_sku:
    p = by_sku[st.session_state.pending]
    stock = get_stock(p["sku"])
    st.info(f'**{p["name"]}**: current stock = {stock} {p["unit"]} (1 pack = {p["pack"]}). What do you want to do?')
    col1, col2, col3 = st.columns(3)
    if col1.button(f'➖ Deduct (OUT): {stock} → {stock - p["pack"]}'):
        del st.session_state.pending
        process(p["sku"], "OUT")
        st.rerun()
    if col2.button(f'➕ Add (IN): {stock} → {stock + p["pack"]}'):
        del st.session_state.pending
        process(p["sku"], "IN")
        st.rerun()
    if col3.button("❌ Cancel"):
        del st.session_state.pending
        st.session_state.result = ("error", "Cancelled. Stock not changed.")
        st.rerun()

# 2) Sayfa icinden fotograf cekerek okutma (OUT veya IN)
mode = st.radio("Movement", ["OUT", "IN"], horizontal=True)
photo = st.camera_input("Point the camera at the QR label and take a photo")

if photo is not None and st.session_state.get("last_photo") != photo.file_id:
    st.session_state.last_photo = photo.file_id          # ayni fotografi iki kez sayma
    img = cv2.imdecode(np.frombuffer(photo.getvalue(), np.uint8), cv2.IMREAD_COLOR)
    try:
        code, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
    except cv2.error:
        code = ""
    process(code, mode)

if "result" in st.session_state:
    kind, text = st.session_state.result
    if kind == "success":
        st.success(text)
    else:
        st.error(text)