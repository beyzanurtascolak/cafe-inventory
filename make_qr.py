import os
import qrcode
from PIL import Image, ImageDraw, ImageFont
from products import products

URL = "https://cafe-inventory-beyzanur-oyku.streamlit.app/Scan?sku="

os.makedirs("qr_labels", exist_ok=True)

for p in products:
    qr = qrcode.make(URL + p["sku"], box_size=10, border=2).convert("RGB")
    label = Image.new("RGB", (qr.width, qr.height + 70), "white")
    label.paste(qr, (0, 0))
    draw = ImageDraw.Draw(label)
    font = ImageFont.load_default(size=24)
    draw.text((15, qr.height + 5), p["name"], fill="black", font=font)
    draw.text((15, qr.height + 35), f'1 paket = {p["pack"]} {p["unit"]}', fill="black", font=font)
    label.save(f'qr_labels/{p["sku"]}.png')
    print("Olusturuldu:", f'qr_labels/{p["sku"]}.png')