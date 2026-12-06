# Phân loại thể lực & huyết áp theo QĐ 1613/BYT-QĐ (1997)

Công cụ Streamlit: nhập chiều cao, cân nặng, vòng ngực (Mẫu 04; bỏ trống thì tự tính = chiều cao / 2)
và huyết áp, ra loại I-V cho nhóm **Thể lực** và nhóm **Tuần hoàn** (huyết áp là chỉ tiêu 45 của nhóm này).
Ngoài ra còn có đánh giá bổ sung về BMI và gợi ý mã ICD-10 (xem mục riêng bên dưới).

## Cấu trúc
- `app.py` giao diện Streamlit
- `engine.py` logic phân loại
- `rules/the_luc.csv`, `rules/huyet_ap.csv` bảng ngưỡng, sửa file này là đổi được quy tắc
- `tests/test_engine.py` kiểm tra tự động

## Chạy trên máy
```
pip install -r requirements.txt
streamlit run app.py
```

## Đưa lên Streamlit Community Cloud
1. Tạo repo trên GitHub, tải toàn bộ file này lên (giữ nguyên thư mục `rules` và `tests`).
2. Vào https://share.streamlit.io, đăng nhập bằng GitHub, chọn **Create app**.
3. Chọn repo vừa tạo, Branch `main`, Main file path `app.py`, bấm **Deploy**.

## Giao diện nhập liệu (cập nhật)
- Các ô số liệu (chiều cao, cân nặng, vòng ngực, tuổi, huyết áp...) dùng ô nhập văn bản
  có sẵn nút xóa nhanh (x) ở góc ô khi đã gõ, và chữ ví dụ mờ (placeholder) khi còn trống
  — không cần xóa tay số mặc định như trước.
- Nhập xong, nhấn **Enter** ở bất kỳ ô nào trong form, hoặc bấm nút **Tính kết quả**, để tính
  toàn bộ một lần — tiện dùng cả trên điện thoại lẫn máy tính.
- Kết quả được giữ lại trên màn hình cho đến lần tính tiếp theo.
- Đã bỏ ô "Họ tên" theo yêu cầu.

## Đánh giá bổ sung: BMI & gợi ý mã ICD-10
Mục này **không thuộc nội dung chính thức của QĐ 1613/BYT-QĐ** — văn bản gốc không có bảng
BMI hay mã ICD-10. Đây là lớp đánh giá tham khảo được thêm vào để hỗ trợ:
- **BMI**: dùng ngưỡng khuyến nghị cho người châu Á (WHO/IDI&WPRO, 2000): thiếu cân
  (<18,5), bình thường (18,5–22,9), thừa cân (23–24,9), béo phì độ I (25–29,9), béo phì độ II
  trở lên (≥30). Mỗi mức kèm mã ICD-10 gợi ý (R63.6, E66.3, E66.9, E66.8).
- **Chiều cao thấp / nhẹ cân**: khi chỉ tiêu chiều cao hoặc cân nặng (theo bảng Thể lực của
  QĐ 1613) bị xếp loại IV hoặc V, công cụ gợi ý thêm mã ICD-10 tương ứng (E34.3 cho lùn,
  R63.6 cho thiếu cân).
- Toàn bộ mã ICD-10 chỉ mang tính **gợi ý tra cứu**, không phải chẩn đoán — bác sĩ cần khám
  trực tiếp và kết luận lại. Logic nằm ở các hàm `tinh_bmi`, `danh_gia_bmi`,
  `danh_gia_the_trang` trong `engine.py`, có thể chỉnh ngưỡng hoặc mã ICD tại đó.

## Chỗ văn bản gốc bị hở hoặc in sai (cột `can_xac_nhan = 1` trong CSV)
- Huyết áp dưới 30 tuổi: không quy định tối đa 100-109 mmHg. Tạm xếp loại 2.
- Huyết áp 30-50 tuổi: bỏ trống tối đa 146-150 mmHg (chỉ có "140-145" và "trên 150"). Tạm xếp loại 4.
- Huyết áp 30-50 tuổi: tối thiểu trên 100 mmHg vượt khỏi bảng. Tạm xếp loại 4.
- Huyết áp trên 50 tuổi: văn bản không có bảng. App tạm dùng bảng 30-50 (có thể tắt).
- Nam lao động, cân nặng đúng 40 kg: bỏ trống giữa loại 4 (41-44) và loại 5 (dưới 40). Tạm xếp loại 4.
- Nam lao động, chiều cao loại 1: PDF in "1603", hiểu là 163.
