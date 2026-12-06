# Phân loại thể lực & huyết áp theo QĐ 1613/BYT-QĐ (1997)

Công cụ Streamlit: nhập chiều cao, cân nặng, vòng ngực (Mẫu 04; bỏ trống thì tự tính = chiều cao / 2)
và huyết áp, ra loại I-V cho nhóm **Thể lực** và nhóm **Tuần hoàn** (huyết áp là chỉ tiêu 45 của nhóm này).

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

## Chỗ văn bản gốc bị hở hoặc in sai (cột `can_xac_nhan = 1` trong CSV)
- Huyết áp dưới 30 tuổi: không quy định tối đa 100-109 mmHg. Tạm xếp loại 2.
- Huyết áp 30-50 tuổi: bỏ trống tối đa 146-150 mmHg (chỉ có "140-145" và "trên 150"). Tạm xếp loại 4.
- Huyết áp 30-50 tuổi: tối thiểu trên 100 mmHg vượt khỏi bảng. Tạm xếp loại 4.
- Huyết áp trên 50 tuổi: văn bản không có bảng. App tạm dùng bảng 30-50 (có thể tắt).
- Nam lao động, cân nặng đúng 40 kg: bỏ trống giữa loại 4 (41-44) và loại 5 (dưới 40). Tạm xếp loại 4.
- Nam lao động, chiều cao loại 1: PDF in "1603", hiểu là 163.
