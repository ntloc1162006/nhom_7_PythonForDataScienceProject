from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from chuoi_cung_ung.phan_tich import (
    CAU_HINH_MAC_DINH,
    BoTongHop,
    ChiSoThongKe,
    LoiDuLieuRong,
    LoiPhanTich,
    TraLoiCauHoi,
    doc_cau_hinh_tam,
    tong_hop,
    tra_loi_cau_hoi,
)


@pytest.fixture
def df_mau_sach() -> pd.DataFrame:
    """Nap du lieu mau tu tests/du_lieu_mau/mau_sach.csv."""
    duong_dan = Path(__file__).resolve().parent / "du_lieu_mau" / "mau_sach.csv"
    return pd.read_csv(duong_dan)


@pytest.fixture
def df_don_gian() -> pd.DataFrame:
    """Tao DataFrame nho gon de kiem tra phep tinh chinh xac."""
    cot = CAU_HINH_MAC_DINH["cot_du_lieu"]  # type: ignore[index]
    return pd.DataFrame(
        {
            cot["ma_dong"]: [1, 2, 3, 4],
            cot["ma_don"]: ["D1", "D1", "D2", "D3"],
            cot["ma_khach_hang"]: ["K1", "K1", "K2", "K3"],
            cot["ngay_dat"]: ["2025-01-10", "2025-01-15", "2025-02-05", "2026-01-20"],
            cot["ngay_giao"]: ["2025-01-12", "2025-01-17", "2025-02-10", "2026-01-22"],
            cot["phan_khuc"]: ["Consumer", "Consumer", "Corporate", "Home Office"],
            cot["thi_truong"]: ["APAC", "APAC", "EU", "APAC"],
            cot["khu_vuc"]: ["SEA", "SEA", "Central EU", "SEA"],
            cot["quoc_gia_don"]: ["VN", "VN", "DE", "VN"],
            cot["tinh_bang_don"]: ["HCM", "HCM", "Berlin", "HCM"],
            cot["thanh_pho_don"]: ["HCM", "HCM", "Berlin", "HCM"],
            cot["quoc_gia_khach"]: ["VN", "VN", "DE", "VN"],
            cot["tinh_bang_khach"]: ["HCM", "HCM", "Berlin", "HCM"],
            cot["thanh_pho_khach"]: ["HCM", "HCM", "Berlin", "HCM"],
            cot["ma_bo_phan"]: [1, 1, 2, 1],
            cot["bo_phan"]: ["Apparel", "Apparel", "Outdoors", "Apparel"],
            cot["ma_danh_muc"]: [10, 10, 20, 10],
            cot["danh_muc"]: ["Cleats", "Cleats", "Tent", "Cleats"],
            cot["ma_san_pham"]: [100, 100, 200, 100],
            cot["san_pham"]: ["Shoe A", "Shoe A", "Tent B", "Shoe A"],
            cot["thanh_toan"]: ["DEBIT", "DEBIT", "TRANSFER", "CASH"],
            cot["don_gia"]: [100.0, 100.0, 200.0, 100.0],
            cot["so_luong"]: [1, 1, 1, 2],
            cot["doanh_thu_gop"]: [100.0, 100.0, 200.0, 200.0],
            cot["tien_chiet_khau"]: [0.0, 0.0, 20.0, 0.0],
            cot["chiet_khau"]: [0.0, 0.0, 0.1, 0.0],
            cot["doanh_so"]: [100.0, 100.0, 180.0, 200.0],
            cot["loi_nhuan"]: [20.0, 20.0, -30.0, 50.0],
            cot["ty_suat_loi_nhuan"]: [0.2, 0.2, -0.1667, 0.25],
            cot["trang_thai_don"]: ["COMPLETE", "COMPLETE", "CANCELED", "COMPLETE"],
            cot["hinh_thuc_van_chuyen"]: [
                "Standard Class",
                "Standard Class",
                "First Class",
                "Standard Class",
            ],
            cot["ngay_giao_thuc_te"]: [2, 2, 5, 2],
            cot["ngay_giao_du_kien"]: [2, 2, 3, 3],
            cot["trang_thai_giao"]: [
                "Shipping on time",
                "Shipping on time",
                "Late delivery",
                "Advance shipping",
            ],
            cot["giao_tre"]: [0, 0, 1, 0],
            cot["luot_xem_sp"]: [500, 500, 1000, 500],
            cot["luot_them_gio_sp"]: [50, 50, 100, 50],
            cot["so_ngay_truy_cap_sp"]: [4, 4, 7, 4],
            cot["co_du_lieu_log"]: [True, True, True, True],
        }
    )


def test_cau_hinh_va_bo_tong_hop(tmp_path: Path, df_don_gian: pd.DataFrame) -> None:
    """Kiem tra doc_cau_hinh_tam, BoTongHop (groupby, bang_cheo, cua_so_truot)."""
    tep_yaml = tmp_path / "cau_hinh.yaml"
    tep_yaml.write_text("nhom: '07'\ncot_du_lieu:\n  doanh_so: doanh_thu_thuc\n", encoding="utf-8")
    cau_hinh = doc_cau_hinh_tam(tep_yaml)
    assert cau_hinh["nhom"] == "07"

    bth = BoTongHop(cau_hinh)
    assert len(bth) == 0

    bang_nhom = bth.gom_nhom(df_don_gian, ["thi_truong"])
    assert not bang_nhom.empty
    assert len(bth) == 1

    bang_pivot = bth.bang_cheo(df_don_gian)
    assert bang_pivot.loc["First Class", "EU"] == pytest.approx(1.0)
    assert len(bth) == 2

    bang_truot = bth.cua_so_truot_theo_thang(df_don_gian, kich_thuoc_cua_so=2)
    assert "doanh_thu_truot_2_ky" in bang_truot.columns
    assert len(bth) == 3
    assert "so_bang_da_tao=3" in repr(bth)


def test_chi_so_thong_ke_va_tra_loi_cau_hoi(df_don_gian: pd.DataFrame) -> None:
    """Kiem tra ChiSoThongKe, TraLoiCauHoi va hai ham cong khai tong_hop / tra_loi_cau_hoi."""
    tk = ChiSoThongKe()
    phan_vi = tk.tinh_trung_vi_va_phan_vi(df_don_gian, "doanh_thu_thuc")
    assert set(phan_vi.keys()) == {"trung_vi", "phan_vi_25", "phan_vi_75", "phan_vi_90"}
    assert tk.tinh_ty_so(10, 0) == 0.0

    cac_bang = tong_hop(df_don_gian)
    assert "tang_truong_theo_thang" in cac_bang
    assert "bang_cheo_giao_tre" in cac_bang

    kq_wrap = tra_loi_cau_hoi(df_don_gian)
    assert "ket_qua" in kq_wrap
    assert isinstance(kq_wrap["ket_qua"], dict)

    tl = TraLoiCauHoi()
    tl.giai_dap(df_don_gian)
    assert tl["hinh_thuc_van_chuyen_tre_nhat"] == "First Class"


def test_ngoai_le_du_lieu_rong_va_thieu_cot(df_don_gian: pd.DataFrame) -> None:
    """Kiem tra nem dung LoiDuLieuRong va LoiPhanTich."""
    bth = BoTongHop()
    with pytest.raises(LoiDuLieuRong):
        bth.gom_nhom(df_don_gian.iloc[0:0], ["thi_truong"])

    df_thieu = df_don_gian.drop(columns=["loi_nhuan_dong_don"])
    with pytest.raises(LoiPhanTich):
        bth.gom_nhom(df_thieu, ["thi_truong"])
