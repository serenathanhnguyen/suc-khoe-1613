"""Phân loại THỂ LỰC và HUYẾT ÁP theo QĐ 1613/BYT-QĐ (15/08/1997).

Toàn bộ ngưỡng nằm trong thư mục rules/*.csv, sửa CSV là đổi được quy tắc,
không cần sửa code.
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass, field
from pathlib import Path

RULES_DIR = Path(__file__).parent / "rules"

TEN_LOAI = {
    1: "Loại I - Rất khỏe",
    2: "Loại II - Khỏe",
    3: "Loại III - Trung bình",
    4: "Loại IV - Yếu",
    5: "Loại V - Rất yếu",
}
LA_MA = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V"}


# ---------------------------------------------------------------- tiện ích
def lam_tron(x: float) -> int:
    """Phụ lục 1, mục 1: từ 0,5 trở lên làm tròn lên, dưới 0,5 bỏ phần lẻ."""
    return int(math.floor(x + 0.5))


def _so(s: str):
    s = (s or "").strip()
    return None if s == "" else float(s)


def doc_rules(ten_file: str) -> list[dict]:
    with open(RULES_DIR / ten_file, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["loai"] = int(r["loai"])
        r["min"] = _so(r["min"])
        r["max"] = _so(r["max"])
        r["can_xac_nhan"] = r.get("can_xac_nhan", "0").strip() == "1"
    return rows


def tra_loai(rows: list[dict], x: float) -> dict | None:
    """Tìm dòng quy tắc chứa x. Nếu nhiều dòng chồng lấn thì lấy loại tốt hơn
    (dòng cụ thể hơn, ví dụ HA tâm trương 65-85 thuộc loại 1 dù cũng nằm trong 60-89)."""
    khop = [
        r for r in rows
        if (r["min"] is None or x >= r["min"]) and (r["max"] is None or x <= r["max"])
    ]
    return min(khop, key=lambda r: r["loai"]) if khop else None


def _dinh_dang_so(x: float) -> str:
    return f"{x:g}"


def mo_ta_khoang(r: dict) -> str:
    """Mô tả khoảng tham chiếu của 1 dòng quy tắc dưới dạng chữ, dùng để hiển thị ngay
    dưới ô nhập, ví dụ '158-162', '163 trở lên', '149 trở xuống'."""
    mn, mx = r.get("min"), r.get("max")
    if mn is not None and mx is not None:
        if mn == mx:
            return _dinh_dang_so(mn)
        return f"{_dinh_dang_so(mn)} - {_dinh_dang_so(mx)}"
    if mn is not None:
        return f"{_dinh_dang_so(mn)} trở lên"
    if mx is not None:
        return f"{_dinh_dang_so(mx)} trở xuống"
    return "—"


@dataclass
class ChiTieu:
    ten: str
    gia_tri: float
    don_vi: str
    loai: int
    ghi_chu: str = ""
    can_xac_nhan: bool = False


@dataclass
class KetQua:
    loai: int
    chi_tieu: list[ChiTieu] = field(default_factory=list)
    canh_bao: list[str] = field(default_factory=list)
    nhom_tuoi: str | None = None


# ---------------------------------------------------------------- THỂ LỰC
def tinh_vong_nguc(chieu_cao: float, vong_nguc: float | None = None,
                   hit_vao: float | None = None, tho_ra: float | None = None):
    """Trả về (vòng ngực chưa làm tròn, cách tính). Phụ lục 1, mục 2."""
    if vong_nguc:
        return vong_nguc, "nhập trực tiếp (vòng ngực trung bình)"
    if hit_vao and tho_ra:
        return (hit_vao + tho_ra) / 2, "trung bình của hít vào gắng sức và thở ra gắng sức"
    return chieu_cao / 2, "tự tính = chiều cao / 2 (Phụ lục 1, mục 2)"


def loai_the_luc_tong(c: int, w: int, v: int) -> int:
    """Phụ lục 2 - dòng Thể lực. c, w, v = loại của chiều cao, cân nặng, vòng ngực."""
    xau_nhat = max(c, w, v)
    if xau_nhat >= 4:                       # có 1 chỉ tiêu loại 4 / loại 5
        return xau_nhat
    if xau_nhat == 3:
        # loại II nếu CHỈ có vòng ngực là loại 3 (chiều cao, cân nặng loại 1-2)
        return 2 if (c <= 2 and w <= 2) else 3
    if xau_nhat == 2:
        # loại I nếu CHỈ có vòng ngực là loại 2 (chiều cao, cân nặng loại 1)
        return 1 if (c == 1 and w == 1) else 2
    return 1


def phan_loai_the_luc(gioi: str, doi_tuong: str, chieu_cao: float, can_nang: float,
                      vong_nguc: float | None = None, hit_vao: float | None = None,
                      tho_ra: float | None = None) -> KetQua:
    """gioi: 'nam' | 'nu'. doi_tuong: 'lao_dong' | 'hoc_sinh'."""
    rules = [r for r in doc_rules("the_luc.csv")
             if r["gioi"] == gioi and r["doi_tuong"] == doi_tuong]
    vn_tho, cach = tinh_vong_nguc(chieu_cao, vong_nguc, hit_vao, tho_ra)
    gia_tri = {
        "chieu_cao": lam_tron(chieu_cao),
        "can_nang": lam_tron(can_nang),
        "vong_nguc": lam_tron(vn_tho),
    }
    ten = {"chieu_cao": ("Chiều cao", "cm"), "can_nang": ("Cân nặng", "kg"),
           "vong_nguc": ("Vòng ngực", "cm")}
    kq = KetQua(loai=0)
    loai = {}
    for ct, gt in gia_tri.items():
        r = tra_loai([x for x in rules if x["chi_tieu"] == ct], gt)
        if r is None:                       # không xảy ra với bảng hiện tại
            raise ValueError(f"Không tìm thấy quy tắc cho {ct}={gt}")
        loai[ct] = r["loai"]
        ghi = r["ghi_chu"]
        if ct == "vong_nguc":
            ghi = (f"Cách tính: {cach}" + (f". {ghi}" if ghi else ""))
        kq.chi_tieu.append(ChiTieu(ten[ct][0], gt, ten[ct][1], r["loai"], ghi, r["can_xac_nhan"]))
        if r["can_xac_nhan"]:
            kq.canh_bao.append(f"{ten[ct][0]} {gt} {ten[ct][1]}: {r['ghi_chu']}")
    kq.loai = loai_the_luc_tong(loai["chieu_cao"], loai["can_nang"], loai["vong_nguc"])
    return kq


# ---------------------------------------------------------------- TUỔI
def tuoi_tu_nhap(gia_tri: float, nam_hien_tai: int) -> tuple[int | None, bool]:
    """Cho phép ô 'Tuổi' nhận 1 trong 2 kiểu nhập:
    - Tuổi trực tiếp: 15-100.
    - Năm sinh: 1900-năm hiện tại, tự quy đổi tuổi = năm hiện tại - năm sinh.
    Trả về (tuổi, có_phải_nhập_năm_sinh). (None, False) nếu không khớp kiểu nào."""
    v = int(round(gia_tri))
    if 15 <= v <= 100:
        return v, False
    if 1900 <= v <= nam_hien_tai:
        return nam_hien_tai - v, True
    return None, False


# ---------------------------------------------------------------- HUYẾT ÁP
def nhom_tuoi_ha(tuoi: int, ap_dung_tren_50: bool = True) -> str | None:
    """Bảng 45.1: dưới 30 tuổi. Bảng 45.2: từ 30 đến 50 tuổi. Trên 50: văn bản không quy định."""
    if tuoi < 30:
        return "duoi30"
    if tuoi <= 50:
        return "30_50"
    return "30_50" if ap_dung_tren_50 else None


def phan_loai_huyet_ap(tuoi: int, tam_thu: int, tam_truong: int,
                       ap_dung_tren_50: bool = True) -> KetQua:
    """Chỉ tiêu 45 (Huyết áp động mạch) thuộc nhóm TUẦN HOÀN.
    Loại của chỉ tiêu = loại xấu hơn giữa huyết áp tối đa và tối thiểu."""
    kq = KetQua(loai=0)
    if tam_thu <= tam_truong:
        raise ValueError("Huyết áp tối đa phải lớn hơn tối thiểu.")
    nhom = nhom_tuoi_ha(tuoi, ap_dung_tren_50)
    kq.nhom_tuoi = nhom
    if nhom is None:
        raise ValueError("Văn bản chỉ quy định huyết áp cho người dưới 50 tuổi.")
    if tuoi > 50:
        kq.canh_bao.append(
            "Văn bản chỉ có bảng huyết áp đến 50 tuổi; đang tạm áp dụng bảng 30-50 tuổi cho người trên 50. "
            "Cần bác sĩ xác nhận.")
    rules = [r for r in doc_rules("huyet_ap.csv") if r["nhom_tuoi"] == nhom]
    nhan = {"tam_thu": ("Huyết áp tối đa (tâm thu)", tam_thu),
            "tam_truong": ("Huyết áp tối thiểu (tâm trương)", tam_truong)}
    loai_ct = []
    for ct, (ten, gt) in nhan.items():
        r = tra_loai([x for x in rules if x["chi_tieu"] == ct], gt)
        if r is None:
            raise ValueError(f"Không tìm thấy quy tắc cho {ten}={gt}")
        loai_ct.append(r["loai"])
        kq.chi_tieu.append(ChiTieu(ten, gt, "mmHg", r["loai"], r["ghi_chu"], r["can_xac_nhan"]))
        if r["can_xac_nhan"]:
            kq.canh_bao.append(f"{ten} {gt} mmHg: {r['ghi_chu']}")
    if nhom == "30_50" and (tam_thu < 100 or tam_truong < 60):
        kq.canh_bao.append("Huyết áp thấp: văn bản không có tiêu chí huyết áp thấp cho nhóm 30-50 tuổi.")
    kq.loai = max(loai_ct)
    if kq.loai >= 3:
        kq.canh_bao.append(
            "Phụ lục 1, mục 12: nếu huyết áp cao bất thường, cho nghỉ 10-15 phút rồi đo lại "
            "ít nhất 3 lần vào các thời điểm khác nhau trước khi kết luận.")
    return kq


# ---------------------------------------------------------------- GỘP CƠ QUAN
def loai_tuan_hoan(loai_ha: int, nhom_tuoi: str | None, loai_chi_tieu_khac: int = 1) -> int:
    """Phụ lục 2 - dòng Tuần hoàn (6 chỉ tiêu: 45 HA, 46 mạch, 47 giãn TM, 48 nhịp tim,
    49 bệnh tim, 50 máu). Ngoại lệ: nếu CHỈ có chỉ tiêu 45.1 (HA dưới 30 tuổi) là loại 2
    thì Tuần hoàn vẫn loại I; nếu CHỈ có 45.1 là loại 3 thì Tuần hoàn loại II."""
    xau_nhat = max(loai_ha, loai_chi_tieu_khac)
    if xau_nhat >= 4 or nhom_tuoi != "duoi30":
        return xau_nhat
    if loai_ha == 3 and loai_chi_tieu_khac <= 2:
        return 2
    if loai_ha == 2 and loai_chi_tieu_khac <= 1:
        return 1
    return xau_nhat


# ---------------------------------------------------------------- BMI & GỢI Ý ICD-10
# Phần dưới đây KHÔNG thuộc nội dung QĐ 1613/BYT-QĐ. Đây là lớp đánh giá bổ sung,
# dùng ngưỡng BMI tham khảo cho người châu Á (WHO / IDI&WPRO, 2000) và mã ICD-10
# tra cứu để GỢI Ý, không thay thế chẩn đoán của bác sĩ.
@dataclass
class DanhGiaICD:
    nhan: str              # tên đánh giá, ví dụ "Béo phì độ I"
    icd10: str = ""        # mã ICD-10 gợi ý, rỗng nếu bình thường
    ten_icd: str = ""      # tên mã ICD-10 (song ngữ)
    ghi_chu: str = ""      # ghi chú / căn cứ


def tinh_bmi(chieu_cao_cm: float, can_nang_kg: float) -> float:
    m = chieu_cao_cm / 100
    return can_nang_kg / (m * m)


# (BMI thấp, BMI cao, kết quả) — ngưỡng châu Á, KHÔNG phải ngưỡng của QĐ 1613.
_NGUONG_BMI_CHAU_A = [
    (0.0, 18.5, "Thiếu cân (gầy)", "R63.6", "Thiếu cân (Underweight)"),
    (18.5, 23.0, "Bình thường", "", ""),
    (23.0, 25.0, "Thừa cân (tiền béo phì)", "E66.3", "Thừa cân (Overweight)"),
    (25.0, 30.0, "Béo phì độ I", "E66.9", "Béo phì không xác định rõ (Obesity, unspecified)"),
    (30.0, math.inf, "Béo phì độ II trở lên", "E66.8", "Béo phì khác (Other obesity)"),
]


def danh_gia_bmi(bmi: float) -> DanhGiaICD:
    for duoi, tren, nhan, icd10, ten_icd in _NGUONG_BMI_CHAU_A:
        if duoi <= bmi < tren:
            return DanhGiaICD(
                nhan, icd10, ten_icd,
                f"BMI = {bmi:.1f}. Ngưỡng tham khảo cho người châu Á (WHO/IDI&WPRO, 2000), "
                "không thuộc QĐ 1613/BYT-QĐ — bác sĩ cần khám và xác nhận lại.",
            )
    return DanhGiaICD("Không xác định")


# Mốc tham khảo lâm sàng cho "cao quá mức" (tall stature) — KHÔNG thuộc QĐ 1613,
# vì bảng Thể lực của QĐ 1613 không có giới hạn trên cho chiều cao (loại I là "trở lên").
_NGUONG_QUA_CAO_CM = {"nam": 200.0, "nu": 185.0}


def danh_gia_chieu_cao_vuot_muc(gioi: str, chieu_cao_cm: float) -> DanhGiaICD | None:
    """Gợi ý mã ICD-10 khi chiều cao vượt mức cao bất thường so với mốc tham khảo lâm sàng.
    Chỉ là gợi ý tham khảo, không phải chẩn đoán."""
    nguong = _NGUONG_QUA_CAO_CM.get(gioi)
    if nguong is not None and chieu_cao_cm >= nguong:
        return DanhGiaICD(
            f"Chiều cao vượt mức (≥ {nguong:g} cm)",
            "E34.4", "Cao quá mức do thể tạng (Constitutional tall stature)",
            "Mốc tham khảo lâm sàng, không thuộc QĐ 1613/BYT-QĐ; nếu phát triển chiều cao bất "
            "thường, cần bác sĩ nội tiết khám loại trừ bệnh lý (vd. to đầu chi, rối loạn tuyến yên).",
        )
    return None


def danh_gia_the_trang(loai_chieu_cao: int, loai_can_nang: int) -> list[DanhGiaICD]:
    """Gợi ý mã ICD-10 khi chiều cao hoặc cân nặng bị xếp loại IV/V theo bảng Thể lực
    của QĐ 1613 (phần II.1). Chỉ là gợi ý tham khảo, không phải chẩn đoán."""
    ket_qua: list[DanhGiaICD] = []
    if loai_chieu_cao >= 4:
        muc = "nặng" if loai_chieu_cao == 5 else "nhẹ"
        ket_qua.append(DanhGiaICD(
            f"Chiều cao thấp mức độ {muc} (chỉ tiêu chiều cao xếp loại {LA_MA[loai_chieu_cao]})",
            "E34.3", "Lùn, không phân loại nơi khác (Short stature, not elsewhere classified)",
            "Gợi ý tham khảo; cần bác sĩ xác định nguyên nhân (dinh dưỡng, nội tiết, di truyền...).",
        ))
    if loai_can_nang >= 4:
        muc = "nặng" if loai_can_nang == 5 else "nhẹ"
        ket_qua.append(DanhGiaICD(
            f"Nhẹ cân mức độ {muc} (chỉ tiêu cân nặng xếp loại {LA_MA[loai_can_nang]})",
            "R63.6", "Thiếu cân (Underweight)",
            "Gợi ý tham khảo; cần bác sĩ đánh giá tình trạng dinh dưỡng đầy đủ.",
        ))
    return ket_qua
