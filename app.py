"""Streamlit: phân loại THỂ LỰC và HUYẾT ÁP theo QĐ 1613/BYT-QĐ (15/08/1997).

Chạy:  streamlit run app.py
"""
from datetime import date

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from engine import (LA_MA, TEN_LOAI, danh_gia_bmi, danh_gia_chieu_cao_vuot_muc,
                    danh_gia_the_trang, doc_rules, lam_tron, loai_tuan_hoan, mo_ta_khoang,
                    nhom_tuoi_ha, phan_loai_huyet_ap, phan_loai_the_luc, tinh_bmi,
                    tinh_vong_nguc, tra_loai, tuoi_tu_nhap)

NAM_HIEN_TAI = date.today().year

st.set_page_config(page_title="Phân loại sức khỏe QĐ 1613", page_icon="🩺", layout="wide")

MAU = {1: "#1b7f3b", 2: "#5a9e2f", 3: "#c58a00", 4: "#d2691e", 5: "#c0262d"}
MAU_ICD = "#6a4c93"


@st.cache_data
def doc_rules_cached(ten_file: str):
    return doc_rules(ten_file)


def the_loai(loai: int, nhan: str, phu: str = ""):
    st.markdown(
        f"""<div style="border-left:6px solid {MAU[loai]};padding:8px 14px;background:#f6f6f6;
        border-radius:6px;margin-bottom:6px">
        <div style="font-size:13px;color:#555">{nhan}</div>
        <div style="font-size:24px;font-weight:700;color:{MAU[loai]}">Loại {LA_MA[loai]}</div>
        <div style="font-size:12px;color:#666">{TEN_LOAI[loai].split(' - ')[1]} {phu}</div></div>""",
        unsafe_allow_html=True,
    )


def dong_phan_loai(rows: list[dict], x: float, don_vi: str = ""):
    """In ngay dưới một ô nhập: loại ứng với giá trị x và khoảng tham chiếu của loại đó."""
    r = tra_loai(rows, x)
    if r is None:
        st.caption("Không tìm thấy quy tắc phù hợp cho giá trị này.")
        return
    mau = MAU[r["loai"]]
    don_vi_txt = f" {don_vi}" if don_vi else ""
    st.markdown(
        f"""<div style="margin:-8px 0 12px 2px;font-size:13.5px;line-height:1.5">
        <span style="font-weight:700;color:{mau}">→ Loại {LA_MA[r['loai']]}</span>
        <span style="color:#666"> · khoảng tham chiếu: {mo_ta_khoang(r)}{don_vi_txt}</span></div>""",
        unsafe_allow_html=True,
    )
    if r["can_xac_nhan"]:
        st.caption(f"⚠ {r['ghi_chu']}")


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


def doc_so(raw: str, lo: float, hi: float, ten: str):
    """Phân tích 1 ô nhập (cho phép dấu , hoặc .). Trả (giá_trị, lỗi).
    Để trống -> (None, None) — coi là chưa nhập, không phải lỗi."""
    s = (raw or "").strip().replace(",", ".")
    if s == "":
        return None, None
    try:
        v = float(s)
    except ValueError:
        return None, f"{ten}: vui lòng nhập một số hợp lệ."
    if not (lo <= v <= hi):
        return None, f"{ten}: phải trong khoảng {lo:g}-{hi:g}."
    return v, None


st.title("🩺 Phân loại thể lực & huyết áp")
st.caption("Theo Quyết định 1613/BYT-QĐ ngày 15/08/1997 của Bộ Y tế. "
           "Nhập xong một ô, nhấn Tab / Enter / mũi tên xuống để qua ô kế tiếp — "
           "kết quả phân loại hiện ngay bên dưới ô đó. "
           "Công cụ hỗ trợ tính toán, kết luận cuối cùng thuộc về bác sĩ.")

# Cho phép Enter và mũi tên xuống chuyển sang ô nhập liệu kế tiếp, giống phím Tab.
# Chạy trong 1 component ẩn (height=0), thao tác trên DOM của trang chính qua window.parent.
components.html(
    """
    <script>
    (function () {
        const KHOA = "__phanloai1613_focus_next_idx";

        function layCacO() {
            try {
                return Array.from(window.parent.document.querySelectorAll('input[type="text"]'));
            } catch (e) {
                return [];
            }
        }

        function ganSuKien() {
            const cacO = layCacO();
            cacO.forEach((o, idx) => {
                if (o.dataset.daGanDieuHuong) return;
                o.dataset.daGanDieuHuong = "1";
                o.addEventListener("keydown", function (e) {
                    if (e.key === "ArrowDown") {
                        e.preventDefault();
                        const ke_tiep = layCacO()[idx + 1];
                        if (ke_tiep) ke_tiep.focus();
                    } else if (e.key === "Enter") {
                        // Để Streamlit tự commit giá trị + chạy lại; chỉ lưu vị trí ô kế
                        // tiếp, script sẽ focus lại sau khi trang chạy lại xong.
                        try {
                            window.parent.sessionStorage.setItem(KHOA, String(idx + 1));
                        } catch (err) {}
                    }
                });
            });
        }

        function phucHoiFocus() {
            let idxStr;
            try {
                idxStr = window.parent.sessionStorage.getItem(KHOA);
            } catch (e) {
                return;
            }
            if (idxStr === null) return;
            const idx = parseInt(idxStr, 10);
            const cacO = layCacO();
            if (cacO.length > idx && document.activeElement !== cacO[idx]) {
                cacO[idx].focus();
                try {
                    window.parent.sessionStorage.removeItem(KHOA);
                } catch (e) {}
            }
        }

        setInterval(function () {
            ganSuKien();
            phucHoiFocus();
        }, 250);
    })();
    </script>
    """,
    height=0,
)

tab_nhap, tab_bang = st.tabs(["Nhập số liệu", "Bảng tiêu chuẩn đang dùng"])

with tab_nhap:
    loi: list[str] = []
    c1, c2, c3 = st.columns(3)

    with c1:
        st.subheader("Thông tin chung")
        gioi_ui = st.radio("Giới tính", ["Nam", "Nữ"], horizontal=True)
        tuoi_raw = st.text_input(
            "Tuổi (hoặc năm sinh)",
            placeholder="ví dụ 30, hoặc năm sinh ví dụ 1996")
        dt_ui = st.radio("Đối tượng", ["Người lao động", "Học sinh, sinh viên"],
                         help="Bảng II.1.2 (lao động) hoặc II.1.1 (học sinh các trường đại học, TCCN, dạy nghề)")

    gioi = "nam" if gioi_ui == "Nam" else "nu"
    doi_tuong = "lao_dong" if dt_ui.startswith("Người") else "hoc_sinh"

    tuoi = la_nam_sinh = None
    loi_tuoi = None
    s_tuoi = (tuoi_raw or "").strip().replace(",", ".")
    if s_tuoi != "":
        try:
            v_tuoi = float(s_tuoi)
        except ValueError:
            loi_tuoi = "Tuổi: vui lòng nhập một số hợp lệ (tuổi hoặc năm sinh)."
        else:
            tuoi, la_nam_sinh = tuoi_tu_nhap(v_tuoi, NAM_HIEN_TAI)
            if tuoi is None:
                loi_tuoi = (f"Tuổi: nhập tuổi trong khoảng 15-100, hoặc năm sinh hợp lệ "
                           f"(1900-{NAM_HIEN_TAI}).")
    if loi_tuoi:
        loi.append(loi_tuoi)
    elif la_nam_sinh:
        with c1:
            st.caption(f"Năm sinh {int(v_tuoi)} → tuổi tính được: {tuoi}.")

    the_luc_rows_all = doc_rules_cached("the_luc.csv")
    ha_rows_all = doc_rules_cached("huyet_ap.csv")

    def rows_the_luc(chi_tieu: str):
        return [r for r in the_luc_rows_all
                if r["gioi"] == gioi and r["doi_tuong"] == doi_tuong and r["chi_tieu"] == chi_tieu]

    with c2:
        st.subheader("Thể lực (Mẫu 04)")
        chieu_cao_raw = st.text_input("Chiều cao (cm)", placeholder="ví dụ 165")
        chieu_cao, loi_cc = doc_so(chieu_cao_raw, 100.0, 220.0, "Chiều cao")
        if loi_cc:
            st.caption(f"⚠ {loi_cc}")
        elif chieu_cao is not None:
            dong_phan_loai(rows_the_luc("chieu_cao"), lam_tron(chieu_cao), "cm")

        can_nang_raw = st.text_input("Cân nặng (kg)", placeholder="ví dụ 55")
        can_nang, loi_cn = doc_so(can_nang_raw, 20.0, 200.0, "Cân nặng")
        if loi_cn:
            st.caption(f"⚠ {loi_cn}")
        elif can_nang is not None:
            dong_phan_loai(rows_the_luc("can_nang"), lam_tron(can_nang), "kg")

        vong_nguc_raw = st.text_input(
            "Vòng ngực trung bình (cm)",
            placeholder="để trống nếu không có, tự tính = chiều cao / 2")
        vong_nguc, loi_vn = doc_so(vong_nguc_raw, 0.0, 200.0, "Vòng ngực")
        if loi_vn:
            st.caption(f"⚠ {loi_vn}")

        with st.expander("Hoặc nhập vòng ngực lúc hít vào / thở ra"):
            hit_vao_raw = st.text_input("Hít vào gắng sức (cm)", placeholder="ví dụ 86")
            tho_ra_raw = st.text_input("Thở ra gắng sức (cm)", placeholder="ví dụ 82")
        hit_vao, loi_hv = doc_so(hit_vao_raw, 0.0, 200.0, "Hít vào gắng sức")
        tho_ra, loi_tr = doc_so(tho_ra_raw, 0.0, 200.0, "Thở ra gắng sức")
        for e in (loi_hv, loi_tr):
            if e:
                st.caption(f"⚠ {e}")

        if chieu_cao is not None:
            vn_dung, cach = tinh_vong_nguc(chieu_cao, vong_nguc, hit_vao, tho_ra)
            vn_lam_tron = lam_tron(vn_dung)
            st.caption(f"Vòng ngực dùng để phân loại: {vn_lam_tron} cm ({cach})")
            dong_phan_loai(rows_the_luc("vong_nguc"), vn_lam_tron, "cm")

    with c3:
        st.subheader("Huyết áp")
        tam_thu_raw = st.text_input("Huyết áp tối đa / tâm thu (mmHg)", placeholder="ví dụ 120")
        tam_thu, loi_tt = doc_so(tam_thu_raw, 50, 300, "Huyết áp tối đa")
        if loi_tt:
            st.caption(f"⚠ {loi_tt}")

        tam_truong_raw = st.text_input("Huyết áp tối thiểu / tâm trương (mmHg)", placeholder="ví dụ 80")
        tam_truong, loi_ttr = doc_so(tam_truong_raw, 30, 200, "Huyết áp tối thiểu")
        if loi_ttr:
            st.caption(f"⚠ {loi_ttr}")

        ap_50 = st.checkbox("Người trên 50 tuổi: tạm dùng bảng 30-50 tuổi", value=True,
                            help="Văn bản chỉ có bảng huyết áp đến 50 tuổi.")
        khac = st.selectbox("Loại của các chỉ tiêu Tuần hoàn khác (mạch, giãn tĩnh mạch, nhịp tim, bệnh tim, máu)",
                            [1, 2, 3, 4, 5], format_func=lambda x: f"Loại {LA_MA[x]}",
                            help="Mặc định loại I. Chỉ dùng để gộp ra loại của nhóm Tuần hoàn.")

        nhom = nhom_tuoi_ha(int(tuoi), ap_50) if tuoi is not None else None

        def rows_ha(chi_tieu: str):
            return [r for r in ha_rows_all if r["nhom_tuoi"] == nhom and r["chi_tieu"] == chi_tieu]

        if tuoi is None:
            if tam_thu is not None or tam_truong is not None:
                st.caption("Nhập tuổi để biết nhóm bảng huyết áp áp dụng.")
        elif nhom is None:
            st.caption("Văn bản chỉ quy định huyết áp cho người dưới 50 tuổi.")
        else:
            if tam_thu is not None:
                dong_phan_loai(rows_ha("tam_thu"), int(round(tam_thu)), "mmHg")
            if tam_truong is not None:
                dong_phan_loai(rows_ha("tam_truong"), int(round(tam_truong)), "mmHg")

    st.divider()
    st.header("Kết quả")

    tl = ha = None
    if chieu_cao is not None and can_nang is not None:
        try:
            tl = phan_loai_the_luc(gioi, doi_tuong, chieu_cao, can_nang, vong_nguc, hit_vao, tho_ra)
        except ValueError as e:
            loi.append(str(e))
    if tuoi is not None and tam_thu is not None and tam_truong is not None:
        try:
            ha = phan_loai_huyet_ap(int(tuoi), int(round(tam_thu)), int(round(tam_truong)), ap_50)
        except ValueError as e:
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

    if chieu_cao is not None or can_nang is not None:
        st.divider()
        st.subheader("Đánh giá bổ sung: BMI & gợi ý mã ICD-10")
        st.caption("Phần này **không thuộc** QĐ 1613/BYT-QĐ: dùng ngưỡng BMI tham khảo cho người châu Á "
                   "(WHO/IDI&WPRO, 2000). Mã ICD-10 chỉ là gợi ý tra cứu, bác sĩ cần khám và kết luận lại.")
        if chieu_cao is not None and can_nang is not None:
            bmi = tinh_bmi(chieu_cao, can_nang)
            hop_icd(danh_gia_bmi(bmi))
        else:
            st.caption("Cần nhập cả chiều cao và cân nặng để tính BMI.")
        if tl:
            loai_cc = next(c.loai for c in tl.chi_tieu if c.ten == "Chiều cao")
            loai_cn = next(c.loai for c in tl.chi_tieu if c.ten == "Cân nặng")
            for dg in danh_gia_the_trang(loai_cc, loai_cn):
                hop_icd(dg)
        if chieu_cao is not None:
            dg_cao = danh_gia_chieu_cao_vuot_muc(gioi, chieu_cao)
            if dg_cao:
                hop_icd(dg_cao)

with tab_bang:
    st.markdown("Dữ liệu đọc từ `rules/the_luc.csv` và `rules/huyet_ap.csv`. "
                "Dòng đánh dấu `can_xac_nhan = 1` là chỗ văn bản gốc bị hở hoặc in sai, "
                "đang dùng giá trị tạm. Sửa file CSV là đổi được quy tắc.")
    st.subheader("Thể lực")
    st.dataframe(pd.DataFrame(doc_rules_cached("the_luc.csv")), hide_index=True, width="stretch")
    st.subheader("Huyết áp")
    st.dataframe(pd.DataFrame(doc_rules_cached("huyet_ap.csv")), hide_index=True, width="stretch")
