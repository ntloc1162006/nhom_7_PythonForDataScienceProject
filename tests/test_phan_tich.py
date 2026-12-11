from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from chuoi_cung_ung.phan_tich import (
    CAU_HINH_MAC_DINH,
    BoPhanTichNghiepVu,
    BoTongHopDuLieu,
    LoiDuLieuRong,
    LoiPhanTich,
    doc_cau_hinh_tam,
)


@pytest.fixture
def df_mau_sach() -> pd.DataFrame:
    """Nap du lieu mau chuan tu tests/du_lieu_mau/mau_sach.csv."""
    duong_dan = Path(__file__).resolve().parent / "du_lieu_mau" / "mau_sach.csv"
    return pd.read_csv(duong_dan)


@pytest.fixture
def df_don_gian() -> pd.DataFrame:
    """Tao DataFrame nho gon de kiem chung chuan xac cac phep tinh."""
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


def test_doc_cau_hinh_tam_khi_thieu_tep(tmp_path: Path) -> None:
    """Tra ve cau hinh mac dinh khi tep YAML khong ton tai."""
    cau_hinh = doc_cau_hinh_tam(tmp_path / "khong_ton_tai.yaml")
    assert cau_hinh["nhom"] == "07"
    assert cau_hinh["cot_du_lieu"]["doanh_so"] == "doanh_thu_thuc"  # type: ignore[index]


def test_doc_cau_hinh_tam_tron_cot_du_lieu(tmp_path: Path) -> None:
    """Chi ghi de cot khai bao trong YAML va giu nguyen cac cot mac dinh con lai."""
    tep_yaml = tmp_path / "cau_hinh.yaml"
    tep_yaml.write_text("cot_du_lieu:\n  doanh_so: doanh_thu_custom\n", encoding="utf-8")

    cau_hinh = doc_cau_hinh_tam(tep_yaml)
    cot_map = cau_hinh["cot_du_lieu"]  # type: ignore[assignment]
    assert cot_map["doanh_so"] == "doanh_thu_custom"
    assert cot_map["loi_nhuan"] == "loi_nhuan_dong_don"


def test_bo_tong_hop_tang_truong_thang_va_nam(df_don_gian: pd.DataFrame) -> None:
    """Kiem tra tong hop thang/nam, ty le tang truong va bo dem __len__."""
    tong_hop = BoTongHopDuLieu()
    assert len(tong_hop) == 0

    bang_thang = tong_hop.tong_hop_theo_thang(df_don_gian)
    assert list(bang_thang["thang"]) == ["2025-01", "2025-02", "2026-01"]
    assert bang_thang.loc[0, "tong_doanh_thu_thuc"] == pytest.approx(200.0)
    assert np.isnan(bang_thang.loc[0, "tang_truong_doanh_thu_pct"])
    assert bang_thang.loc[1, "tang_truong_doanh_thu_pct"] == pytest.approx(-10.0)
    assert len(tong_hop) == 1

    bang_nam = tong_hop.tong_hop_theo_nam(df_don_gian)
    assert list(bang_nam["nam"]) == [2025, 2026]
    assert bang_nam.loc[0, "tong_doanh_thu_thuc"] == pytest.approx(380.0)
    assert bang_nam.loc[1, "tong_doanh_thu_thuc"] == pytest.approx(200.0)
    assert len(tong_hop) == 2
    assert "so_bang_da_tao=2" in repr(tong_hop)


def test_bo_tong_hop_bang_cheo_va_gom_nhom(df_don_gian: pd.DataFrame) -> None:
    """Kiem tra gom nhom va bang cheo nguy co giao tre."""
    tong_hop = BoTongHopDuLieu()
    bang_nhom = tong_hop.gom_nhom(df_don_gian, ["thi_truong"])
    assert set(bang_nhom["thi_truong"]) == {"APAC", "EU"}

    bang_cheo = tong_hop.bang_cheo_giao_tre(df_don_gian)
    assert bang_cheo.loc["First Class", "EU"] == pytest.approx(1.0)
    assert bang_cheo.loc["Standard Class", "APAC"] == pytest.approx(0.0)


def test_phan_tich_web_khong_nhan_doi_luot_xem(df_don_gian: pd.DataFrame) -> None:
    """Shoe A xuat hien o 3 dong nhung tong_luot_xem_sp phai dung max (500), khong phai 1500."""
    bo_phan_tich = BoPhanTichNghiepVu()
    bang_web, chi_so = bo_phan_tich.phan_tich_truy_cap_web_va_ban_hang(df_don_gian)

    dong_cleats = bang_web[bang_web["ten_danh_muc"] == "Cleats"].iloc[0]
    assert dong_cleats["tong_luot_xem_sp"] == 500
    assert dong_cleats["tong_doanh_thu_thuc"] == pytest.approx(400.0)
    assert dong_cleats["so_don_hang"] == 2
    assert "he_so_tuong_quan_truy_cap_doanh_thu" in chi_so


def test_phan_tich_day_du_tren_mau_sach(df_mau_sach: pd.DataFrame) -> None:
    """Chay toan bo pipeline phan_tich tren mau_sach.csv."""
    bo_phan_tich = BoPhanTichNghiepVu()
    ket_qua = bo_phan_tich.phan_tich(df_mau_sach)

    assert "ty_le_tang_truong_doanh_thu_tb_thang" in ket_qua
    assert "ty_le_tang_truong_doanh_thu_tb_nam" in ket_qua
    assert "ty_le_giao_tre_toan_he_thong" in ket_qua
    assert bo_phan_tich["ty_le_giao_tre_toan_he_thong"] == ket_qua["ty_le_giao_tre_toan_he_thong"]
    assert set(bo_phan_tich.bang_chi_tiet.keys()) == {
        "tang_truong_theo_thang",
        "tang_truong_theo_nam",
        "doanh_thu_phan_khuc_thanh_toan",
        "hieu_qua_thi_truong_danh_muc",
        "rui_ro_giao_tre_van_chuyen",
        "tuong_quan_truy_cap_ban_hang",
    }


def test_loi_khi_df_rong_hoac_thieu_cot(df_don_gian: pd.DataFrame) -> None:
    """Kiem tra nem dung LoiDuLieuRong va LoiPhanTich."""
    bo_tong_hop = BoTongHopDuLieu()

    with pytest.raises(LoiDuLieuRong):
        bo_tong_hop.tong_hop_theo_thang(df_don_gian.iloc[0:0])

    df_thieu_cot = df_don_gian.drop(columns=["doanh_thu_thuc"])
    with pytest.raises(LoiPhanTich):
        bo_tong_hop.gom_nhom(df_thieu_cot, ["thi_truong"])