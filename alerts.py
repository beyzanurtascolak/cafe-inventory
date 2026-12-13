import smtplib
from email.message import EmailMessage

try:                                   # kendi bilgisayarinda
    from email_config import SENDER, APP_PASSWORD, RECIPIENT
except ImportError:                    # Streamlit Cloud'da
    import streamlit as st
    SENDER = st.secrets["email"]["SENDER"]
    APP_PASSWORD = st.secrets["email"]["APP_PASSWORD"]
    RECIPIENT = st.secrets["email"]["RECIPIENT"]


def send_kanban_email(p, stock, rop):
    msg = EmailMessage()
    msg["Subject"] = f'[e-Kanban] Siparis: {p["name"]}'
    msg["From"] = SENDER
    msg["To"] = RECIPIENT
    msg.set_content(
        f'e-Kanban replenishment request\n\n'
        f'Product        : {p["name"]}\n'
        f'Current stock  : {stock} {p["unit"]}\n'
        f'Reorder point  : {rop} {p["unit"]}\n'
        f'Please deliver : {p["order"]} {p["unit"]}\n'
        f'Lead time      : {p["L"]} days\n\n'
        f'Sent automatically by the Cafe Smart Inventory IoT system.'
    )
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(SENDER, APP_PASSWORD)
        server.send_message(msg)


if __name__ == "__main__":
    from products import products, reorder_point
    p = products[0]
    send_kanban_email(p, 14, reorder_point(p))
    print("Test e-postasi gonderildi:", RECIPIENT)