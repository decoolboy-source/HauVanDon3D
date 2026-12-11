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

NGUOI_THUC_HIEN = "DQD"   # người thực hiện (khung tên)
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
 "KHUNG":   [0.36, 0.40, 0.46, 1, "main"],     # khung thép đỡ thiết bị (R02)
 "CONT":    [0.80, 0.82, 0.85, 1, "main"],
 "BANGCAO": [0.50, 0.40, 0.30, 1, "main"],
 "MAYNGHIEN": [0.55, 0.35, 0.25, 1, "main"],
 "MAYDA":   [0.40, 0.70, 0.90, 1, "main"],
 "FCU":     [0.12, 0.42, 0.82, 1, "main"],
 # R02: thiết bị chờ GĐ2, GĐ3 (vẽ nhạt)
 "BANGTAI_CHO": [0.20, 0.55, 0.40, 0.25, "main"], "MAYRUA_CHO": [0.25, 0.65, 0.70, 0.25, "main"], "INOX_CHO": [0.72, 0.76, 0.80, 0.25, "main"],
 "MAYNEN_CHO": [0.85, 0.70, 0.15, 0.25, "main"], "DANNGUNG_CHO": [0.45, 0.62, 0.55, 0.25, "t2"],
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
 # R02 (anh Đệ chốt 11/12/2026): kho mát TB7 (CS10, 20 × 2,85 × 3,5 m, +5 °C) đặt vào phòng chứa hàu xô, bỏ container ngoài sân
 ("KHO MÁT TB7 · HÀU XÔ (CS10)", 12050, 31928, 14900, 51950, "PU100", "SNEW", "+5 °C", (13475, 44000), 3.5),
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
 # R02 (anh Đệ chốt 11/12/2026): dây chuyền rửa hàu xô dời ra khu tập kết; vách ngăn với khu tập kết dời ra phía đường 4,0 m
 # (1/3 chiều sâu khu tập kết 11,95 m), chỉ đoạn giáp sân x 16,7–31,3 m -> khu tách ruột mở rộng, vách bắc mới y = 55,95 m
 ("KHU TÁCH RUỘT · TÁCH VỎ", 16700, 40050, 51950, 51950, "PU50", "SEW", "22 °C", (22000, 47000)),
 ("", 16700, 51950, 31310, 55950, "PU50", "NW", "", None),
 ("RỬA RUỘT", 52050, 40050, 66950, 51950, "PU50", "SNEW", "22 °C", (59500, 51000)),
 ("NHẬP RUỘT", 67050, 40050, 78800, 48950, "PU50", "SNEW", "22 °C", None),
 ("KHO MÁT TB8 · CHỨA RUỘT (CS20)", 67050, 49050, 78800, 51950, "PU100", "SNEW", "+5 °C", (72400, 50700), 3.5),
 # dải phía bắc
 ("TẬP KẾT · RỬA · PHÂN LOẠI HÀU XÔ", 15000, 56050, 31310, 64000, "XAY", "", "", (23500, 63300)),
 ("KHO XỐP", 31410, 52050, 34310, 63900, "XAY", "SNEW", "", None),
 ("KHU VỎ: NGHIỀN · RỬA · PHÂN LOẠI · XÂU VỎ", 34410, 52050, 69225, 64000, "XAY", "SEW", "", (51800, 63000)),
 ("P. KỸ THUẬT", 69425, 58050, 78667, 63800, "XAY", "SNEW", "", None),   # đủ 4 tường (trước thiếu N, E ở góc nhà – sửa 10/12/2026)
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
# vách bắc khu tách ruột phía đông đoạn mở rộng (giáp kho xốp, khu vỏ) giữ ở y = 51,95 m
wall("x", 51950, 31310, 51950, -1, 50, "PU50", False)
label("WC & THAY ĐỒ KHU SẠCH", 22900, 16650, 0.06, 0.8, "room")
label("WC & THAY ĐỒ KHU THÔ", 22900, 27750, 0.06, 0.8, "room")
label("CẦU THANG", 31450, 8400, 0.06, 0.6, "room")
label("HÀNH LANG", 56000, 10950, 0.06, 0.8, "room")
label("HÀNH LANG", 48000, 39150, 0.06, 0.8, "room")
for t, x, y in [("KHU NGHIỀN VỎ", 37500, 61500), ("KHU ĐÓNG GÓI VỎ", 37500, 57500), ("SÂN XÂU VỎ", 49000, 57000),
                ("KHU RỬA VỎ", 61100, 60800), ("KHU PHÂN LOẠI VỎ", 60500, 55200)]:
    label(t, x, y, 0.06, 0.8, "room")

# ---------------------------------------------------------------- nền, sân, mái, cột
# sân trong lô đất 90 x 80 m (mép dưới vát)
LOT = [[-5000, -2000], [3000, -10000], [85000, -10000], [85000, 70000], [-5000, 70000]]
box(15000, 56050, 31310, 64000, 0, 0.02, "SAN_HO")      # sân nhập hàu (có mái)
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
for (x1, y1, x2, y2, z1) in [(0, 0, 79001, 200, 7.5), (0, 0, 200, 34000, 7.5), (0, 34000, 200, 46000, 4.0), (0, 47200, 200, 64000, 4.0), (0, 63800, 79001, 64000, 4.0),
                             (78801, 0, 79001, 10000, 7.5), (78801, 10000, 79001, 63800, 4.0)]:
    box(x1, y1, x2, y2, z1, H_TCM, "OPMAI")
# góc ĐB vuông theo bản vẽ (P. KỸ THUẬT); bỏ tấm vát đặt sai chéo qua phòng (sửa 10/12/2026)
# tường thấp ngăn mái bằng văn phòng với mái xưởng
box(29101, 10000, 79001, 10200, 7.7, 8.2, "OPMAI"); box(29101, 10000, 29301, 37000, 7.7, 8.2, "OPMAI")
# R02 (anh Đệ 12/12/2026): pin mặt trời phủ toàn bộ mái xưởng và mái bằng văn phòng, phụ trợ (minh họa).
# Mái dốc: tấm "PV" ở trên đã vẽ vân từng tấm pin (khung.html). Mái bằng: dãy pin nghiêng 12° về hướng nam,
# tấm 2,28 × 1,13 m đặt dọc, bước dãy 3,5 m, chừa 1,2 m sát tường chắn mái. Không gồm sàn dàn ngưng phòng máy NH3.
PV_TILT = 12
_ln, _cs, _sn = 2.28, math.cos(math.radians(PV_TILT)), math.sin(math.radians(PV_TILT))
for (x1, y1, x2, y2) in [(200, 200, 12050, 31928), (12050, 200, 29101, 34000), (29301, 200, 78801, 10000), (12050, 34000, 29101, 37000), (200, 51950, 12050, 63800)]:
    y = y1 + 1200
    while y + _ln * 1000 * _cs <= y2 - 1200:
        ROT.append([(x1 + x2) / 2000, y / 1000 + _ln * _cs / 2, (x2 - x1 - 2400) / 1000, _ln, 7.7 + 0.35 + _ln * _sn / 2, PV_TILT, "PV"])
        y += 3500

# ---------------------------------------------------------------- thiết bị
def ins(name):
    return [i for i in BLK["ins"] if i[1] == name]

# IQF: 3 vị trí trên bản vẽ, GĐ1 lắp 1 dây chuyền
IQF = [(36450, 16450, 40050, 26450), (42050, 16450, 45650, 26450), (47150, 16450, 50750, 26450)]
for k, (x1, y1, x2, y2) in enumerate(IQF):
    box(x1, y1, x2, y2, 0, 3.0, "IQF" if k == 0 else "IQF_CHO")
# R02: đầu nạp (phía bắc) và đầu ra (phía nam) 2,0 m mỗi IQF – đề xuất, chờ catalogue
for k, (x1, y1, x2, y2) in enumerate(IQF):
    box(x1 + 300, y2, x2 - 300, y2 + 2000, 0, 1.1, "BANGTAI" if k == 0 else "BANGTAI_CHO")
    box(x1 + 300, y1 - 2000, x2 - 300, y1, 0, 1.1, "BANGTAI" if k == 0 else "BANGTAI_CHO")
label("đầu nạp IQF", 38250, 29000, 1.2, 0.42, "prop"); label("đầu ra IQF", 38250, 13900, 1.2, 0.42, "prop")
label("IQF 500 kg/h · TB6 · −46 °C", 38250, 21450, 3.1, 0.5, "equip")
label("chừa IQF GĐ2, GĐ3", 47100, 13900, 0.08, 0.55, "equip")
box(30900, 20750, 33900, 23600, 0, 2.6, "TUDONG_CHO"); box(30900, 23600, 33900, 26450, 0, 2.6, "TUDONG_CHO")
label("tủ đông gió TB3 (GĐ2)", 32400, 19900, 0.08, 0.5, "equip")
# băng tải tách ruột 3 tầng TB14
# R02 (anh Đệ chốt 11/12/2026): 7 module = 5 GĐ1 + 1 GĐ2 + 1 dự phòng (TH_ThietBi 5+1; TH_KiemTraKichBan đề xuất dự phòng 1),
# xếp lại đều sau khi dời dây chuyền rửa ra ngoài: module 1,9 × 8,6 m (theo block bản vẽ), bước 3,3 m, lối thao tác 1,4 m giữa 2 module
# R02b (theo hình bố trí anh gửi 11/12/2026): 6 module theo block "Line BC" trên bản vẽ (x 30,3–46,2 m) + 1 dự phòng phía đông
TB14 = [(30302, 41906, 50520, "GĐ1"), (32802, 41906, 50520, "GĐ1"), (35302, 41906, 50520, "GĐ1"), (37802, 41906, 50520, "GĐ1"),
        (41802, 41906, 50520, "GĐ1"), (44302, 41906, 50520, "GĐ2"), (48600, 42900, 51000, "DP")]
for x1, y1, y2, gd in TB14:
    box(x1, y1, x1 + 1895, y2, 0, 1.6, "BANGTAI" if gd == "GĐ1" else "BANGTAI_CHO")
box(30302, 41000, 46197, 41700, 0, 0.9, "BANGTAI")          # băng nạp hàu đã phân loại vào đầu nam các module (theo hình)
label("băng tải tách ruột 3 tầng TB14 · 5 module GĐ1", 38500, 41350, 1.0, 0.45, "equip")
label("TB14 GĐ2", 45250, 46200, 1.7, 0.4, "prop"); label("TB14 dự phòng", 49550, 46900, 1.7, 0.4, "prop")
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
# R02: dàn C.EVP 21 cho kho TB7 (CS10) treo đầu nam, thổi dọc kho về phía bắc
box(12300, 32100, 14650, 32900, 2.5, 3.4, "DANLANH"); prop("C.EVP 21 · CS10", 13475, 33600, 2.55, 0.32)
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
# R02 (anh Đệ chốt 11/12/2026): 5 máy nén cho 3 GĐ theo ChonThietBiHeLanh C.select – C10/C20/C30 MCN 2016LSC-L 2 cấp −46 °C
# 170,9 kW (1 máy/IQF, GĐ1/GĐ2/GĐ3), C40 MCN 160LE-L −29 °C 196 kW, C50 MCN 160L-L +1 °C 788,6 kW; C20, C30 vẽ nhạt (chờ).
# Xếp 1 hàng sát vách tây, giữa 2 cửa ra ngoài (y 35,5 và 48,4 m); kích thước cụm máy là đề xuất.
MN = [(35950, 5800, 2.3, "MAYNEN", "C10 −46 °C · 2 cấp 170,9 kW (GĐ1)"), (38450, 5800, 2.3, "MAYNEN_CHO", "C20 −46 °C · chờ GĐ2"),
      (40950, 5800, 2.3, "MAYNEN_CHO", "C30 −46 °C · chờ GĐ3"), (43450, 5600, 2.3, "MAYNEN", "C40 −29 °C · 196 kW"),
      (45950, 6200, 2.5, "MAYNEN", "C50 +1 °C · 788,6 kW")]
for y, x2, h, mt, t_ in MN:
    box(1200, y, x2, y + 1900, 0, h, mt); prop(t_, 3500, y + 950, h + 0.1, 0.32)
# R02 (anh Đệ 11/12/2026): bơm dịch đặt dưới bình thấp áp – bình −46 nâng trên gối cao 1,25 m, 2 bơm dịch nằm dưới bình;
# bình −29 đứng trên chân đế 1,2 m, 2 bơm dịch sát dưới chân bình. Cao độ gối, chân đế là đề xuất.
cylh(10700, 33000, 37500, 750, 2.0, "BINH"); prop("bình thấp áp −46 nằm Ø1500 × 4500", 10700, 32500, 2.8, 0.4)
for y in (33300, 37200): box(10100, y - 150, 11300, y + 150, 0, 1.3, "KHUNG")
for y in (34600, 35900): box(10300, y - 300, 11100, y + 300, 0, 0.8, "BOM")
prop("2 bơm dịch −46", 9300, 35250, 0.9, 0.36)
for dx, dy in ((-350, -350), (350, -350), (-350, 350), (350, 350)): box(10900 + dx - 60, 39300 + dy - 60, 10900 + dx + 60, 39300 + dy + 60, 0, 1.2, "KHUNG")
cyl(10900, 39300, 450, 1.2, 3.8, "BINH"); prop("bình thấp áp −29 đứng Ø900", 10600, 38400, 3.9, 0.4)
for y in (38900, 39900): box(9200, y - 300, 10000, y + 300, 0, 0.8, "BOM")
prop("2 bơm dịch −29", 9600, 40700, 0.9, 0.36)
cyl(10900, 45600, 500, 0.3, 2.8, "BINH"); prop("bình trung gian", 10500, 46400, 2.9, 0.4)
cylh(8600, 41800, 43200, 300, 1.1, "BINH"); cylh(8600, 43800, 45100, 110, 1.1, "BINH")
prop("bình thermo Ø600, BTL thermo Ø219", 8600, 41200, 1.5, 0.35)
CYX = []  # trụ nằm dọc trục x: [cx, cy, r, dài, z tâm, MAT] (m)
CYX.append([5.5, 51.0, 0.75, 5.0, 1.35, "BINH"]); prop("bình chứa cao áp nằm Ø1500 × 5000", 5500, 49800, 2.2, 0.4)
for x in (3700, 7300): box(x - 150, 50300, x + 150, 51700, 0, 0.65, "BINH")
# --- sàn đặt dàn ngưng trên phòng máy (không lợp tôn), 2 dàn ngưng bay hơi 876 kW
box(200, 31928, 11950, 51950, Z2 - 0.15, Z2, "SANMAI")
for (x1, y1, x2, y2) in [(11850, 31928, 11950, 51950), (200, 31928, 11950, 32028), (200, 51850, 11950, 51950)]:
    box(x1, y1, x2, y2, Z2, Z2 + 1.1, "LANCAN_M")
DN_X = [(1200, "DANNGUNG"), (5000, "DANNGUNG"), (8800, "DANNGUNG_CHO")]   # R02: C.select – GĐ1 2 bộ, GĐ2 thêm 1 bộ (vẽ nhạt)
for x1, mt in DN_X:
    box(x1 - 200, 36000, x1 + 2400, 46500, Z2, Z2 + 0.3, "SANMAI")
    box(x1, 36200, x1 + 2200, 46300, Z2 + 0.3, Z2 + 4.4, mt)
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
label("dàn ngưng bay hơi 876 kW: 2 bộ GĐ1 + 1 bộ chờ GĐ2, trên sàn mái phòng máy", 6000, 35000, Z2 + 0.1, 0.45, "prop2")

# --- phòng chiller nước, bơm, khí nén
# R02 (anh Đệ 11/12/2026): bình chứa thấp áp +2 °C nằm, đặt trên khung thép cao 3 m; dưới khung: bồn nước 10 m³ với chiller
# nước biển kiểu falling film (TB1, 200 kW) đặt trên bồn, và PHE ĐHKK TB31 550 kW (cấp dịch tự chảy từ bình).
# Kích thước bồn 3,0 × 2,4 × 1,4 m (10 m³), falling film, khung là đề xuất; bình +2 giữ Ø900 × 3000 như bản trước.
for x in (6400, 10450):
    for y in (26300, 28950): box(x, y, x + 150, y + 150, 0, 3.0, "KHUNG")
box(6400, 26300, 10600, 29100, 2.85, 3.0, "KHUNG")
box(6700, 26500, 9700, 28900, 0, 1.4, "BON"); prop("bồn nước biển lạnh 10 m³", 8200, 25900, 1.5, 0.38)
box(6900, 27100, 9500, 28300, 1.4, 2.75, "CHILLER"); prop("chiller nước biển falling film TB1 · 200 kW", 8200, 29700, 2.8, 0.34)
box(9900, 27000, 10350, 27800, 0, 2.0, "PHE"); prop("PHE ĐHKK TB31 · 550 kW", 10100, 26100, 2.1, 0.34)
for x in (7300, 9500): box(x - 100, 27450, x + 100, 27950, 3.0, 3.15, "KHUNG")
CYX.append([8.5, 27.7, 0.45, 3.0, 3.55, "BINH"])   # bình +2 nằm dọc trục x, đáy 3,1 m, đỉnh 4,0 m
prop("bình chứa thấp áp +2 °C nằm Ø900 × 3000 · trên khung thép 3 m", 8400, 30500, 4.05, 0.36)
for k in range(5): box(1200 + k * 1100, 29700, 2000 + k * 1100, 30300, 0, 0.7, "BOM")
prop("2 bơm nước chiller ĐHKK", 1900, 29200, 0.8, 0.34); prop("3 bơm cấp nước biển lạnh", 4950, 30900, 0.8, 0.34)
box(4800, 24300, 6000, 25100, 0, 1.2, "MAY"); cyl(6900, 24800, 400, 0, 1.8, "BINH"); prop("khí nén", 6000, 26200, 1.3, 0.4)

# --- R02b (theo hình bố trí anh gửi 11/12/2026, quy đổi theo lưới cột ~16,6 mm/px): 2 line đặt cạnh nhau, mỗi line chạy bắc -> nam:
# bàn cân TB18 + băng nạp (khu tập kết) -> gầu nâng -> máy rửa TB2 (đặt dọc, ngay trong vách mới y 55,95 m) -> cân liên tục TB21
# -> băng ra -> băng chia chữ U -> 2 bàn phân loại TB13 (anh Đệ xác nhận 11/12/2026: bàn có ghế là bàn phân loại hàu; công nhân ngồi 2 bên, 5 chỗ/bên) -> băng nạp TB14 phía đông.
# Line GĐ1 phía tây (gần kho TB7), line GĐ2 cách 6,96 m vẽ nhạt. Kích thước máy là đề xuất, chờ catalogue.
LINE_DX = {"GĐ1": 0, "GĐ2": 6960}
def lb(x1, y1, x2, y2, z2, mt, c): box(x1, y1, x2, y2, 0, z2, mt if c else mt + "_CHO")
for gd, dx in LINE_DX.items():
    c = gd == "GĐ1"
    box(17240 + dx, 57300, 18440 + dx, 58400, 0, 0.9, "INOX")                    # TB18 bàn cân tiếp nhận (2 bàn, GĐ1)
    lb(17240 + dx, 56100, 20220 + dx, 56870, 0.9, "BANGTAI", c)                  # băng nạp
    lb(20220 + dx, 55750, 21130 + dx, 57030, 1.6, "BANGTAI", c)                  # gầu nâng vào máy rửa
    lb(19970 + dx, 52150, 21460 + dx, 55700, 2.2, "MAYRUA", c)                   # máy rửa hàu xô TB2
    lb(20380 + dx, 50900, 21210 + dx, 52150, 1.0, "INOX", c)                     # cân liên tục TB21
    lb(20500 + dx, 40800, 21100 + dx, 50900, 0.9, "BANGTAI", c)                  # băng ra + băng chia
    lb(17450 + dx, 45770, 20500 + dx, 46100, 0.9, "BANGTAI", c)
    lb(17450 + dx, 40800, 20500 + dx, 41130, 0.9, "BANGTAI", c)
    lb(17450 + dx, 46100, 18250 + dx, 50400, 0.9, "BANGTAI", c)                  # 2 bàn phân loại TB13
    lb(17450 + dx, 41130, 18250 + dx, 45430, 0.9, "BANGTAI", c)
for t_, x, y, z in (("bàn cân TB18", 17840, 58900, 1.0), ("băng nạp + gầu nâng", 19000, 57300, 1.0), ("máy rửa hàu xô TB2 · 3 t/h", 22300, 54000, 2.3),
                    ("cân liên tục TB21", 22300, 51500, 1.1), ("bàn phân loại TB13 × 2", 17850, 50900, 1.0)):
    prop(t_, x, y, z, 0.34)
prop("line 2 · chờ GĐ2", 27000, 58200, 0.08, 0.42)
# --- băng cào thu vỏ TB28 (2 tuyến): gom dưới đầu bắc các module TB14, chạy ra khu nghiền vỏ, máy nghiền TB29
box(30302, 50800, 41050, 51400, 0, 0.5, "BANGCAO"); box(41500, 50800, 47250, 51400, 0, 0.5, "BANGCAO")
for x in (40450, 46650):
    box(x, 51400, x + 600, 57000, 0, 1.0, "BANGCAO")
    box(x - 850, 57000, x + 1450, 59400, 0, 2.0, "MAYNGHIEN")
prop("băng cào vỏ TB28 × 2", 43800, 53000, 1.1, 0.45); prop("máy nghiền vỏ TB29 × 2", 43800, 60100, 2.1, 0.45)
box(62500, 61300, 67500, 62900, 0, 1.8, "MAYRUA"); prop("rửa sọt, khay TB30", 65000, 60700, 1.9, 0.42)
# --- rửa ruột: hạ nhiệt, soi đèn; đóng túi ruột TB12
box(64600, 42000, 66600, 44500, 0, 1.0, "INOX"); prop("hạ nhiệt TB22", 65600, 41400, 1.1, 0.4)
box(64900, 45500, 66100, 48500, 0, 0.9, "INOX"); prop("soi đèn TB23", 65500, 49100, 1.0, 0.4)
box(72000, 31000, 75500, 32500, 0, 2.4, "MAY"); prop("định lượng, đóng túi TB12", 73750, 30400, 2.5, 0.45)
# --- đóng gói hàu nguyên con: kho đá vảy + máy đá TB11 trên khung, bàn đóng thùng TB20
# R02 (anh Đệ 11/12/2026): cối đá vảy TB11 + kho đá dời về vách ngăn P. rửa ruột – P. nhập ruột, phía hành lang
# (kho đá 2 × 1,8 × 3 m nằm giữa vách x 67,0 m, sát hành lang y 40,05 m; cửa lấy đá mở ra hành lang – đề xuất)
box(66000, 40150, 68000, 41950, 0, 3.0, "PU100"); box(65800, 40050, 68200, 42150, 3.0, 4.3, "MAYDA")
prop("máy đá vảy TB11 15 t/ngày trên kho đá 2 × 1,8 × 3 m · cửa lấy đá ra hành lang", 67000, 39300, 4.4, 0.36)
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
       "TR": [(36000, 51000), (42000, 51000), (48000, 51000)], "RH": [(23000, 53500), (29500, 53500), (23000, 43500), (28700, 48500)]}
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

# ================================================================ HOẠT CẢNH VẬN HÀNH (R01 · 11/12/2026)
# Minh họa cách nhà máy chạy: luồng sản phẩm, băng tải, công nhân, xe nâng, xe tải, quạt dàn ngưng/dàn lạnh và luồng gió.
# Số người, vị trí xe, đường đi là minh họa (không phải định biên lao động hay thiết kế giao thông).
# Thứ tự công đoạn theo VD05126_SoDoLuongCongNghe (SP1, SP3, SP4, SP5/SP6, vỏ). Một số đoạn luồng vẽ xuyên vách
# (ô chuyển hàng, băng tải xuyên vách) vì bản vẽ chưa thể hiện cửa giữa các phòng đó.
def mm(*p): return [round(v / 1000, 2) for v in p]
def pts(*ps): return [mm(*p) for p in ps]

# --- luồng sản phẩm trên sàn: [mã, tên, màu, điểm]
FLOW = [
 ["HX", "Hàu xô: xe nguyên liệu → bàn cân TB18 → kho mát TB7 (trữ qua đêm)", "#92400e",
  pts((19500, 64300), (17500, 63300), (17500, 62500), (16400, 60800), (16400, 56800), (15900, 53000), (15900, 51300),
      (14500, 50900), (13500, 49500), (13500, 40000))],
 ["HX2", "Hàu xô: kho TB7 → băng nạp → rửa TB2 → cân liên tục TB21 → bàn phân loại TB13", "#a16207",
  pts((13000, 42000), (13000, 50200), (14800, 51500), (15300, 52500), (15300, 56500), (16500, 57850), (17800, 57850), (17800, 56500),
      (20700, 56500), (20700, 52150), (20800, 50900), (20800, 41000), (17850, 41000), (17850, 45300))],
 ["HX3", "Hàu đã phân loại → băng nạp → tách vỏ / tách ruột TB14", "#a16207",
  pts((18700, 46000), (29700, 46000), (29700, 41350), (46000, 41350))],
 ["SP1", "SP1 hàu nguyên con mát: đóng thùng xốp + đá vảy TB20 → kho mát TB9", "#f59e0b",
  pts((18700, 43300), (19600, 43300), (19600, 46600), (29700, 46600), (29900, 40500), (30000, 39550), (38300, 39550), (38300, 37200), (37500, 35700), (40000, 35700),
      (40000, 37300), (39200, 38700), (39200, 39550), (72300, 39550), (72300, 37000), (71200, 33500), (71200, 28800),
      (72300, 27600), (72300, 23500))],
 ["SP3", "SP3 hàu nửa mảnh: tách vỏ TB14 → IQF TB6 → hàn khay, dò KL TB16/17 → kho đông TB4", "#2563eb",
  pts((37000, 41700), (38900, 40300), (38900, 37800), (40300, 36800), (40300, 33200), (38900, 32300), (38900, 30500),
      (38250, 27200), (38250, 15300), (37400, 13000), (37400, 11200), (55900, 11200), (55900, 12400), (55250, 14500),
      (61000, 14500), (62300, 13300), (56700, 12400), (56700, 10700), (41781, 10700), (41781, 8500), (41781, 4500))],
 ["SP4", "SP4 ruột: tách ruột TB14 → rửa ruột TB10, hạ nhiệt TB22, soi TB23 → đóng túi TB12 → kho mát TB9", "#db2777",
  pts((33000, 51800), (51000, 51800), (52600, 50900), (54500, 49600), (54500, 41000), (57500, 41000),
      (57500, 49600), (62700, 49600), (62700, 41000), (65600, 43250), (65500, 47000), (64200, 47600), (64200, 40600),
      (63900, 39950), (63900, 38950), (73700, 38950), (73700, 36000), (73750, 33200), (73700, 29000), (73700, 27600),
      (73700, 23500))],
 ["SP56", "SP5/SP6 phô mai, tẩm bột: TB25, TB19, TB15 → IQF TB6 → kho đông TB5", "#16a34a",
  pts((49500, 36500), (50500, 35000), (53000, 34600), (54250, 34250), (58000, 34100), (58200, 32700), (55600, 28200),
      (55600, 25600), (63000, 25600), (63543, 21500), (63543, 18600), (61500, 17300), (57000, 17300), (56300, 12500),
      (56300, 11500), (36900, 11500), (36900, 12500), (35000, 14000), (35000, 27700), (37600, 27700), (37600, 26300))],
 ["SP56B", "", "#16a34a",
  pts((59000, 14200), (57400, 12700), (57400, 11500), (51890, 11500), (51890, 9000), (51890, 4500))],
 ["VO", "Vỏ: băng cào TB28 → nghiền TB29 → đóng bao → xe chở vỏ", "#6b7280",
  pts((30302, 51100), (40750, 51100), (40750, 57000), (40750, 58600), (38500, 58300), (37500, 57300), (38500, 62000), (40800, 64300), (41800, 65000))],
 ["VO2", "", "#6b7280", pts((41500, 51100), (46950, 51100), (46950, 57000), (46950, 59600), (44000, 61200), (40800, 64300))],
 ["XH", "Xuất hàng: kho đông, kho mát → P. xuất hàng → xe lạnh", "#7c3aed",
  pts((41781, 5000), (41781, 10300), (72600, 10300), (72600, 8000), (75000, 4500), (75898, 1200), (75898, -1500))],
 ["XH2", "", "#7c3aed", pts((73700, 17000), (73700, 12300), (73700, 9200), (75000, 4500))],
]

# --- băng tải: [x1,y1,x2,y2, cao mặt băng, hướng chạy, kiểu hàng trên băng, màu hàng, khoảng cách hàng (m), tốc độ (m/s)]
BT = []
def belt(x1, y1, x2, y2, zt, d, kieu, mau, kc=0.6, v=0.35): BT.append(mm(x1, y1, x2, y2) + [zt, d, kieu, mau, kc, v])
belt(17240, 56100, 20220, 56870, 0.9, "x+", "hau", "#7c6f5a", 0.5)            # băng nạp (line GĐ1)
belt(19970, 52150, 21460, 55700, 2.2, "y-", "hau", "#7c6f5a", 0.45)           # máy rửa TB2
belt(20380, 50900, 21210, 52150, 1.0, "y-", "hau", "#7c6f5a", 0.5)            # cân liên tục TB21
belt(20500, 41130, 21100, 50900, 0.9, "y-", "hau", "#8a7d68", 0.5)            # băng ra, băng chia
belt(17450, 45770, 20500, 46100, 0.9, "x-", "hau", "#8a7d68", 0.5)
belt(17450, 40800, 21100, 41130, 0.9, "x-", "hau", "#8a7d68", 0.5)
belt(17450, 46100, 18250, 50400, 0.9, "y+", "hau", "#8a7d68", 0.55, 0.2)      # bàn phân loại TB13
belt(17450, 41130, 18250, 45430, 0.9, "y+", "hau", "#8a7d68", 0.55, 0.2)
belt(30302, 41000, 46197, 41700, 0.9, "x+", "hau", "#9a8f7c", 0.6)            # băng nạp TB14
for x1, y1, y2, gd in TB14:                                                    # tách vỏ / tách ruột TB14 (module GĐ1 chạy)
    if gd == "GĐ1": belt(x1, y1, x1 + 1895, y2, 1.6, "y+", "hau", "#9a8f7c", 0.7, 0.18)
belt(30302, 50800, 41050, 51400, 0.5, "x+", "vo", "#d6d3d1", 0.35, 0.3)        # băng cào vỏ TB28 – đoạn gom
belt(41500, 50800, 47250, 51400, 0.5, "x+", "vo", "#d6d3d1", 0.35, 0.3)
for x in (40450, 46650):                                                       # băng cào vỏ TB28 – ra khu nghiền
    belt(x, 51400, x + 600, 57000, 1.0, "y+", "vo", "#d6d3d1", 0.35, 0.3)
belt(36750, 26450, 39750, 28450, 1.1, "y-", "khay", "#cbd5e1", 0.6, 0.25)      # đầu nạp IQF
belt(36750, 14450, 39750, 16450, 1.1, "y-", "khay", "#e0f2fe", 0.6, 0.25)      # đầu ra IQF
belt(56000, 25000, 63000, 26200, 1.4, "x+", "khay", "#eab308", 0.7, 0.25)      # tẩm bột TB15
belt(54000, 15000, 56500, 16200, 1.6, "x+", "khay", "#93c5fd", 0.8, 0.25)      # hàn khay TB16
belt(57500, 15200, 61000, 16100, 1.3, "x+", "khay", "#93c5fd", 0.8, 0.25)      # dò KL, cân TB17
belt(72000, 31000, 75500, 32500, 2.4, "x+", "tui", "#f9a8d4", 0.6, 0.3)        # định lượng, đóng túi TB12
belt(36000, 34000, 39000, 35200, 0.9, "x+", "thung", "#f8fafc", 1.0, 0.12)     # bàn đóng thùng xốp TB20
belt(41000, 34000, 44000, 35200, 0.9, "x+", "thung", "#f8fafc", 1.0, 0.12)

# --- quạt: [cx,cy,cz, bán kính, trục 'z' đứng | 'x' | 'y', tốc độ rad/s, nhóm]
FAN, JET, BUB, LAMP = [], [], [], []
def jet(ox, oy, oz, dx, dy, dz, ln, sp, rot, n, mau, size, op, v, grp="main"):
    """Luồng gió: gốc (mm, m), hướng (dx,dy,dz), dài ln (m), loe sp (m), rơi/nổi rot (m), số hạt n."""
    JET.append([ox / 1000, oy / 1000, oz, dx, dy, dz, ln, sp, rot, n, mau, size, op, v, grp])
LANH = "#38bdf8"
# dàn ngưng bay hơi trên sàn mái phòng máy: 3 quạt hút đỉnh mỗi dàn, gió ẩm nóng thổi lên, gió vào qua cửa lá hai bên
for x1, mt_ in DN_X:
    if mt_ != "DANNGUNG": continue        # bộ chờ GĐ2 không chạy
    cx = x1 + 1100
    for cy in (37900, 41250, 44600):
        FAN.append([cx / 1000, cy / 1000, Z2 + 4.42, 0.85, "z", 9.0, "t2"])
        jet(cx, cy, Z2 + 4.6, 0, 0, 1, 6.0, 1.6, 0.0, 50, "#f8fafc", 1.15, 0.5, 2.4, "t2")
    for s in (-1, 1):
        for cy in (38500, 41250, 44000):
            jet(cx + s * 1900, cy, Z2 + 1.4, -s, 0, 0, 0.8, 1.2, 0.0, 16, "#cbd5e1", 0.5, 0.55, 1.1, "t2")
# dàn lạnh kho đông (thổi về phía bắc), kho mát / xuất hàng (thổi về phía tây), kho phô mai (thổi về phía đông)
for k in range(6):
    m = (KD_X[k] + KD_X[k + 1]) / 2
    for dx in (-550, 550): FAN.append([(m + dx) / 1000, 1.205, 2.95, 0.33, "y", 14.0, "main"])
    jet(m, 1300, 2.95, 0, 1, 0, 8.0, 1.7, -1.5, 56, LANH, 0.5, 0.7, 2.2)
for x1, y1, x2, y2, t in EVAP:
    yc = (y1 + y2) / 2
    if x2 > 77000:
        for dy in (-650, 650): FAN.append([77.795, (yc + dy) / 1000, 2.95, 0.33, "x", 14.0, "main"])
        jet(77700, yc, 2.95, -1, 0, 0, 7.5 if yc < 10000 else 9.5, 1.7, -1.4, 56, LANH, 0.5, 0.7, 2.2)
    else:
        for dy in (-420, 420): FAN.append([48.005, (yc + dy) / 1000, 2.95, 0.3, "x", 14.0, "main"])
        jet(48100, yc, 2.95, 1, 0, 0, 3.4, 1.2, -1.0, 30, LANH, 0.45, 0.7, 1.8)
for dx in (-500, 500): FAN.append([(13475 + dx) / 1000, 32.905, 2.95, 0.3, "y", 14.0, "main"])
jet(13475, 33000, 2.95, 0, 1, 0, 12.0, 0.9, -1.6, 50, LANH, 0.45, 0.7, 2.2)     # kho TB7
# FCU treo trần: thổi ngang theo cạnh dài về giữa phòng, gió lạnh chúc xuống
def room_at(x, y):
    for row in R:
        if row[1] <= x <= row[3] and row[2] <= y <= row[4] and row[5] != "XAY": return row
for pts_ in FCU.values():
    for x, y in pts_:
        r = room_at(x, y)
        s = 1 if (r is None or (r[2] + r[4]) / 2 >= y) else -1
        jet(x, y + s * 500, H_TRAN - 0.25, 0, s, 0, 4.2, 1.1, -1.6, 28, "#7dd3fc", 0.38, 0.75, 1.5)
# hơi lạnh ở hai đầu IQF
jet(38250, 28550, 1.3, 0, 0.6, 0.8, 1.6, 0.8, 0.3, 16, "#f8fafc", 0.5, 0.45, 0.5)
jet(38250, 14350, 1.3, 0, -0.6, 0.8, 1.6, 0.8, 0.3, 16, "#f8fafc", 0.5, 0.45, 0.5)
# bọt khí sục trong máy rửa: [x1,y1,x2,y2,z1,z2,số hạt] (m)
for i in ins("bubble washing machine"):
    s = [v for v in i[9] if v[0] == "LWPOLYLINE"][0]
    BUB.append(mm(s[1], s[2], s[3], s[4]) + [0.9, 1.45, 30])
BUB.append(mm(20070, 52300, 21360, 55550) + [2.2, 2.75, 50])                   # TB2 phun rửa (line GĐ1)
BUB.append(mm(62700, 61400, 67300, 62800) + [1.8, 2.3, 30])                    # TB30 rửa sọt
# đèn báo chạy (xanh nháy) trên máy nén, chiller, bơm, máy đá, IQF
for x, y, z in [(3500, 36900, 2.35), (3400, 44400, 2.35), (3700, 46900, 2.55), (8200, 27700, 2.8), (67000, 41100, 4.35),
                (38250, 21450, 3.05), (5400, 24700, 1.25), (10100, 27400, 2.05)]:
    LAMP.append(mm(x, y) + [z])

# --- người: đứng máy (st), đi tuần (pt), chuyển hàng (sh)
# đồng phục: sach = khu sạch (trắng), tho = khu thô (xanh dương, ủng vàng), kho = kho lạnh (áo bông xanh đậm),
# kt = vận hành kỹ thuật (cam), qc = QC (xanh lá), vp = văn phòng, bv = bảo vệ
P = []
def st(x, y, a, u, mo="work", z=0.0, g="main"): P.append({"t": "st", "x": x / 1000, "y": y / 1000, "z": z, "a": a, "u": u, "mo": mo, "g": g})
def pt(path, u, z=0.0, g="main", v=1.1): P.append({"t": "pt", "p": pts(*path), "z": z, "u": u, "g": g, "v": v})
def sh(path, u, carry, need=None, take=None, give=None, w=(2.0, 1.5), ph=0.0):
    P.append({"t": "sh", "p": pts(*path), "z": 0, "u": u, "c": carry, "need": need, "take": take, "give": give, "w": list(w), "ph": ph, "g": "main"})
# tiếp nhận, kho TB7, 2 line rửa – cân – phân loại ngoài khu tập kết (line GĐ1 chạy)
st(17840, 58900, -90, "tho")                                                    # cân tiếp nhận TB18
sh([(19000, 64300), (18500, 63000), (18300, 59400)], "tho", "#2563eb", need="NL", take="NL", ph=0)
sh([(20500, 64300), (19200, 63000), (19000, 59400), (18600, 58900)], "tho", "#2563eb", need="NL", take="NL", ph=0.5)
sh([(15600, 51300), (15600, 56300), (16500, 57400), (17000, 57300)], "tho", "#2563eb", ph=0.3)   # từ kho TB7 ra đầu băng nạp
st(16800, 56500, 0, "tho"); st(21800, 54000, 180, "tho"); st(21800, 51500, 180, "tho")
# bàn phân loại TB13 line GĐ1: 2 bàn × 5 chỗ × 2 phía, ngồi
for y0 in (41600, 46600):
    for k in range(5): st(17050, y0 + k * 850, 0, "tho", "sit"); st(18650, y0 + k * 850, 180, "tho", "sit")
# tách vỏ / tách ruột TB14: 5 module GĐ1, công nhân phía tây mỗi module + phía đông module 4, 5 – vẽ minh họa
for x1, y1, y2, gd in TB14:
    if gd != "GĐ1": continue
    for y in (43200, 45800, 48400): st(x1 - 300, y, 0, "sach")
for x in (40000, 44000):
    for y in (43200, 45800, 48400): st(x, y, 180, "sach")
for x in (48800, 50500): st(x, 42500, -90, "sach")
# rửa ruột, hạ nhiệt, soi đèn
st(56000, 44000, 180, "sach"); st(59000, 46500, 180, "sach"); st(61300, 44000, 0, "sach")
st(64100, 43250, 0, "sach"); st(64400, 47000, 0, "sach"); st(70500, 46000, 0, "sach", "idle")
# đóng gói ruột
st(73750, 33300, -90, "sach")
for x in (69000, 71000, 76500): st(x, 37950, -90, "sach")
sh([(74600, 30300), (74600, 28600), (73600, 27300), (73600, 24500)], "sach", "#f9a8d4", ph=0.2)
# đóng gói hàu nguyên con, máy đá
for x in (37000, 38500, 42000, 43500): st(x, 33300, 90, "sach")
st(67000, 39300, 90, "sach")                                   # lấy đá ở hành lang
# IQF
for x, a in ((36300, 0), (40200, 180)): st(x, 27500, a, "sach"); st(x, 15400, a, "sach")
sh([(36300, 15300), (37000, 13000), (37000, 11350), (55500, 11350), (55500, 12500), (54000, 14300)], "sach", "#93c5fd", ph=0.3)
# đóng gói hàng sau IQF
st(55250, 14300, 90, "sach"); st(59250, 14400, 90, "sach"); st(62000, 15600, 180, "sach")
# chế biến phô mai, tẩm bột
st(54250, 32300, 90, "sach"); st(57300, 32850, 90, "sach"); st(58800, 32850, -90, "sach")
for x in (57500, 60000): st(x, 26900, -90, "sach")
st(62000, 24300, 90, "sach")
st(23000, 35500, 0, "qc")                                     # LAB
# khu vỏ
st(42300, 58200, 180, "tho"); st(48500, 58200, 180, "tho")
st(37000, 56300, 90, "tho"); st(38300, 56300, 90, "tho")
for x in (47500, 49000, 50500, 52000): st(x, 55800, 90, "tho")
st(59500, 55200, 0, "tho"); st(61500, 55200, 180, "tho"); st(61100, 59800, 90, "tho"); st(65000, 60500, 90, "tho")
sh([(37600, 58900), (38500, 62300), (40000, 64600)], "tho", "#a8a29e", need="VO", give="VO", ph=0)
sh([(38600, 58900), (39300, 62300), (40900, 64600)], "tho", "#a8a29e", need="VO", give="VO", ph=0.5)
# kho, xuất hàng
st(71000, 6200, 0, "kho"); st(77000, 8700, 180, "kho", "idle")
sh([(73700, 16500), (73700, 12200), (73700, 9600), (74800, 6800)], "kho", "#e5e7eb", ph=0.1)
# vận hành kỹ thuật
pt([(7500, 34500), (7500, 47500), (9200, 48600), (9200, 34000)], "kt", v=0.8)
pt([(1500, 27700), (5900, 27700), (5900, 25900), (1500, 25900)], "kt", v=0.8)
pt([(4200, 35500), (4200, 47000), (7900, 47000), (7900, 35500)], "kt", z=Z2, g="t2", v=0.7)   # kiểm tra dàn ngưng
st(13000, 27600, 180, "kt")
# QC đi tuần hành lang
pt([(17500, 39100), (78000, 39100)], "qc"); pt([(31500, 10950), (78000, 10950)], "qc")
# bảo vệ
st(-3500, 59500, 0, "bv", "idle"); st(69500, -8700, 90, "bv", "idle")
st(4000, 16000, 90, "sach")                                   # bếp
# văn phòng tầng 2
for x, y, a in [(36000, 6000, 90), (39000, 6000, 90), (42500, 6000, 90), (44500, 6000, 90), (46500, 7000, -90),
                (49500, 6000, 90), (52000, 6000, 90), (57600, 7500, -90), (66000, 5000, 0), (70000, 5000, 180),
                (68000, 3500, 90), (68000, 6500, -90)]:
    st(x, y, a, "vp", "sit", Z2, "t2")
pt([(30500, 1250), (60000, 1250)], "vp", z=Z2, g="t2")

# --- xe: [chặng], chặng = {tp: [x,y,hướng°]} | {p: điểm, rev, dock, until, w}
TRUCK = {
 "NL": {"kieu": "nl", "cap": 8, "legs": [                 # R02: bỏ container ngoài sân -> xe đỗ dọc mép bắc khu tập kết
   {"tp": [8000 / 1000, 76.0, -90]},
   {"p": pts((8000, 68500), (10500, 65600), (21000, 65500))},
   {"dock": 1, "until": "empty", "w": 4},
   {"p": pts((26000, 65500), (31000, 67000), (36000, 68900), (82000, 68900), (82000, 60000), (82000, -5000), (83500, -8500), (96000, -8500))},
   {"w": 70}]},
 "VO": {"kieu": "vo", "cap": 6, "legs": [
   {"tp": [8.0, 76.0, -90]}, {"w": 55},
   {"p": pts((8000, 69000), (11000, 68950), (36000, 68950), (39500, 66500), (42500, 66000))},
   {"dock": 1, "until": "full", "w": 4},
   {"p": pts((47000, 66000), (51000, 68950), (82000, 68950), (82000, 60000), (82000, -5000), (83500, -8500), (96000, -8500))},
   {"w": 60}]},
 "XL": {"kieu": "xl", "cap": 3, "legs": [
   {"tp": [-12.0, -8.6, 0]}, {"w": 3},
   {"p": pts((80000, -8600))},
   {"p": pts((77800, -7700), (75898, -5400), (75898, -4800)), "rev": 1},
   {"dock": 1, "until": "full", "w": 4},
   {"p": pts((75898, -7000), (78500, -8600), (97000, -8600))},
   {"w": 35}]},
}
# xe nâng: kho đông TB4 → P. xuất hàng (chỗ tập kết pallet) → xe lạnh
FORK = {"home": mm(74500, 5500),
        "A": [{"p": pts((72900, 8600), (72900, 10800), (42300, 10800), (41781, 8800), (41781, 4500)), "w": 2},
              {"p": pts((41781, 9300)), "rev": 1, "c": 1},
              {"p": pts((42700, 10800), (72900, 10800), (72900, 8600), (74500, 5500)), "c": 1, "w": 1.5, "end": "stage"}],
        "B": [{"p": pts((75898, 3500), (75898, -1500)), "c": 1, "w": 1.5, "end": "truck"},
              {"p": pts((75898, 3500)), "rev": 1},
              {"p": pts((74500, 5500))}],
        "stage": [mm(76700, 7600), mm(76700, 5900), mm(76700, 4200)]}
# ================================================================ CÂY XANH NGOÀI RANH ĐẤT (R02 · 11/12/2026, minh họa)
# Vành cây cách ranh đất 3–16 m, xếp lưới 6,5 m có xê dịch ngẫu nhiên (cố định hạt 5126). Chừa lối xe: phía bắc x 8 m (xe vào),
# phía tây và đông theo tuyến xe y −8,6 m, phía nam trước cổng đón khách và cổng xuất hàng. Loại cây: tán tròn (bàng, keo) và dáng nhọn (phi lao).
import random as _rd
def _in_poly(x, y, P):
    c = False
    for i in range(len(P)):
        (x1, y1), (x2, y2) = P[i], P[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
def _d_poly(x, y, P):
    d = 1e18
    for i in range(len(P)):
        (x1, y1), (x2, y2) = P[i - 1], P[i]
        dx, dy = x2 - x1, y2 - y1; u = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
        d = min(d, ((x - x1 - u * dx) ** 2 + (y - y1 - u * dy) ** 2) ** 0.5)
    return d
ROADS = [(4000, 70000, 12000, 90000), (-30000, -12600, 3000, -4600), (85000, -12600, 105000, -4500)]   # lối xe ngoài ranh (mm)
GAPS = ROADS + [(50000, -30000, 60000, -10000), (72000, -30000, 83000, -10000)]
TREE = []
_r = _rd.Random(5126)
for gx in range(-24000, 104000, 6500):
    for gy in range(-29000, 89000, 6500):
        x, y = gx + _r.uniform(-2200, 2200), gy + _r.uniform(-2200, 2200)
        if _in_poly(x, y, LOT): continue
        d = _d_poly(x, y, LOT)
        if d < 3000 or d > 16000 or any(a1 - 1500 < x < a2 + 1500 and b1 - 1500 < y < b2 + 1500 for a1, b1, a2, b2 in GAPS): continue
        k = 1 if _r.random() < 0.35 else 0
        h = _r.uniform(7, 11) if k else _r.uniform(5, 8.5)
        TREE.append([round(x / 1000, 2), round(y / 1000, 2), round(h, 2), round(_r.uniform(1.8, 3.0) if not k else _r.uniform(1.4, 2.0), 2), k, _r.randrange(4)])
OUT = [-26, -31, 106, 91]      # nền cỏ ngoài ranh (m)
ANIM = {"FLOW": FLOW, "BT": BT, "FAN": FAN, "JET": JET, "BUB": BUB, "LAMP": LAMP, "P": P, "TRUCK": TRUCK, "FORK": FORK}

D = {"B": B, "R": ROT, "RZ": RZ, "CYX": CYX, "L": L, "M": M, "CY": CY, "CYH": CYH, "LOT": [[p[0] / 1000, p[1] / 1000] for p in LOT], "A": ANIM,
     "TREE": TREE, "OUT": OUT, "ROAD": [[v / 1000 for v in r_] for r_ in ROADS]}

# ---------------------------------------------------------------- HTML
three_js = open(os.path.join(HERE, "three_r128_orbit.html"), encoding="utf-8").read()   # three.js r128 + OrbitControls (MIT)
assert three_js.startswith("<script>/**")

rows = "".join(
    f'<tr><td>{n}</td><td class="t">{t}</td><td class="r">{a:,.0f}</td></tr>'.replace(f"{a:,.0f}", f"{a:,.0f}".replace(",", "."))
    for (n, a, t, vt) in AREA if vt in COLD or t)
html_head = open(os.path.join(HERE, "khung.html"), encoding="utf-8").read()
out = html_head.replace("/*THREE*/", three_js).replace("/*DATA*/", "const D=" + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";").replace("<!--ROWS-->", rows)
# Logo chỉ ở góc phải tiêu đề (logo KH + NASA); khung tên góc trái dưới ghi chữ, không logo (anh Đệ chốt 10/12/2026).
import base64
def _uri(f):
    return ("data:image/png;base64," if f.endswith("png") else "data:image/jpeg;base64,") + base64.b64encode(open(os.path.join(HERE, f), "rb").read()).decode()
out = out.replace("/*LOGO*/", _uri("logo_nasa.png")).replace("/*NGUOI*/", NGUOI_THUC_HIEN)
_kh = [f for f in ("logo_khach_hang.png", "logo_khach_hang.jpg") if os.path.exists(os.path.join(HERE, f))]
if not _kh:
    print("CHÚ Ý: chưa có logo khách hàng (logo_khach_hang.png) – góc phải tiêu đề chỉ có logo NASA")
out = out.replace("/*LOGO_KH_HEAD*/", f'<img class="lg" src="{_uri(_kh[0])}" alt="Khách hàng">' if _kh else "")
dst = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "VD05126_MoHinh3D_R02_20261211.html")
open(dst, "w", encoding="utf-8").write(out)
print("ok", dst, len(B), "khối", len(L), "nhãn", len(COLS), "cột", len(DOOR_DONE), "cửa", round(len(out) / 1024), "KB")
