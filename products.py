import math

Z = 1.65  # %95 hizmet seviyesi

# Her QR = 1 paket. pack = bir paketteki miktar, order = siparis miktari
products = [
    {"sku": "beans", "name": "Coffee beans", "unit": "kg",  "pack": 1,   "d": 4,   "sigma": 1,  "L": 3, "order": 20,   "stock": 18},
    {"sku": "milk",  "name": "Milk",         "unit": "L",   "pack": 1,   "d": 18,  "sigma": 4,  "L": 1, "order": 60,   "stock": 30},
    {"sku": "cups",  "name": "Paper cups",   "unit": "pcs", "pack": 50,  "d": 150, "sigma": 30, "L": 3, "order": 1000, "stock": 650},
    {"sku": "lids",  "name": "Cup lids",     "unit": "pcs", "pack": 50,  "d": 150, "sigma": 30, "L": 3, "order": 1000, "stock": 700},
    {"sku": "sugar", "name": "Sugar sticks", "unit": "pcs", "pack": 100, "d": 200, "sigma": 40, "L": 5, "order": 2000, "stock": 1600},
]


def safety_stock(p):
    return math.ceil(Z * p["sigma"] * math.sqrt(p["L"]))


def reorder_point(p):
    return p["d"] * p["L"] + safety_stock(p)


if __name__ == "__main__":
    for p in products:
        ss = safety_stock(p)
        rop = reorder_point(p)
        durum = "SIPARIS VER" if p["stock"] <= rop else "OK"
        print(f'{p["name"]:13} stok={p["stock"]:5}  SS={ss:3}  ROP={rop:5}  {durum}')