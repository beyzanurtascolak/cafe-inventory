import time
import cv2
from products import products, reorder_point
from firebase_db import get_stock, update_stock
from alerts import send_kanban_email

by_sku = {p["sku"]: p for p in products}
mode = "OUT"
message = "QR kodu kameraya goster"
last_code, last_time = None, 0

cam = cv2.VideoCapture(0)
detector = cv2.QRCodeDetector()

while True:
    ok, frame = cam.read()
    if not ok:
        print("Kamera acilamadi")
        break

    try:
        code, points, _ = detector.detectAndDecode(frame)
    except cv2.error:
        continue  # OpenCV bu kareyi okuyamadi, sonrakine gec
    code = code.split("sku=")[-1]

    # ayni QR'i 3 saniye icinde tekrar sayma
    if code in by_sku and (code != last_code or time.time() - last_time > 3):
        last_code, last_time = code, time.time()
        p = by_sku[code]
        stock = get_stock(code)                      # buluttan oku
        if mode == "OUT" and stock < p["pack"]:
            message = f'{p["name"]}: yeterli stok yok!'
        else:
            new_stock = stock + p["pack"] if mode == "IN" else stock - p["pack"]
            update_stock(code, new_stock, mode, p["pack"])   # buluta yaz
            rop = reorder_point(p)
            message = f'{p["name"]} {mode}: stok = {new_stock} {p["unit"]}'
            if new_stock <= rop:
                message += f"  (ROP {rop} - SIPARIS VER!)"
            # e-Kanban: stok bu okutmada ROP'un altina indiyse e-posta gonder
            if mode == "OUT" and new_stock <= rop < stock:
                send_kanban_email(p, new_stock, rop)
                message += "  E-POSTA GONDERILDI"
        print(message)

    if points is not None:
        cv2.polylines(frame, [points.astype(int)], True, (0, 255, 0), 3)
    cv2.putText(frame, f"MODE: {mode}  (O=out, I=in, Q=quit)", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)
    cv2.putText(frame, message, (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
    cv2.imshow("Cafe QR Scanner", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    if key == ord("o"):
        mode = "OUT"
    if key == ord("i"):
        mode = "IN"

cam.release()
cv2.destroyAllWindows()