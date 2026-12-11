# Nhà máy chế biến hàu Vân Đồn – mô hình 3D sơ bộ (VD05126 · R02)

Mô hình 3D mặt bằng công nghệ – kho lạnh – IQF giai đoạn 1. Chủ đầu tư: BIM Group – Ban Kiểm soát Thiết kế. Đơn vị thực hiện: Công ty TNHH Kỹ thuật và Thương mại Dịch vụ NASA.

**Xem trực tuyến:** https://decoolboy-source.github.io/HauVanDon3D/ (mở bằng Chrome; giữ chuột trái để xoay, chuột phải để dời, cuộn để phóng to; các nút dưới cùng chọn góc nhìn, ẩn/hiện vách, trần, mái, tầng 2).

![Phối cảnh R02](preview.png)

## Nội dung
- `index.html` – mô hình bản R02 (11/12/2026: 2 line rửa – cân liên tục – bàn phân loại hàu xô chạy bắc–nam (máy rửa sát khu tập kết), kho mát TB7 trong nhà, 5 máy nén cho 3 GĐ, đầu nạp/ra IQF, 7 module tách ruột, cây xanh ngoài ranh đất – bật/tắt bằng nút Cây), một file tự chứa, chạy không cần mạng. Có hoạt cảnh vận hành minh họa: luồng sản phẩm từ xe nguyên liệu tới xe lạnh xuất hàng, băng tải chạy, công nhân, xe nâng, quạt dàn ngưng, dàn lạnh và luồng gió (nút Vận hành, ×1/×2/×4, Luồng SP).
- `3D_nguon/` – mã nguồn để dựng lại: `build_3d.py` (bảng phòng, thiết bị, mái), `khung.html` (giao diện), `blk.json`, `furn.json` (dữ liệu trích từ bản vẽ), logo, three.js r128 + OrbitControls (giấy phép MIT).

Dựng lại: `cd 3D_nguon && python build_3d.py ../index.html`

Nhãn tím trong mô hình là phần đề xuất bố trí, chờ duyệt.
