# -*- coding: utf-8 -*-
"""Dựng mô hình 3D nhà máy chế biến hàu Vân Đồn (VD05126) từ dữ liệu trích bản vẽ BIMGroup.dwg.

Nguồn số liệu:
- BIMGroup.dwg -> DXF (ODA File Converter) -> "MẶT BẰNG CÔNG NĂNG TẦNG 1": phòng (lớp C-Wall, C-Panel),
  cửa (T-Door+Window), thiết bị (T-Furniture, lớp 0); lưới cột từ "MẶT BẰNG LƯỚI CỘT TẦNG 1" (blk.json).
- Mặt cắt: nền +0,000, trần +4,000, diềm mái ~+7,700, đỉnh mái ~+9,700.
- VD05126_PL01 khái toán + sơ đồ luồng công nghệ: nhiệt độ, loại panel, mã thiết bị TB.
Gốc tọa độ: góc tây nam nhà xưởng (mm). x = đông, y = bắc.

Chạy:  python build_3d.py <file_html_dau_ra>
"""
import json, os, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
BLK = json.load(open(os.path.join(HERE, "blk.json"), encoding="utf-8"))

NGUOI_THUC_HIEN = "Dương Quốc Đệ"   # người thực hiện (khung tên)
LOGO = os.path.join(HERE, "logo_nasa.png")   # logo NASA (bản thu nhỏ từ NASA-ND01_Logo)
H_TRAN = 4.0       # trần panel
H_MAI = 7.7        # diềm mái
H_DINH = 9.7       # đỉnh mái

B = []   # [x1,y1,x2,y2,z1,z2,MAT,(rot)]  (m)
L = []   # [text,x,y,z,size,kind]
ROT = [] # khối xoay: [cx,cy,len,thk,z1,z2,angle_deg,MAT]

def box(x1, y1, x2, y2, z1, z2, mat):
    """Hộp theo mm (x,y) và m (z)."""
    if x2 < x1: x1, x2 = x2, x1
    if y2 < y1: y1, y2 = y2, y1
    if x2 - x1 < 1 or y2 - y1 < 1 or z2 <= z1: return
    B.append([round(x1/1000, 3), round(y1/1000, 3), round(x2/1000, 3), round(y2/1000, 3), round(z1, 3), round(z2, 3), mat])

def label(t, x, y, z=0.05, s=0.9, k="room"):
    L.append([t, round(x/1000, 2), round(y/1000, 2), z, s, k])

# ---------------------------------------------------------------- vật liệu
# [r,g,b,opacity,group]
M = {
 "DAT":     [0.80, 0.81, 0.78, 1, "main"],
 "SAN":     [0.78, 0.78, 0.76, 1, "main"],
 "SAN_XAY": [0.86, 0.84, 0.80, 1, "main"],
 "EPOXY":   [0.55, 0.72, 0.62, 1, "main"],
 "EPOXY_K": [0.62, 0.70, 0.80, 1, "main"],
 "EPOXY_D": [0.58, 0.64, 0.82, 1, "main"],
 "SAN_HO":  [0.70, 0.70, 0.66, 1, "main"],
 "XAY":     [0.93, 0.88, 0.80, 1, "wall"],
 "PU125":   [0.86, 0.90, 0.98, 1, "wall"],
 "PU100":   [0.90, 0.94, 0.99, 1, "wall"],
 "PU50":    [0.97, 0.97, 0.95, 1, "wall"],
 "KINH":    [0.55, 0.75, 0.90, 0.35, "wall"],
 "TRAN125": [0.82, 0.87, 0.96, 0.55, "ceil"],
 "TRAN100": [0.86, 0.91, 0.98, 0.55, "ceil"],
 "TRAN50":  [0.95, 0.95, 0.93, 0.55, "ceil"],
 "TRANXAY": [0.95, 0.93, 0.90, 0.55, "ceil"],
 "MAI":     [0.60, 0.66, 0.74, 0.30, "roof"],
 "COT":     [0.55, 0.58, 0.62, 1, "roof"],
 "CUA_TRUOT": [0.20, 0.45, 0.80, 1, "main"],
 "CUA":     [0.95, 0.60, 0.15, 1, "main"],
 "IQF":     [0.30, 0.55, 0.85, 1, "main"],
 "IQF_CHO": [0.30, 0.55, 0.85, 0.22, "main"],
 "TUDONG_CHO": [0.45, 0.45, 0.80, 0.22, "main"],
 "INOX":    [0.72, 0.76, 0.80, 1, "main"],
 "BANGTAI": [0.20, 0.55, 0.40, 1, "main"],
 "MAYRUA":  [0.25, 0.65, 0.70, 1, "main"],
 "DANLANH": [0.07, 0.28, 0.68, 1, "main"],
 "MAY":     [0.35, 0.50, 0.65, 1, "main"],
 "TUDIEN":  [0.80, 0.82, 0.70, 1, "main"],
 "MBA":     [0.45, 0.50, 0.35, 1, "main"],
 "TU":      [0.65, 0.72, 0.80, 1, "main"],
 "GHE":     [0.70, 0.55, 0.40, 1, "main"],
 "TBVS":    [0.97, 0.97, 0.97, 1, "main"],
 "BAN":     [0.78, 0.62, 0.45, 1, "main"],
 "THANG":   [0.72, 0.72, 0.70, 1, "main"],
 "DUONG":   [0.45, 0.46, 0.48, 1, "main"],
 "CO":      [0.55, 0.72, 0.45, 1, "main"],
 # thiết bị đề xuất R02
 "MAYNEN":  [0.85, 0.70, 0.15, 1, "main"],
 "BINH":    [0.78, 0.74, 0.55, 1, "main"],
 "BOM":     [0.30, 0.40, 0.70, 1, "main"],
 "PHE":     [0.55, 0.60, 0.70, 1, "main"],
 "DANNGUNG":[0.45, 0.62, 0.55, 1, "t2"],
 "CHILLER": [0.35, 0.50, 0.65, 1, "main"],
 "BON":     [0.72, 0.80, 0.88, 1, "main"],
 "CONT":    [0.80, 0.82, 0.85, 1, "main"],
 "BANGCAO": [0.50, 0.40, 0.30, 1, "main"],
 "MAYNGHIEN": [0.55, 0.35, 0.25, 1, "main"],
 "MAYDA":   [0.40, 0.70, 0.90, 1, "main"],
 "FCU":     [0.12, 0.42, 0.82, 1, "main"],
 # tầng 2 (R03)
 "SAN2":    [0.80, 0.79, 0.76, 1, "t2"],
 "XAY2":    [0.95, 0.91, 0.84, 1, "t2"],
 "KINH2":   [0.45, 0.68, 0.88, 0.45, "t2"],
 "LANCAN":  [0.55, 0.75, 0.90, 0.30, "t2"],
 # R05: mái theo phối cảnh, sàn dàn ngưng
 "PV":      [0.13, 0.20, 0.42, 0.92, "roof"],
 "MAIBANG": [0.86, 0.87, 0.88, 1, "roof"],
 "OPMAI":   [0.93, 0.94, 0.95, 1, "roof"],
 "SANMAI":  [0.70, 0.71, 0.70, 1, "t2"],
 "LANCAN_M":[0.40, 0.45, 0.50, 1, "t2"],
 "TAYVIN":  [0.30, 0.33, 0.36, 1, "main"],
}
PANEL_T = {"PU125": 125, "PU100": 100, "PU50": 50, "XAY": 100}
TRAN = {"PU125": "TRAN125", "PU100": "TRAN100", "PU50": "TRAN50", "XAY": "TRANXAY"}
SAN = {"PU125": "EPOXY_D", "PU100": "EPOXY_K", "PU50": "EPOXY", "XAY": "SAN_XAY"}

# ---------------------------------------------------------------- phòng
# (tên hiển thị, x1, y1, x2, y2, loại vách, các cạnh có vách "SNEW", nhiệt độ, vị trí nhãn | None)
R = [
 # khối văn phòng – phụ trợ (tường xây)
 ("PHÒNG ĂN NHÂN VIÊN", 200, 200, 17700, 10025, "XAY", "SNEW", "", (8500, 9000)),
 ("", 200, 10025, 11299, 13899, "XAY", "NEW", "", None),
 ("P. TIẾP KHÁCH", 17800, 200, 22600, 7600, "XAY", "SNEW", "", None),
 ("SẢNH ĐÓN KHÁCH & NVVP", 22700, 200, 28700, 10025, "XAY", "S", "", (25700, 8000)),
 ("GT SẢN PHẨM", 28800, 200, 34100, 6650, "XAY", "SNEW", "", None),
 ("WC KHÁCH", 11399, 11602, 14900, 13801, "XAY", "SNEW", "", None),
 ("WC NHÀ ĂN", 11199, 15201, 14900, 17899, "XAY", "SNEW", "", None),
 ("BẾP ĂN NV", 200, 13999, 8500, 17900, "XAY", "SNEW", "", None),
 ("SẢNH CÔNG NHÂN", 200, 18000, 15000, 23400, "XAY", "W", "", (6000, 19800)),
 ("CHILLER NƯỚC · BƠM · KHÍ NÉN", 200, 23500, 10950, 31828, "XAY", "SNEW", "", (5600, 31000)),
 ("P. ĐK MÁY LẠNH", 11050, 23500, 14900, 31828, "XAY", "SNEW", "", (13000, 22800)),
 ("PHÒNG MÁY NH₃", 200, 31928, 11950, 51950, "XAY", "SNEW", "", (6000, 51000)),
 ("CHỨA HÀU XÔ", 12050, 31928, 14900, 51950, "XAY", "SNEW", "", None),
 ("P. BỒN DẦU", 200, 52050, 7500, 54447, "XAY", "SNEW", "", None),
 ("CỤM MÁY PHÁT ĐIỆN", 200, 54547, 7500, 63800, "XAY", "SNEW", "", None),
 ("P. HẠ THẾ", 7600, 52050, 14900, 57950, "XAY", "SNEW", "", (11250, 54900)),
 ("CC KHÍ", 7600, 58050, 9300, 63800, "XAY", "SNEW", "", None),
 ("P. MBA", 9400, 58050, 14900, 63800, "XAY", "SNEW", "", (12000, 59000)),
 # khối WC, thay đồ
 ("", 16800, 11800, 22270, 16025, "XAY", "SNEW", "", None),
 ("", 22370, 11800, 29000, 16025, "XAY", "SNEW", "", None),
 ("", 16800, 17300, 23100, 21950, "XAY", "SNEW", "", None),
 ("", 23200, 17300, 29000, 21950, "XAY", "SNEW", "", None),
 ("", 16800, 22050, 23100, 26400, "XAY", "SNEW", "", None),
 ("", 23200, 22050, 29000, 27700, "XAY", "SNEW", "", None),
 ("", 16800, 27800, 22270, 31700, "XAY", "SNEW", "", None),
 ("", 22370, 27800, 29000, 31700, "XAY", "SNEW", "", None),
 ("LAB · P.T NO", 16700, 31800, 29100, 38300, "PU50", "SNEW", "", None),
 # khối panel phía nam
 ("KHO XỐP · BAO BÌ", 64625, 200, 69525, 10000, "PU50", "SNEW", "", None),
 ("P. XUẤT HÀNG", 69625, 200, 78800, 10000, "PU100", "SNEW", "0–10 °C", None),
 ("IQF – CẤP ĐÔNG", 30900, 11900, 51950, 31650, "PU50", "SNEW", "22 °C", (41000, 13400)),
 ("ĐÓNG GÓI HÀU NGUYÊN CON", 30900, 31750, 46950, 38250, "PU50", "SNEW", "22 °C", (39500, 33000)),
 # khu NL (DH07) chia đôi (anh Đệ chốt 10/12/2026): nửa nam kho bột, nửa bắc kho phô mai 0–4 °C
 ("KHO BỘT", 47050, 31750, 51950, 34950, "PU50", "SNEW", "22 °C", (49500, 33900)),
 ("KHO PHÔ MAI", 47050, 35050, 51950, 38250, "PU100", "SNEW", "0–4 °C", (49800, 37000)),
 ("P. ĐÓNG GÓI HÀNG", 52050, 11900, 66950, 19150, "PU50", "SNEW", "22 °C", (59500, 18400)),
 ("KHU CHẾ BIẾN", 52050, 19250, 66950, 38250, "PU50", "SNEW", "22 °C", None),
 ("KHO MÁT TB9 – NGĂN 1", 67050, 11900, 78800, 19950, "PU100", "SNEW", "0–4 °C", (72900, 17000), 3.5),
 ("KHO MÁT TB9 – NGĂN 2", 67050, 20050, 78800, 28000, "PU100", "SNEW", "0–4 °C", (72900, 23000), 3.5),
 ("ĐÓNG GÓI RUỘT", 67050, 28100, 78800, 38250, "PU50", "SNEW", "22 °C", (72900, 28900)),
 # khối panel phía bắc
 ("RỬA HÀU XÔ · TÁCH RUỘT", 16700, 40050, 51950, 51950, "PU50", "SNEW", "22 °C", (23000, 46000)),
 ("RỬA RUỘT", 52050, 40050, 66950, 51950, "PU50", "SNEW", "22 °C", (59500, 51000)),
 ("NHẬP RUỘT", 67050, 40050, 78800, 48950, "PU50", "SNEW", "22 °C", None),
 ("KHO MÁT TB8 · CHỨA RUỘT (CS20)", 67050, 49050, 78800, 51950, "PU100", "SNEW", "+5 °C", (72400, 50700), 3.5),
 # dải phía bắc
 ("NHẬP & PHÂN LOẠI HÀU XÔ", 15000, 52050, 31310, 64000, "XAY", "", "", None),
 ("KHO XỐP", 31410, 52050, 34310, 63900, "XAY", "SNEW", "", None),
 ("KHU VỎ: NGHIỀN · RỬA · PHÂN LOẠI · XÂU VỎ", 34410, 52050, 69225, 64000, "XAY", "SEW", "", (51800, 63000)),
 ("P. KỸ THUẬT", 69425, 58050, 78667, 63800, "XAY", "SW", "", None),
 ("KT XL NƯỚC", 69425, 52050, 73950, 57950, "XAY", "SNEW", "", None),
 ("KHO HÓA CHẤT", 74050, 52050, 78800, 54950, "XAY", "SNEW", "", None),
 ("RÁC NGUY HẠI", 74050, 55050, 78800, 57950, "XAY", "SNEW", "", None),
 # nhà bảo vệ ngoài nhà xưởng
 ("P. BẢO VỆ", -5000, 57000, -2000, 62000, "XAY", "SNEW", "", None),
 ("BẢO VỆ", 67000, -9998, 72000, -7498, "XAY", "SNEW", "", None),
]
# kho đông: 6 module 5,05 × 9,8 m (CALC-L01: CS30 TB4 4 t, CS40 TB5 3 t, mỗi module 5 × 9,9 × 3,5 m; mỗi GĐ 1 module)
KD = [("TB4 · GĐ1", "4 t"), ("TB4 · GĐ2", "4 t"), ("TB4 · GĐ3", "4 t"), ("TB5 · GĐ1", "3 t"), ("TB5 · GĐ2", "3 t"), ("TB5 · GĐ3", "3 t")]
KD_W = (64525 - 34200) / 6
KD_X = [round(34200 + k * KD_W) for k in range(7)]
for k, (n, cap) in enumerate(KD):
    R.append((n, KD_X[k] + (0 if k == 0 else 50), 200, KD_X[k + 1] - 50, 10000, "PU125", "SNEW", "−20 °C · " + cap, None, 3.5))
COLD = {"PU125", "PU100"}

# ---------------------------------------------------------------- cửa (từ bản vẽ)
DOORS = []   # (axis 'x'|'y', toạ độ vách, từ, đến, loại)
for i in BLK["ins"]:
    lay, name, ix, iy, rot = i[0], i[1], i[2], i[3], i[4] % 360
    bx1, by1, bx2, by2 = i[5:9]
    if lay != "T-Door+Window": continue
    glass = name in ("*U637", "*U638", "*U639", "*U640", "*U641", "*U642", "*U643")
    if name.startswith("Sliding"):
        DOORS.append(("x", iy, ix - 1200, ix + 1200, "truot")); continue
    if name == "*U639": continue   # góc vát kính – bỏ qua
    if rot in (0, 180):
        DOORS.append(("x", iy, bx1 + 30, bx2 - 30, "kinh" if glass else "cua"))
    else:
        DOORS.append(("y", ix, by1 + 30, by2 - 30, "kinh" if glass else "cua"))

for k in range(6):
    a, b = KD_X[k], KD_X[k + 1]
    if not any(d[0] == "x" and abs(d[1] - 10000) < 320 and a < (d[2] + d[3]) / 2 < b for d in DOORS):
        m = (a + b) / 2; DOORS.append(("x", 10000, m - 750, m + 750, "cua"))

# cửa phía đông khu NL (y 34,1–35,9 m) trùng vách chia đôi -> dời xuống kho bột; kho phô mai dùng cửa phía bắc
DOORS[:] = [d for d in DOORS if not (d[0] == "y" and abs(d[1] - 51988) < 320 and d[2] < 35000 < d[3])]
DOORS.append(("y", 51950, 32300, 34100, "cua"))

def cut(axis, c, a, b):
    """Trả về các đoạn còn lại sau khi trừ ô cửa, và danh sách cửa trúng vách."""
    hits = [d for d in DOORS if d[0] == axis and abs(d[1] - c) < 320 and d[3] > a and d[2] < b]
    segs, cur = [], a
    for d in sorted(hits, key=lambda d: d[2]):
        s, e = max(a, d[2]), min(b, d[3])
        if s > cur: segs.append((cur, s))
        cur = max(cur, e)
    if cur < b: segs.append((cur, b))
    return segs, hits

DOOR_DONE = set()
def wall(axis, c, a, b, inward, t, mat, cold, h=H_TRAN):
    """axis 'x': vách chạy theo x tại y=c; inward=+1/-1 hướng vào phòng."""
    segs, hits = cut(axis, c, a, b)
    c2 = c + inward * t
    for s, e in segs:
        if axis == "x": box(s, c, e, c2, 0, h, mat)
        else: box(c, s, c2, e, 0, h, mat)
    for d in hits:
        s, e = max(a, d[2]), min(b, d[3])
        hd = 2.5 if cold else 2.2
        if d[4] == "kinh":
            if axis == "x": box(s, c, e, c2, 0, h, "KINH")
            else: box(c, s, c2, e, 0, h, "KINH")
            continue
        if axis == "x": box(s, c, e, c2, hd, h, mat)
        else: box(c, s, c2, e, hd, h, mat)
        key = (axis, round(d[1] / 400), round(d[2] / 400))
        if key in DOOR_DONE: continue
        DOOR_DONE.add(key)
        dm = "CUA_TRUOT" if (cold or d[4] == "truot") else "CUA"
        w = 60
        if axis == "x": box(s, d[1] - w, e, d[1] + w, 0, hd, dm)
        else: box(d[1] - w, s, d[1] + w, e, 0, hd, dm)

AREA = []
for row in R:
    (name, x1, y1, x2, y2, vt, sides, temp, lp) = row[:9]
    h = row[9] if len(row) > 9 else H_TRAN
    t = PANEL_T[vt]
    cold = vt in COLD
    box(x1, y1, x2, y2, 0, 0.02, SAN[vt])
    if "S" in sides: wall("x", y1, x1, x2, +1, t, vt, cold, h)
    if "N" in sides: wall("x", y2, x1, x2, -1, t, vt, cold, h)
    if "W" in sides: wall("y", x1, y1, y2, +1, t, vt, cold, h)
    if "E" in sides: wall("y", x2, y1, y2, -1, t, vt, cold, h)
    if sides:
        box(x1, y1, x2, y2, h, h + t / 1000, TRAN[vt])
    if name:
        cx, cy = lp if lp else ((x1 + x2) / 2, (y1 + y2) / 2)
        w = (x2 - x1) / 1000
        s = 1.3 if w > 14 else (1.0 if w > 7 else (0.7 if w > 5.5 else 0.55))
        label(name, cx, cy, 0.06, s, "room")
        if temp: label(temp, cx, cy - s * 1600, 0.06, s * 0.85, "temp")
        AREA.append((name, round((x2 - x1) * (y2 - y1) / 1e6, 1), temp, vt))

# nhãn khu WC – thay đồ
label("WC & THAY ĐỒ KHU SẠCH", 22900, 16650, 0.06, 0.8, "room")
label("WC & THAY ĐỒ KHU THÔ", 22900, 27750, 0.06, 0.8, "room")
label("CẦU THANG", 31450, 8400, 0.06, 0.6, "room")
label("HÀNH LANG", 56000, 10950, 0.06, 0.8, "room")
label("HÀNH LANG", 48000, 39150, 0.06, 0.8, "room")
for t, x, y in [("KHU NGHIỀN VỎ", 37500, 61500), ("KHU ĐÓNG GÓI VỎ", 37500, 57500), ("SÂN XÂU VỎ", 49000, 57000),
                ("KHU RỬA VỎ", 61100, 60800), ("KHU PHÂN LOẠI VỎ", 60500, 55200), ("TÁCH RUỘT (TB14)", 38500, 51000)]:
    label(t, x, y, 0.06, 0.8, "room")

# ---------------------------------------------------------------- nền, sân, mái, cột
# sân trong lô đất 90 x 80 m (mép dưới vát)
LOT = [[-5000, -2000], [3000, -10000], [85000, -10000], [85000, 70000], [-5000, 70000]]
box(15000, 52050, 34410, 64000, 0, 0.02, "SAN_HO")      # sân nhập hàu (có mái)
box(29100, 10100, 30800, 38350, 0, 0.02, "EPOXY")      # hành lang dọc
box(30800, 10100, 78800, 11800, 0, 0.02, "EPOXY")
box(16700, 38350, 78800, 39950, 0, 0.02, "EPOXY")
box(15000, 0, 16700, 64000, 0, 0.015, "SAN")
box(-5000, -10000, 85000, -7000, 0, 0.01, "DUONG")     # đường trước cổng
# cột thép theo lưới cột
seen = set()
COLS = []
for v in BLK["cols"]:
    if v[0] != "INSERT": continue
    cx, cy = (v[2] + v[4]) / 2, (v[3] + v[5]) / 2
    k = (round(cx / 200), round(cy / 200))
    if k in seen: continue
    seen.add(k)
    box(v[2], v[3], v[4], v[5], 0, H_MAI, "COT")
    COLS.append((cx, cy))
# mái theo phối cảnh (R05): xưởng 2 nhịp lớn ~27 m, đỉnh chạy đông – tây, phủ pin mặt trời; khối văn phòng 2 tầng mái bằng;
# tường chắn mái (ốp tôn trắng) bao quanh tới +8,6 m; phòng máy NH₃ không lợp tôn (sàn đặt dàn ngưng).
RZ = []  # khối xoay quanh trục đứng: [cx, cy, dài, dày, z1, z2, góc°, MAT] (m)
H_TCM = 8.6
def roof_span(y1, y2, x1, x2, slopes="SN"):
    mid = (y1 + y2) / 2
    run = (y2 - y1) / 2 / 1000
    ang = math.degrees(math.atan2(H_DINH - H_MAI, run))
    ln = math.hypot(run, H_DINH - H_MAI)
    zc = (H_MAI + H_DINH) / 2
    cx, w = (x1 + x2) / 2000, (x2 - x1) / 1000
    if "S" in slopes: ROT.append([cx, (y1 + mid) / 2000, w, ln, zc, ang, "PV"])
    if "N" in slopes: ROT.append([cx, (mid + y2) / 2000, w, ln, zc, -ang, "PV"])
    for x in (x1, x2):   # tường hồi tam giác đơn giản hoá: bậc thang
        for k in range(4):
            z = H_MAI + (H_DINH - H_MAI) * (k + 1) / 4
            d = (y2 - y1) / 2 * (1 - (k + 1) / 4)
            box(x - 50, mid - d - 1, x + 50, mid + d + 1, H_MAI + (H_DINH - H_MAI) * k / 4, z, "OPMAI")
roof_span(10000, 37000, 29101, 79001)                     # nhịp 1
mid2 = 50500
run2 = 13.5; ang2 = math.degrees(math.atan2(H_DINH - H_MAI, run2)); ln2 = math.hypot(run2, H_DINH - H_MAI)
ROT.append([(12050 + 79001) / 2000, (37000 + mid2) / 2000, (79001 - 12050) / 1000, ln2, (H_MAI + H_DINH) / 2, ang2, "PV"])
ROT.append([(12050 + 79001) / 2000, (mid2 + 64000) / 2000, (79001 - 12050) / 1000, ln2, (H_MAI + H_DINH) / 2, -ang2, "PV"])
for x in (12050, 79001):
    for k in range(4):
        d = 13500 * (1 - (k + 1) / 4)
        box(x - 50, mid2 - d - 1, x + 50, mid2 + d + 1, H_MAI + (H_DINH - H_MAI) * k / 4, H_MAI + (H_DINH - H_MAI) * (k + 1) / 4, "OPMAI")
# mái bằng khối văn phòng 2 tầng, phụ trợ
for r in [(0, 0, 12050, 31928), (12050, 0, 29101, 34000), (29101, 0, 79001, 10000), (12050, 34000, 29101, 37000), (0, 51950, 12050, 64000)]:
    box(*r, 7.5, 7.7, "MAIBANG")
# tường chắn mái / ốp tôn bao quanh
for (x1, y1, x2, y2, z1) in [(0, 0, 79001, 200, 7.5), (0, 0, 200, 34000, 7.5), (0, 34000, 200, 46000, 4.0), (0, 47200, 200, 64000, 4.0), (0, 63800, 73001, 64000, 4.0),
                             (78801, 0, 79001, 10000, 7.5), (78801, 10000, 79001, 58000, 4.0)]:
    box(x1, y1, x2, y2, z1, H_TCM, "OPMAI")
RZ.append([76.0, 61.0, math.hypot(6, 6), 0.2, 4.0, H_TCM, -45, "OPMAI"])
# tường thấp ngăn mái bằng văn phòng với mái xưởng
box(29101, 10000, 79001, 10200, 7.7, 8.2, "OPMAI"); box(29101, 10000, 29301, 37000, 7.7, 8.2, "OPMAI")

# ---------------------------------------------------------------- thiết bị
def ins(name):
    return [i for i in BLK["ins"] if i[1] == name]

# IQF: 3 vị trí trên bản vẽ, GĐ1 lắp 1 dây chuyền
IQF = [(36450, 16450, 40050, 26450), (42050, 16450, 45650, 26450), (47150, 16450, 50750, 26450)]
for k, (x1, y1, x2, y2) in enumerate(IQF):
    box(x1, y1, x2, y2, 0, 3.0, "IQF" if k == 0 else "IQF_CHO")
label("IQF 500 kg/h · TB6 · −46 °C", 38250, 15700, 3.1, 0.55, "equip")
label("chừa IQF GĐ2, GĐ3", 47100, 15700, 0.08, 0.55, "equip")
box(30900, 20750, 33900, 23600, 0, 2.6, "TUDONG_CHO"); box(30900, 23600, 33900, 26450, 0, 2.6, "TUDONG_CHO")
label("tủ đông gió TB3 (GĐ2)", 32400, 19900, 0.08, 0.5, "equip")
# băng tải tách ruột 3 tầng TB14
for i in ins("Line BC-Copy001-Copy001"):
    x1, y1, x2, y2 = i[5:9]
    box(x1 + 200, y1, x2 - 200, y2, 0, 1.6, "BANGTAI")
label("băng tải tách ruột 3 tầng TB14", 38500, 41200, 0.08, 0.55, "equip")
box(47738, 40050, 51950, 42133, 0, 1.0, "INOX")
# máy rửa ruột sục khí TB10
for i in ins("bubble washing machine"):
    s = [v for v in i[9] if v[0] == "LWPOLYLINE"][0]
    box(s[1], s[2], s[3], s[4], 0, 1.2, "MAYRUA")
label("máy rửa ruột sục khí TB10", 58500, 40800, 0.08, 0.55, "equip")
# bàn định lượng / đóng túi ruột
for i in ins("sf-2.0t"):
    for s in i[9]:
        if s[0] == "LWPOLYLINE": box(s[1], s[2], s[3], s[4], 0, 0.9, "INOX")
label("bàn đóng túi ruột (TB12)", 68700, 38700 - 1600, 0.95, 0.45, "equip")
# thiết bị khu vỏ
for i in ins("mep260820_1034-Copy001"):
    for s in i[9]:
        box(s[1], s[2], s[3], s[4], 0, 0.9, "INOX")
# (khối "cụm chiller" của bản vẽ được thay bằng bố trí phòng máy NH3 đề xuất ở cuối file)
# tủ điều khiển phòng ĐK máy lạnh
for i in ins("A$C92cca45d"):
    for s in i[9]:
        if s[0] == "INSERT": box(s[1], s[2], s[3], s[4], 0, 2.0, "TUDIEN")
# MBA
for i in ins("mep_260825V2_98"):
    box(i[5], i[6], i[7], i[8], 0, 1.8, "MBA")

# đồ nội thất dạng hình chữ nhật (tủ, ghế, tủ điện, tủ trung thế)
FURN_PL = json.load(open(os.path.join(HERE, "furn.json"), encoding="utf-8"))
for x1, y1, x2, y2 in FURN_PL:
    w, h = x2 - x1, y2 - y1
    if {w, h} <= {500, 600}: box(x1, y1, x2, y2, 0, 1.8, "TU")
    elif (w, h) in ((1600, 1000), (1400, 1300), (2000, 1300)): box(x1, y1, x2, y2, 0, 0.45, "GHE")
    elif (w, h) == (800, 1000): box(x1, y1, x2, y2, 0, 2.0, "TUDIEN")
    elif (w, h) == (500, 1220): box(x1, y1, x2, y2, 0, 2.0, "TUDIEN")
# thiết bị vệ sinh, bàn ăn
for i in BLK["ins"]:
    n = i[1]
    x1, y1, x2, y2 = i[5:9]
    if n.startswith("toilet"): box(x1 + 150, y1 + 150, x2 - 150, y2 - 150, 0, 0.8, "TBVS")
    elif n == "Urinal": box(x1, y1, x2, y2, 0.4, 1.0, "TBVS")
    elif n == "Sink": box(x1, y1, x2, y2, 0.75, 0.9, "TBVS")
    elif n == "shower": box(x1 + 100, y1 + 100, x2 - 100, y2 - 100, 0, 0.05, "TBVS")
    elif n == "ban an": box(x1, y1 + 500, x2, y2 - 500, 0, 0.75, "BAN")
# cầu thang
Z2 = 4.5          # cao độ sàn tầng 2 (giả định: kho 3,5 m + trần panel + dầm sàn)
H2 = 3.0          # cao tầng 2 tới trần
def stair(x1, y1, x2, y2, along="x", n=27, rev=False):
    for k in range(n):
        z = Z2 * ((n - k) if rev else (k + 1)) / n
        if along == "x":
            a = x1 + (x2 - x1) * k / n; b = x1 + (x2 - x1) * (k + 1) / n
            box(a, y1, b, y2, z - 0.18, z, "THANG")
        else:
            a = y1 + (y2 - y1) * k / n; b = y1 + (y2 - y1) * (k + 1) / n
            box(x1, a, x2, b, z - 0.18, z, "THANG")
stair(5000, 21950, 15000, 23400, "x")
stair(29600, 6750, 34100, 8300, "x", rev=True)   # lên về phía tây, ra sảnh tầng 2

# ================================================================ ĐỀ XUẤT BỐ TRÍ (R02)
# Thiết bị trong danh mục khái toán GĐ1 nhưng chưa có vị trí trên bản vẽ. Nhãn tím = đề xuất.
CY = []   # trụ đứng: [cx, cy, r, z1, z2, MAT] (m)
CYH = []  # trụ nằm dọc trục y: [cx, cy, r, dài, z tâm, MAT] (m)
def cyl(cx, cy, r, z1, z2, mat): CY.append([cx / 1000, cy / 1000, r / 1000, z1, z2, mat])
def cylh(cx, y1, y2, r, zc, mat): CYH.append([cx / 1000, (y1 + y2) / 2000, r / 1000, (y2 - y1) / 1000, zc, mat])
def prop(t, x, y, z=0.08, s=0.5): label(t, x, y, z, s, "prop")

# --- dàn lạnh: treo sát trần, thổi theo chiều ngắn phòng, tránh nằm trên cửa
EVAP = [
 (77800, 3500, 78700, 6500, "dàn tách ẩm"),          # P. xuất hàng, vách đông
 (77800, 14500, 78700, 17500, "C.EVP 10 · CS50-1"),         # kho mát TB9 ngăn 1
 (77800, 22500, 78700, 25500, "C.EVP 10 · CS50-2"),         # kho mát TB9 ngăn 2
 (77800, 49300, 78700, 51700, "C.EVP 08 · CS20"),           # kho mát TB8 – chứa ruột
 (47200, 35700, 48000, 37500, "dàn kho phô mai"),     # kho phô mai 0–4 °C, vách tây
]
# dàn C.EVP 07 treo trần, mỗi module kho đông 1 dàn (ChonThietBiHeLanh: 7 kW/module, Te −29 °C)
for k in range(6):
    m = (KD_X[k] + KD_X[k + 1]) / 2
    box(m - 1100, 400, m + 1100, 1200, 2.5, 3.4, "DANLANH")
for k in range(6): prop("C.EVP 07 · 7 kW", (KD_X[k] + KD_X[k + 1]) / 2, 800, 3.45, 0.3)
for x1, y1, x2, y2, t in EVAP:
    box(x1, y1, x2, y2, 2.5, 3.4, "DANLANH")
    label(t, (x1 + x2) / 2 - (1200 if x2 > 77000 else 0), (y1 + y2) / 2 if x2 > 77000 else y1 - 600, 2.55, 0.45, "prop")

# --- phòng máy NH3 (R05): máy nén xếp sát vách ngoài phía tây (2 cửa ra ngoài y 33,7–35,5 và 48,4–50,2 m, chừa lối),
# bình hạ áp, bơm dịch vào phía trong (vách đông); bình chứa cao áp nằm dọc vách bắc (giáp P. bồn dầu – máy phát điện)
box(1500, 36500, 6300, 38500, 0, 2.3, "MAYNEN"); prop("MN1 −46 °C · 2 cấp 170,9 kW", 3900, 36000, 2.4, 0.42)
box(1500, 39700, 5900, 41700, 0, 2.3, "MAYNEN"); prop("MN2 −28 °C · 196 kW", 3700, 39200, 2.4, 0.42)
box(1500, 42900, 6500, 45200, 0, 2.5, "MAYNEN"); prop("MN3 +2 °C · 788,6 kW", 4000, 42400, 2.6, 0.42)
cylh(10700, 33000, 37500, 750, 1.6, "BINH"); prop("bình hạ áp −46 nằm Ø1500 × 4500", 10700, 32500, 2.4, 0.4)
for y in (33500, 37000): box(10200, y - 150, 11200, y + 150, 0, 0.9, "BINH")
cyl(10900, 39300, 450, 0.3, 3.3, "BINH"); prop("bình hạ áp −28 đứng Ø900", 10600, 38500, 3.4, 0.4)
cylh(10900, 41000, 44000, 450, 1.0, "BINH"); prop("bình hạ áp +1 Ø900 × 3000", 10700, 44500, 1.5, 0.4)
for (x, y) in ((8900, 33800), (8900, 34900), (9500, 38800), (9500, 39900)): box(x - 400, y - 300, x + 400, y + 300, 0, 0.8, "BOM")
prop("4 bơm dịch NH₃", 9000, 36000, 0.9, 0.4)
cyl(10900, 45600, 500, 0.3, 2.8, "BINH"); prop("bình trung gian", 10500, 46400, 2.9, 0.4)
cylh(8600, 41800, 43200, 300, 1.1, "BINH"); cylh(8600, 43800, 45100, 110, 1.1, "BINH")
prop("bình thermo Ø600, BTL thermo Ø219", 8600, 41200, 1.5, 0.35)
box(10300, 47000, 11100, 47800, 0, 2.0, "PHE"); prop("PHE TB31 · 550 kW", 10700, 48300, 2.1, 0.4)
CYX = []  # trụ nằm dọc trục x: [cx, cy, r, dài, z tâm, MAT] (m)
CYX.append([5.5, 51.0, 0.75, 5.0, 1.35, "BINH"]); prop("bình chứa cao áp nằm Ø1500 × 5000", 5500, 49800, 2.2, 0.4)
for x in (3700, 7300): box(x - 150, 50300, x + 150, 51700, 0, 0.65, "BINH")
# --- sàn đặt dàn ngưng trên phòng máy (không lợp tôn), 2 dàn ngưng bay hơi 876 kW
box(200, 31928, 11950, 51950, Z2 - 0.15, Z2, "SANMAI")
for (x1, y1, x2, y2) in [(11850, 31928, 11950, 51950), (200, 31928, 11950, 32028), (200, 51850, 11950, 51950)]:
    box(x1, y1, x2, y2, Z2, Z2 + 1.1, "LANCAN_M")
for x1 in (2500, 7000):
    box(x1 - 200, 36000, x1 + 2400, 46500, Z2, Z2 + 0.3, "SANMAI")
    box(x1, 36200, x1 + 2200, 46300, Z2 + 0.3, Z2 + 4.4, "DANNGUNG")
# thang thép ngoài nhà (sân phía tây) lên sàn dàn ngưng: rộng 1,2 m, 27 bậc, chiếu nghỉ trên, lối qua tường chắn mái
stair(-1500, 39200, -300, 45450, "y")
box(-1700, 45450, -200, 47200, Z2 - 0.15, Z2, "THANG")
box(0, 46000, 200, 47200, Z2 + 2.2, 8.6, "OPMAI")                  # lanh tô trên lối ra
for (x, y) in ((-1600, 45450), (-1600, 47100), (-300, 47100), (-1600, 39200)):
    box(x - 50, y - 50, x + 50, y + 50, 0, Z2 if y > 40000 else 0.9, "TAYVIN")
_ang = math.degrees(math.atan2(Z2, 6.25)); _ln = math.hypot(6.25, Z2)
for x in (-1550, -250):
    ROT.append([x / 1000, (39200 + 45450) / 2000, 0.05, _ln, Z2 / 2 + 0.9, _ang, "TAYVIN"])   # tay vịn dốc
for (x1, y1, x2, y2) in ((-1750, 45450, -1650, 47200), (-1750, 47100, -200, 47200)):
    box(x1, y1, x2, y2, Z2 + 1.0, Z2 + 1.1, "TAYVIN")
prop("thang thép lên sàn dàn ngưng", -2600, 42300, 2.5, 0.4)
label("2 dàn ngưng bay hơi 876 kW trên sàn mái phòng máy (không lợp tôn)", 6000, 35000, Z2 + 0.1, 0.5, "prop2")

# --- phòng chiller nước, bơm, khí nén
box(1000, 24300, 4200, 25600, 0, 1.9, "CHILLER"); prop("chiller TB1 · 200 kW", 2600, 26200, 2.0, 0.42)
cyl(7700, 28300, 1250, 0, 2.6, "BON"); prop("bồn nước lạnh 10 m³", 7700, 26600, 2.7, 0.42)
for k in range(5): box(1200 + k * 1100, 29700, 2000 + k * 1100, 30300, 0, 0.7, "BOM")
prop("5 bơm nước lạnh", 3700, 29200, 0.8, 0.4)
box(4800, 24300, 6000, 25100, 0, 1.2, "MAY"); cyl(6900, 24800, 400, 0, 1.8, "BINH"); prop("khí nén", 6000, 26200, 1.3, 0.4)

# --- tiếp nhận: container kho mát hàu xô TB7 (CĐT) ngoài sân bắc, bàn cân TB18
box(15500, 65000, 35500, 67850, 0, 3.5, "CONT"); prop("kho mát TB7 (CS10) · 20 × 2,85 × 3,5 m · 20 t · +5 °C", 25500, 64400, 3.6, 0.55)
box(17000, 54000, 20000, 55200, 0, 0.9, "INOX"); box(23000, 54000, 26000, 55200, 0, 0.9, "INOX")
prop("bàn cân tiếp nhận TB18", 21500, 53400, 1.0, 0.45)
# --- rửa, phân size: TB2 -> TB21 -> TB13 -> các module tách ruột TB14
box(18500, 44000, 21000, 51500, 0, 2.2, "MAYRUA"); prop("rửa hàu xô TB2 · 3 t/h", 19750, 51000, 2.3, 0.45)
box(18800, 42600, 20800, 43900, 0, 1.0, "INOX"); prop("cân băng tải TB21", 19800, 42000, 1.1, 0.4)
box(21000, 42300, 29600, 43700, 0, 1.1, "BANGTAI"); prop("phân size TB13 · 1,5 t/h", 25300, 44300, 1.2, 0.42)
# --- băng cào thu vỏ TB28 về khu nghiền vỏ, máy nghiền TB29
for x in (40450, 46650):
    box(x, 41500, x + 600, 57000, 0, 1.0, "BANGCAO")
    box(x - 850, 57000, x + 1450, 59400, 0, 2.0, "MAYNGHIEN")
prop("băng cào vỏ TB28", 43800, 53000, 1.1, 0.45); prop("máy nghiền vỏ TB29 × 2", 43800, 60100, 2.1, 0.45)
box(62500, 61300, 67500, 62900, 0, 1.8, "MAYRUA"); prop("rửa sọt, khay TB30", 65000, 60700, 1.9, 0.42)
# --- rửa ruột: hạ nhiệt, soi đèn; đóng túi ruột TB12
box(64600, 42000, 66600, 44500, 0, 1.0, "INOX"); prop("hạ nhiệt TB22", 65600, 41400, 1.1, 0.4)
box(64900, 45500, 66100, 48500, 0, 0.9, "INOX"); prop("soi đèn TB23", 65500, 49100, 1.0, 0.4)
box(72000, 31000, 75500, 32500, 0, 2.4, "MAY"); prop("định lượng, đóng túi TB12", 73750, 30400, 2.5, 0.45)
# --- đóng gói hàu nguyên con: kho đá vảy + máy đá TB11 trên khung, bàn đóng thùng TB20
box(31000, 36100, 33000, 38100, 0, 3.0, "PU100"); box(30800, 35900, 33200, 38300, 3.0, 4.3, "MAYDA")
prop("máy đá vảy TB11 15 t/ngày trên kho đá 2×2×3 m", 32000, 35300, 4.4, 0.42)
box(36000, 34000, 39000, 35200, 0, 0.9, "INOX"); box(41000, 34000, 44000, 35200, 0, 0.9, "INOX")
prop("bàn đóng thùng xốp TB20", 40000, 33400, 1.0, 0.45)
# --- chế biến SP5, SP6
box(53000, 33000, 55500, 35500, 0, 1.3, "INOX"); prop("nồi sốt, rót TB25", 54250, 32400, 1.4, 0.42)
box(56500, 33500, 59500, 34700, 0, 0.9, "INOX"); box(56500, 31000, 59500, 32200, 0, 0.9, "INOX")
prop("bàn xếp khay TB19", 58000, 35300, 1.0, 0.42)
box(56000, 25000, 63000, 26200, 0, 1.4, "BANGTAI"); prop("dây chuyền tẩm bột TB15", 59500, 24400, 1.5, 0.45)
# --- đóng gói hàng sau IQF
box(54000, 15000, 56500, 16200, 0, 1.6, "MAY"); prop("hàn khay TB16", 55250, 14400, 1.7, 0.42)
box(57500, 15200, 61000, 16100, 0, 1.3, "MAY"); prop("dò KL, cân, in mã TB17", 59250, 16700, 1.4, 0.42)
# --- FCU nước lạnh cho khu sạch 22 °C (anh Đệ chốt 10/12/2026), loại treo trần
# số FCU theo CALC-H02 (cột Y): DH01 tách ruột 3, DH02 rửa ruột 2, DH03 rửa hàu 4, DH04 nhập ruột 1, DH05 đóng gói ruột 1,
# DH06 đóng gói NC 1, DH07 khu NL 1, DH08 chế biến 2, DH09 đóng gói hàng 1, DH10 P.TNO 1, DH11 khu IQF 2  -> 19
FCU = {"IQF": [(35000, 29000), (46000, 29000)], "CB": [(56000, 22000), (62000, 30000)],
       "RR": [(56000, 50800), (62000, 50800)], "NR": [(73000, 44500)], "DGR": [(73000, 35000)],
       "DGH": [(59500, 13200)], "DGHN": [(39000, 37000)], "NL": [(49500, 32700)], "TNO": [(23000, 35000)],
       "TR": [(36000, 51000), (42000, 51000), (48000, 51000)], "RH": [(18000, 41000), (24000, 41000), (24000, 51000), (30000, 46000)]}
for pts in FCU.values():
    for x, y in pts: box(x - 700, y - 450, x + 700, y + 450, H_TRAN - 0.40, H_TRAN - 0.05, "FCU")   # FCU loại treo trần (ceiling suspended), treo dưới trần panel

# ================================================================ TẦNG 2 (R03)
# Theo "MẶT BẰNG TẦNG 2" trong BIMGroup.dwg (cùng hệ trục với tầng 1). Sàn +4,5 m (giả định), cao tầng 3,0 m.
# Khu giữa (x 29,1–78,8 m, y 10–40 m) là thông tầng xưởng – không có sàn.
def slab(x1, y1, x2, y2): box(x1, y1, x2, y2, Z2 - 0.15, Z2, "SAN2")
for r in [(0, 0, 29101, 21950), (0, 23400, 29101, 34000), (0, 21950, 5000, 23400), (15000, 21950, 29101, 23400),   # khối tây (chừa lỗ thang)
          (29101, 0, 79001, 6750), (29101, 8300, 79001, 10000), (29101, 6750, 29600, 8300), (34100, 6750, 79001, 8300),  # dải nam
          (12050, 34000, 29101, 52325), (66951, 39950, 79001, 52325), (62751, 52325, 79001, 58000), (62751, 58000, 73001, 64000)]:
    slab(*r)

def is_facade(axis, c):
    return (axis == "x" and (c < 400 or c > 63600)) or (axis == "y" and (c < 400 or c > 78600))

def wall2(axis, c, a, b, inward, door=None, full_glass=False):
    """Tường tầng 2; mặt ngoài có dải kính 0,9–2,6 m (như phối cảnh); door = toạ độ tâm cửa 1 m."""
    fac = is_facade(axis, c)
    t = 200 if fac else 100
    c2 = c + inward * t
    segs = [(a, b)] if door is None else [(a, door - 500), (door + 500, b)]
    def bx(s, e, z1, z2, m):
        if axis == "x": box(s, c, e, c2, Z2 + z1, Z2 + z2, m)
        else: box(c, s, c2, e, Z2 + z1, Z2 + z2, m)
    for s, e in segs:
        if full_glass: bx(s, e, 0, H2, "KINH2")
        elif fac: bx(s, e, 0, 0.9, "XAY2"); bx(s, e, 0.9, 2.6, "KINH2"); bx(s, e, 2.6, H2, "XAY2")
        else: bx(s, e, 0, H2, "XAY2")
    if door is not None: bx(door - 500, door + 500, 2.2, H2, "XAY2")

# (tên, x1, y1, x2, y2, cạnh có tường, cửa (cạnh, toạ độ), vị trí nhãn)
R2 = [
 ("PHÒNG HỌP ĐA NĂNG · 30 NG", 200, 200, 22421, 8000, "SNEW", ("N", 18000), None),
 ("KHỐI SX", 34201, 2300, 40801, 9800, "SNEW", ("S", 37500), None),
 ("VP CHUNG", 40901, 2300, 47451, 9800, "SNEW", ("S", 44200), None),
 ("P. KẾ TOÁN", 47551, 2300, 53951, 9800, "SNEW", ("S", 50700), None),
 ("P. GIÁM ĐỐC", 54051, 2300, 61226, 9800, "SNEW", ("S", 57600), None),
 ("PHÒNG HỌP · 10 NG", 61426, 200, 74201, 9800, "SNEW", ("W", 1250), None),
 ("ĐỒ BẢO HỘ · TB", 74301, 200, 78801, 9800, "SNEW", ("W", 8500), None),
 ("PHÒNG NGỦ NAM", 200, 8100, 14881, 15950, "SNEW", ("E", 9000), None),
 ("PHÒNG NGỦ NỮ", 200, 16050, 14881, 21950, "SNEW", ("E", 19000), None),
 ("WC NAM", 16737, 9900, 22330, 15890, "SNEW", ("W", 11000), None),
 ("WC NAM", 23940, 10000, 28900, 13390, "SNEW", ("W", 11700), None),
 ("WC NỮ", 22430, 13490, 28900, 17585, "SNEW", ("W", 15500), None),
 ("WC NỮ", 20296, 17712, 28900, 21950, "SNEW", ("S", 21500), None),
 ("KHO HK", 16737, 17627, 20196, 21950, "SNEW", ("W", 19800), None),
 ("PHÒNG ĐIỆN", 3991, 26100, 13081, 27950, "SNEW", ("S", 8500), None),
 ("PHÒNG GIẶT & PHƠI", 200, 28050, 13081, 34000, "SNEW", ("E", 30000), None),
 ("PTNO", 13181, 26100, 29000, 34000, "SNEW", ("S", 20000), None),
 ("KHO HÀU SẤY", 67151, 40150, 78801, 52125, "SNEW", ("S", 70000), None),
 ("KHO GIỮ TRỮ", 62951, 52325, 78801, 58000, "SNEW", ("S", 65000), (68000, 56000)),
 ("", 62951, 58000, 73001, 63800, "NEW", None, None),
]
for (n, x1, y1, x2, y2, sides, door, lp) in R2:
    dsd, dpos = door if door else (None, None)
    if "S" in sides: wall2("x", y1, x1, x2, +1, dpos if dsd == "S" else None)
    if "N" in sides: wall2("x", y2, x1, x2, -1, dpos if dsd == "N" else None)
    if "W" in sides: wall2("y", x1, y1, y2, +1, dpos if dsd == "W" else None)
    if "E" in sides: wall2("y", x2, y1, y2, -1, dpos if dsd == "E" else None)
    if n:
        cx, cy = lp if lp else ((x1 + x2) / 2, (y1 + y2) / 2)
        w = (x2 - x1) / 1000
        label(n, cx, cy, Z2 + 0.06, 1.1 if w > 14 else (0.8 if w > 7 else 0.5), "room2")
# sảnh tầng 2: mặt nam kính suốt tầng; hành lang nam; lan can kính quanh thông tầng xưởng
wall2("x", 200, 22421, 34201, +1, full_glass=True)
wall2("x", 200, 34201, 61426, +1)
label("SẢNH TẦNG 2", 26000, 5000, Z2 + 0.06, 1.0, "room2")
label("HÀNH LANG", 47000, 1250, Z2 + 0.06, 0.6, "room2")
for (x1, y1, x2, y2) in [(29001, 10000, 29101, 26100), (29001, 34000, 29101, 52125), (12050, 52125, 29101, 52225),
                         (29101, 9900, 34201, 10000)]:
    box(x1, y1, x2, y2, Z2, Z2 + 1.1, "LANCAN")
label("KHÔNG GIAN DỰ TRỮ PHÁT TRIỂN", 20500, 43000, Z2 + 0.06, 1.1, "room2")
label("(sàn trên khu rửa hàu)", 20500, 41000, Z2 + 0.06, 0.6, "room2")

# cổng
label("CỔNG XUẤT HÀNG", 77600, -8500, 0.05, 0.9, "road")
label("CỔNG ĐÓN KHÁCH", 55100, -8500, 0.05, 0.9, "road")
label("CỔNG NHẬP HÀNG", 8000, 66500, 0.05, 0.9, "road")

D = {"B": B, "R": ROT, "RZ": RZ, "CYX": CYX, "L": L, "M": M, "CY": CY, "CYH": CYH, "LOT": [[p[0] / 1000, p[1] / 1000] for p in LOT]}

# ---------------------------------------------------------------- HTML
three_js = open(os.path.join(HERE, "three_r128_orbit.html"), encoding="utf-8").read()   # three.js r128 + OrbitControls (MIT)
assert three_js.startswith("<script>/**")

rows = "".join(
    f'<tr><td>{n}</td><td class="t">{t}</td><td class="r">{a:,.0f}</td></tr>'.replace(f"{a:,.0f}", f"{a:,.0f}".replace(",", "."))
    for (n, a, t, vt) in AREA if vt in COLD or t)
html_head = open(os.path.join(HERE, "khung.html"), encoding="utf-8").read()
out = html_head.replace("/*THREE*/", three_js).replace("/*DATA*/", "const D=" + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";").replace("<!--ROWS-->", rows)
import base64
out = out.replace("/*LOGO*/", "data:image/png;base64," + base64.b64encode(open(LOGO, "rb").read()).decode()).replace("/*NGUOI*/", NGUOI_THUC_HIEN)
# logo khách hàng: đặt file logo_khach_hang.png (hoặc .jpg) cạnh build_3d.py; chưa có thì chỉ ghi tên
_kh = [f for f in ("logo_khach_hang.png", "logo_khach_hang.jpg") if os.path.exists(os.path.join(HERE, f))]
if _kh:
    _mime = "image/png" if _kh[0].endswith("png") else "image/jpeg"
    _uri = f"data:{_mime};base64," + base64.b64encode(open(os.path.join(HERE, _kh[0]), "rb").read()).decode()
    out = out.replace("/*LOGO_KH*/", f'<img src="{_uri}" alt="">').replace("/*LOGO_KH_HEAD*/", f'<img class="lg" src="{_uri}" alt="Khách hàng">')
else:
    print("CHÚ Ý: chưa có logo khách hàng (logo_khach_hang.png) – khung tên chỉ ghi tên")
    out = out.replace("/*LOGO_KH*/", "").replace("/*LOGO_KH_HEAD*/", "")
dst = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "VD05126_MoHinh3D_R05_20261210.html")
open(dst, "w", encoding="utf-8").write(out)
print("ok", dst, len(B), "khối", len(L), "nhãn", len(COLS), "cột", len(DOOR_DONE), "cửa", round(len(out) / 1024), "KB")
