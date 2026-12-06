"""Streamlit: phân loại THỂ LỰC và HUYẾT ÁP theo QĐ 1613/BYT-QĐ (15/08/1997).

Chạy:  streamlit run app.py
"""
import pandas as pd
import streamlit as st

from engine import (LA_MA, TEN_LOAI, danh_gia_bmi, danh_gia_the_trang, doc_rules,
                    loai_tuan_hoan, phan_loai_huyet_ap, phan_loai_the_luc, tinh_bmi)

st.set_page_config(page_title="Phân loại sức khỏe QĐ 1613", page_icon="🩺", layout="wide")

MAU = {1: "#1b7f3b", 2: "#5a9e2f", 3: "#c58a00", 4: "#d2691e", 5: "#c0262d"}
MAU_ICD = "#6a4c93"


def the_loai(loai: int, nhan: str, phu: str = ""):
    st.markdown(
        f"""<div style="border-left:6px solid {MAU[loai]};padding:8px 14px;background:#f6f6f6;
        border-radius:6px;margin-bottom:6px">
        <div style="font-size:13px;color:#555">{nhan}</div>
        <div style="font-size:24px;font-weight:700;color:{MAU[loai]}">Loại {LA_MA[loai]}</div>
        <div style="font-size:12px;color:#666">{TEN_LOAI[loai].split(' - ')[1]} {phu}</div></div>""",
        unsafe_allow_html=True,
    )


def hop_icd(dg):
    """Hiển thị một gợi ý đánh giá + mã ICD-10 (nếu có)."""
    if not dg.icd10:
        st.success(f"**{dg.nhan}**")
        return
    st.markdown(
        f"""<div style="border-left:6px solid {MAU_ICD};padding:8px 14px;background:#f5f2fa;
        border-radius:6px;margin-bottom:6px">
        <div style="font-size:14px;font-weight:600;color:#333">{dg.nhan}</div>
        <div style="font-size:16px;font-weight:700;color:{MAU_ICD}">Mã ICD-10 gợi ý: {dg.icd10}</div>
        <div style="font-size:13px;color:#333">{dg.ten_icd}</div>
        <div style="font-size:12px;color:#666">{dg.ghi_chu}</div></div>""",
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


def so_float(raw: str):
    """Chuyển chuỗi nhập tay (cho phép dấu , hoặc .) sang float. None nếu để trống."""
    s = (raw or "").strip().replace(",", ".")
    if s == "":
        return None
    return float(s)


def so_int(raw: str):
    v = so_float(raw)
    return None if v is None else int(round(v))


st.title("🩺 Phân loại thể lực & huyết áp")
st.caption("Theo Quyết định 1613/BYT-QĐ ngày 15/08/1997 của Bộ Y tế. "
           "Công cụ hỗ trợ tính toán, kết luận cuối cùng thuộc về bác sĩ.")

tab_nhap, tab_bang = st.tabs(["Nhập số liệu", "Bảng tiêu chuẩn đang dùng"])

with tab_nhap:
    with st.form("form_nhap"):
        c1, c2, c3 = st.columns(3)
        with c1:
            st.subheader("Thông tin chung")
            gioi_ui = st.radio("Giới tính", ["Nam", "Nữ"], horizontal=True)
            tuoi_raw = st.text_input("Tuổi", placeholder="ví dụ 30")
            dt_ui = st.radio("Đối tượng", ["Người lao động", "Học sinh, sinh viên"],
                             help="Bảng II.1.2 (lao động) hoặc II.1.1 (học sinh các trường đại học, TCCN, dạy nghề)")
        with c2:
            st.subheader("Thể lực (Mẫu 04)")
            chieu_cao_raw = st.text_input("Chiều cao (cm)", placeholder="ví dụ 165")
            can_nang_raw = st.text_input("Cân nặng (kg)", placeholder="ví dụ 55")
            vong_nguc_raw = st.text_input(
                "Vòng ngực trung bình (cm)",
                placeholder="để trống nếu không có, tự tính = chiều cao / 2")
            with st.expander("Hoặc nhập vòng ngực lúc hít vào / thở ra"):
                hit_vao_raw = st.text_input("Hít vào gắng sức (cm)", placeholder="ví dụ 86")
                tho_ra_raw = st.text_input("Thở ra gắng sức (cm)", placeholder="ví dụ 82")
        with c3:
            st.subheader("Huyết áp")
            tam_thu_raw = st.text_input("Huyết áp tối đa / tâm thu (mmHg)", placeholder="ví dụ 120")
            tam_truong_raw = st.text_input("Huyết áp tối thiểu / tâm trương (mmHg)", placeholder="ví dụ 80")
            ap_50 = st.checkbox("Người trên 50 tuổi: tạm dùng bảng 30-50 tuổi", value=True,
                                help="Văn bản chỉ có bảng huyết áp đến 50 tuổi.")
            khac = st.selectbox("Loại của các chỉ tiêu Tuần hoàn khác (mạch, giãn tĩnh mạch, nhịp tim, bệnh tim, máu)",
                                [1, 2, 3, 4, 5], format_func=lambda x: f"Loại {LA_MA[x]}",
                                help="Mặc định loại I. Chỉ dùng để gộp ra loại của nhóm Tuần hoàn.")

        submitted = st.form_submit_button("Tính kết quả ▶", width="stretch")

    if submitted:
        loi = []
        try:
            tuoi = so_int(tuoi_raw)
            if tuoi is None:
                raise ValueError("Vui lòng nhập tuổi.")
            if not (15 <= tuoi <= 100):
                raise ValueError("Tuổi phải trong khoảng 15-100.")
        except ValueError as e:
            tuoi = None
            loi.append(str(e))

        try:
            chieu_cao = so_float(chieu_cao_raw)
            if chieu_cao is None:
                raise ValueError("Vui lòng nhập chiều cao.")
            if not (100.0 <= chieu_cao <= 220.0):
                raise ValueError("Chiều cao phải trong khoảng 100-220 cm.")
        except ValueError as e:
            chieu_cao = None
            loi.append(str(e))

        try:
            can_nang = so_float(can_nang_raw)
            if can_nang is None:
                raise ValueError("Vui lòng nhập cân nặng.")
            if not (20.0 <= can_nang <= 200.0):
                raise ValueError("Cân nặng phải trong khoảng 20-200 kg.")
        except ValueError as e:
            can_nang = None
            loi.append(str(e))

        try:
            vong_nguc = so_float(vong_nguc_raw)
            if vong_nguc is not None and not (0.0 <= vong_nguc <= 200.0):
                raise ValueError("Vòng ngực phải trong khoảng 0-200 cm.")
        except ValueError as e:
            vong_nguc = None
            loi.append(str(e))

        try:
            hit_vao = so_float(hit_vao_raw)
            if hit_vao is not None and not (0.0 <= hit_vao <= 200.0):
                raise ValueError("Hít vào gắng sức phải trong khoảng 0-200 cm.")
        except ValueError as e:
            hit_vao = None
            loi.append(str(e))

        try:
            tho_ra = so_float(tho_ra_raw)
            if tho_ra is not None and not (0.0 <= tho_ra <= 200.0):
                raise ValueError("Thở ra gắng sức phải trong khoảng 0-200 cm.")
        except ValueError as e:
            tho_ra = None
            loi.append(str(e))

        try:
            tam_thu = so_int(tam_thu_raw)
            if tam_thu is None:
                raise ValueError("Vui lòng nhập huyết áp tối đa.")
            if not (50 <= tam_thu <= 300):
                raise ValueError("Huyết áp tối đa phải trong khoảng 50-300 mmHg.")
        except ValueError as e:
            tam_thu = None
            loi.append(str(e))

        try:
            tam_truong = so_int(tam_truong_raw)
            if tam_truong is None:
                raise ValueError("Vui lòng nhập huyết áp tối thiểu.")
            if not (30 <= tam_truong <= 200):
                raise ValueError("Huyết áp tối thiểu phải trong khoảng 30-200 mmHg.")
        except ValueError as e:
            tam_truong = None
            loi.append(str(e))

        gioi = "nam" if gioi_ui == "Nam" else "nu"
        doi_tuong = "lao_dong" if dt_ui.startswith("Người") else "hoc_sinh"

        tl = ha = None
        if chieu_cao is not None and can_nang is not None:
            try:
                tl = phan_loai_the_luc(gioi, doi_tuong, chieu_cao, can_nang,
                                       vong_nguc or None, hit_vao or None, tho_ra or None)
            except ValueError as e:
                loi.append(str(e))
        if tuoi is not None and tam_thu is not None and tam_truong is not None:
            try:
                ha = phan_loai_huyet_ap(tuoi, tam_thu, tam_truong, ap_50)
            except ValueError as e:
                loi.append(str(e))

        st.session_state["ket_qua"] = {
            "loi": loi, "tl": tl, "ha": ha, "khac": khac,
            "chieu_cao": chieu_cao, "can_nang": can_nang,
        }

    kq_luu = st.session_state.get("ket_qua")
    if kq_luu is None:
        st.info("Nhập số liệu ở trên rồi nhấn Enter hoặc bấm **Tính kết quả** để xem phân loại.")
    else:
        loi, tl, ha = kq_luu["loi"], kq_luu["tl"], kq_luu["ha"]
        khac = kq_luu["khac"]
        chieu_cao, can_nang = kq_luu["chieu_cao"], kq_luu["can_nang"]

        for m in loi:
            st.error(m)

        st.divider()
        st.header("Kết quả")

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

        st.divider()
        st.subheader("Đánh giá bổ sung: BMI & gợi ý mã ICD-10")
        st.caption("Phần này **không thuộc** QĐ 1613/BYT-QĐ: dùng ngưỡng BMI tham khảo cho người châu Á "
                   "(WHO/IDI&WPRO, 2000). Mã ICD-10 chỉ là gợi ý tra cứu, bác sĩ cần khám và kết luận lại.")
        co_danh_gia_bo_sung = False
        if chieu_cao and can_nang:
            bmi = tinh_bmi(chieu_cao, can_nang)
            hop_icd(danh_gia_bmi(bmi))
            co_danh_gia_bo_sung = True
        if tl:
            loai_cc = next(c.loai for c in tl.chi_tieu if c.ten == "Chiều cao")
            loai_cn = next(c.loai for c in tl.chi_tieu if c.ten == "Cân nặng")
            for dg in danh_gia_the_trang(loai_cc, loai_cn):
                hop_icd(dg)
                co_danh_gia_bo_sung = True
        if not co_danh_gia_bo_sung:
            st.caption("Chưa đủ số liệu chiều cao/cân nặng để đánh giá.")

with tab_bang:
    st.markdown("Dữ liệu đọc từ `rules/the_luc.csv` và `rules/huyet_ap.csv`. "
                "Dòng đánh dấu `can_xac_nhan = 1` là chỗ văn bản gốc bị hở hoặc in sai, "
                "đang dùng giá trị tạm. Sửa file CSV là đổi được quy tắc.")
    st.subheader("Thể lực")
    st.dataframe(pd.DataFrame(doc_rules("the_luc.csv")), hide_index=True, width="stretch")
    st.subheader("Huyết áp")
    st.dataframe(pd.DataFrame(doc_rules("huyet_ap.csv")), hide_index=True, width="stretch")
