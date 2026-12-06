import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from engine import (lam_tron, loai_the_luc_tong, loai_tuan_hoan,
                    phan_loai_huyet_ap, phan_loai_the_luc)


def test_lam_tron():
    assert lam_tron(165.5) == 166 and lam_tron(159.49) == 159
    assert lam_tron(44.5) == 45 and lam_tron(80.48) == 80


# ---- Huyết áp
def test_ha_150_100_la_loai_4_ca_hai_nhom_tuoi():
    for tuoi in (25, 40):
        kq = phan_loai_huyet_ap(tuoi, 150, 100)
        assert kq.loai == 4


def test_ha_duoi_30():
    assert phan_loai_huyet_ap(25, 120, 75).loai == 1
    assert phan_loai_huyet_ap(25, 130, 75).loai == 2
    assert phan_loai_huyet_ap(25, 120, 88).loai == 2      # tâm trương 60-<90 => loại 2
    assert phan_loai_huyet_ap(25, 138, 80).loai == 3
    assert phan_loai_huyet_ap(25, 120, 92).loai == 3
    assert phan_loai_huyet_ap(25, 145, 80).loai == 4
    assert phan_loai_huyet_ap(25, 95, 55).loai == 4       # dưới 100/60


def test_ha_30_50():
    assert phan_loai_huyet_ap(40, 130, 80).loai == 1
    assert phan_loai_huyet_ap(40, 142, 92).loai == 3
    assert phan_loai_huyet_ap(40, 155, 98).loai == 4
    kq = phan_loai_huyet_ap(40, 148, 85)                  # 146-150: khoảng trống của văn bản
    assert kq.loai == 4 and any("146-150" in c for c in kq.canh_bao)


def test_ha_tren_50():
    kq = phan_loai_huyet_ap(60, 130, 80)
    assert kq.loai == 1 and kq.canh_bao
    with pytest.raises(ValueError):
        phan_loai_huyet_ap(60, 130, 80, ap_dung_tren_50=False)


def test_tuan_hoan_ngoai_le_phu_luc_2():
    assert loai_tuan_hoan(2, "duoi30") == 1
    assert loai_tuan_hoan(3, "duoi30") == 2
    assert loai_tuan_hoan(3, "30_50") == 3
    assert loai_tuan_hoan(4, "duoi30") == 4
    assert loai_tuan_hoan(2, "duoi30", loai_chi_tieu_khac=2) == 2


# ---- Thể lực
def test_the_luc_nam_lao_dong_loai_1():
    kq = phan_loai_the_luc("nam", "lao_dong", 170, 60, 85)
    assert kq.loai == 1


def test_the_luc_vong_nguc_tu_tinh():
    kq = phan_loai_the_luc("nam", "lao_dong", 170, 60)    # 170/2 = 85
    vn = [c for c in kq.chi_tieu if c.ten == "Vòng ngực"][0]
    assert vn.gia_tri == 85 and kq.loai == 1


def test_the_luc_vong_nguc_hit_tho():
    kq = phan_loai_the_luc("nam", "lao_dong", 170, 60, hit_vao=88, tho_ra=82)
    assert [c for c in kq.chi_tieu if c.ten == "Vòng ngực"][0].gia_tri == 85


def test_the_luc_ngoai_le_vong_nguc():
    # chỉ vòng ngực loại 2 => thể lực vẫn loại I
    assert loai_the_luc_tong(1, 1, 2) == 1
    # chỉ vòng ngực loại 3 => loại II
    assert loai_the_luc_tong(1, 2, 3) == 2
    assert loai_the_luc_tong(3, 1, 1) == 3
    assert loai_the_luc_tong(2, 4, 1) == 4
    assert loai_the_luc_tong(5, 1, 1) == 5


def test_the_luc_nu_lao_dong():
    # nữ 158 cm / 48 kg / vòng ngực tự tính 79 -> I
    assert phan_loai_the_luc("nu", "lao_dong", 158, 48).loai == 1
    # nữ 148 cm (loại 3) / 41 kg (loại 3) -> III
    assert phan_loai_the_luc("nu", "lao_dong", 148, 41).loai == 3
    # nữ 140 cm -> loại 5
    assert phan_loai_the_luc("nu", "lao_dong", 140, 50).loai == 5


def test_the_luc_lam_tron():
    # 49,5 kg làm tròn 50 => loại 1 (nam lao động)
    kq = phan_loai_the_luc("nam", "lao_dong", 170, 49.5, 85)
    assert [c for c in kq.chi_tieu if c.ten == "Cân nặng"][0].loai == 1
