"""Streamlit: phân loại THỂ LỰC và HUYẾT ÁP theo QĐ 1613/BYT-QĐ (15/08/1997).

Chạy:  streamlit run app.py
"""
import pandas as pd
import streamlit as st

from engine import (LA_MA, TEN_LOAI, doc_rules, loai_tuan_hoan,
                    phan_loai_huyet_ap, phan_loai_the_luc)

st.set_page_config(page_title="Phân loại sức khỏe QĐ 1613", page_icon="🩺", layout="wide")

MAU = {1: "#1b7f3b", 2: "#5a9e2f", 3: "#c58a00", 4: "#d2691e", 5: "#c0262d"}


def the_loai(loai: int, nhan: str, phu: str = ""):
    st.markdown(
        f"""<div style="border-left:6px solid {MAU[loai]};padding:8px 14px;background:#f6f6f6;
        border-radius:6px;margin-bottom:6px">
        <div style="font-size:13px;color:#555">{nhan}</div>
        <div style="font-size:24px;font-weight:700;color:{MAU[loai]}">Loại {LA_MA[loai]}</div>
        <div style="font-size:12px;color:#666">{TEN_LOAI[loai].split(' - ')[1]} {phu}</div></div>""",
        unsafe_allow_html=True,
    )


def bang_ket_qua(kq):
    df = pd.DataFrame([{
        "Chỉ tiêu": c.ten,
        "Giá trị": f"{c.gia_tri:g} {c.don_vi}",
        "Loại": LA_MA[c.loai] + (" ⚠" if c.can_xac_nhan else ""),
        "Ghi chú": c.ghi_chu,
    } for c in kq.chi_tieu])
    st.dataframe(df, hide_index=True, width="stretch")


st.title("🩺 Phân loại thể lực & huyết áp")
st.caption("Theo Quyết định 1613/BYT-QĐ ngày 15/08/1997 của Bộ Y tế. "
           "Công cụ hỗ trợ tính toán, kết luận cuối cùng thuộc về bác sĩ.")

tab_nhap, tab_bang = st.tabs(["Nhập số liệu", "Bảng tiêu chuẩn đang dùng"])

with tab_nhap:
    c1, c2, c3 = st.columns(3)
    with c1:
        st.subheader("Thông tin chung")
        ten = st.text_input("Họ tên (không bắt buộc)")
        gioi_ui = st.radio("Giới tính", ["Nam", "Nữ"], horizontal=True)
        tuoi = st.number_input("Tuổi", min_value=15, max_value=100, value=30, step=1)
        dt_ui = st.radio("Đối tượng", ["Người lao động", "Học sinh, sinh viên"],
                         help="Bảng II.1.2 (lao động) hoặc II.1.1 (học sinh các trường đại học, TCCN, dạy nghề)")
    with c2:
        st.subheader("Thể lực (Mẫu 04)")
        chieu_cao = st.number_input("Chiều cao (cm)", min_value=100.0, max_value=220.0,
                                    value=165.0, step=0.5)
        can_nang = st.number_input("Cân nặng (kg)", min_value=20.0, max_value=200.0,
                                   value=55.0, step=0.5)
        vong_nguc = st.number_input("Vòng ngực trung bình (cm)", min_value=0.0, max_value=200.0,
                                    value=0.0, step=0.5,
                                    help="Để 0 nếu không có: công cụ tự tính = chiều cao / 2.")
        with st.expander("Hoặc nhập vòng ngực lúc hít vào / thở ra"):
            hit_vao = st.number_input("Hít vào gắng sức (cm)", min_value=0.0, max_value=200.0, value=0.0, step=0.5)
            tho_ra = st.number_input("Thở ra gắng sức (cm)", min_value=0.0, max_value=200.0, value=0.0, step=0.5)
    with c3:
        st.subheader("Huyết áp")
        tam_thu = st.number_input("Huyết áp tối đa / tâm thu (mmHg)", min_value=50, max_value=300,
                                  value=120, step=1)
        tam_truong = st.number_input("Huyết áp tối thiểu / tâm trương (mmHg)", min_value=30, max_value=200,
                                     value=80, step=1)
        ap_50 = st.checkbox("Người trên 50 tuổi: tạm dùng bảng 30-50 tuổi", value=True,
                            help="Văn bản chỉ có bảng huyết áp đến 50 tuổi.")
        khac = st.selectbox("Loại của các chỉ tiêu Tuần hoàn khác (mạch, giãn tĩnh mạch, nhịp tim, bệnh tim, máu)",
                            [1, 2, 3, 4, 5], format_func=lambda x: f"Loại {LA_MA[x]}",
                            help="Mặc định loại I. Chỉ dùng để gộp ra loại của nhóm Tuần hoàn.")

    gioi = "nam" if gioi_ui == "Nam" else "nu"
    doi_tuong = "lao_dong" if dt_ui.startswith("Người") else "hoc_sinh"

    st.divider()
    ten_hien = f" - {ten}" if ten.strip() else ""
    st.header(f"Kết quả{ten_hien}")

    loi = []
    try:
        tl = phan_loai_the_luc(gioi, doi_tuong, chieu_cao, can_nang,
                               vong_nguc or None, hit_vao or None, tho_ra or None)
    except ValueError as e:
        tl = None
        loi.append(str(e))
    try:
        ha = phan_loai_huyet_ap(int(tuoi), int(tam_thu), int(tam_truong), ap_50)
    except ValueError as e:
        ha = None
        loi.append(str(e))
    for m in loi:
        st.error(m)

    k1, k2 = st.columns(2)
    with k1:
        if tl:
            the_loai(tl.loai, "THỂ LỰC (TLC)", "· nhóm Thể lực")
            bang_ket_qua(tl)
    with k2:
        if ha:
            th = loai_tuan_hoan(ha.loai, ha.nhom_tuoi, khac)
            the_loai(th, "TUẦN HOÀN (TH)", "· nhóm Nội khoa - Tuần hoàn, chỉ tiêu 45 Huyết áp")
            bang_ket_qua(ha)
            if th != ha.loai:
                st.info(f"Huyết áp đang là loại {LA_MA[ha.loai]} nhưng nhóm Tuần hoàn xếp loại {LA_MA[th]} "
                        "theo ngoại lệ của Phụ lục 2 (chỉ riêng chỉ tiêu 45.1 huyết áp dưới 30 tuổi).")

    for ds in (tl, ha):
        if ds:
            for cb in ds.canh_bao:
                st.warning(cb)

    if tl and ha:
        tong = max(tl.loai, loai_tuan_hoan(ha.loai, ha.nhom_tuoi, khac))
        st.divider()
        st.subheader("Loại tạm tính từ 2 nhóm đã nhập")
        the_loai(tong, "Lấy loại thấp nhất của Thể lực và Tuần hoàn")
        st.caption("Sức khỏe chung theo QĐ 1613 là loại thấp nhất trong 13 chỉ số "
                   "(thể lực, mắt, TMH, RHM, tâm thần-thần kinh, tuần hoàn, hô hấp, tiêu hóa, "
                   "tiết niệu-sinh dục, vận động, da liễu, nội tiết, u). "
                   "Kết quả ở đây mới gồm 2 chỉ số, 11 chỉ số còn lại chưa xét.")

with tab_bang:
    st.markdown("Dữ liệu đọc từ `rules/the_luc.csv` và `rules/huyet_ap.csv`. "
                "Dòng đánh dấu `can_xac_nhan = 1` là chỗ văn bản gốc bị hở hoặc in sai, "
                "đang dùng giá trị tạm. Sửa file CSV là đổi được quy tắc.")
    st.subheader("Thể lực")
    st.dataframe(pd.DataFrame(doc_rules("the_luc.csv")), hide_index=True, width="stretch")
    st.subheader("Huyết áp")
    st.dataframe(pd.DataFrame(doc_rules("huyet_ap.csv")), hide_index=True, width="stretch")
