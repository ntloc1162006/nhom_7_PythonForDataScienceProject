from __future__ import annotations

import sys
from pathlib import Path
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from chuoi_cung_ung.lop_co_so import BangRongError, LoiDuAn, ThieuCotError  # noqa: E402
from chuoi_cung_ung.phan_tich import (  # noqa: E402
    COT_MAC_DINH,
    BoTongHop,
    ChiSoThongKe,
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
    """Tao DataFrame nho gon co du cac cot chuan theo COT_MAC_DINH."""
    c = COT_MAC_DINH
    return pd.DataFrame(
        {
            c["ma_dong_don_hang"]: [1, 2, 3, 4],
            c["ma_don_hang"]: ["D1", "D1", "D2", "D3"],
            c["ma_khach_hang"]: ["K1", "K1", "K2", "K3"],
            c["ngay_dat_hang"]: ["2025-01-10", "2025-01-15", "2025-02-05", "2026-01-20"],
            c["ngay_giao_hang"]: ["2025-01-12", "2025-01-17", "2025-02-10", "2026-01-22"],
            c["phan_khuc_khach_hang"]: ["Consumer", "Consumer", "Corporate", "Home Office"],
            c["thi_truong"]: ["APAC", "APAC", "EU", "APAC"],
            c["khu_vuc_dat_hang"]: ["SEA", "SEA", "Central EU", "SEA"],
            c["quoc_gia_dat_hang"]: ["VN", "VN", "DE", "VN"],
            c["tinh_bang_dat_hang"]: ["HCM", "HCM", "Berlin", "HCM"],
            c["thanh_pho_dat_hang"]: ["HCM", "HCM", "Berlin", "HCM"],
            c["quoc_gia_khach_hang"]: ["VN", "VN", "DE", "VN"],
            c["tinh_bang_khach_hang"]: ["HCM", "HCM", "Berlin", "HCM"],
            c["thanh_pho_khach_hang"]: ["HCM", "HCM", "Berlin", "HCM"],
            c["ma_bo_phan"]: [1, 1, 2, 1],
            c["ten_bo_phan"]: ["Apparel", "Apparel", "Outdoors", "Apparel"],
            c["ma_danh_muc"]: [10, 10, 20, 10],
            c["ten_danh_muc"]: ["Cleats", "Cleats", "Tent", "Cleats"],
            c["ma_san_pham"]: [100, 100, 200, 100],
            c["ten_san_pham"]: ["Shoe A", "Shoe A", "Tent B", "Shoe A"],
            c["phuong_thuc_thanh_toan"]: ["DEBIT", "DEBIT", "TRANSFER", "CASH"],
            c["don_gia_san_pham"]: [100.0, 100.0, 200.0, 100.0],
            c["so_luong_dat"]: [1, 1, 1, 2],
            c["doanh_thu_gop"]: [100.0, 100.0, 200.0, 200.0],
            c["tien_chiet_khau"]: [0.0, 0.0, 20.0, 0.0],
            c["ty_le_chiet_khau"]: [0.0, 0.0, 0.1, 0.0],
            c["doanh_thu_thuc"]: [100.0, 100.0, 180.0, 200.0],
            c["loi_nhuan_dong_don"]: [20.0, 20.0, -30.0, 50.0],
            c["ty_suat_loi_nhuan"]: [0.2, 0.2, -0.1667, 0.25],
            c["trang_thai_don_hang"]: ["COMPLETE", "COMPLETE", "CANCELED", "COMPLETE"],
            c["hinh_thuc_giao_hang"]: [
                "Standard Class",
                "Standard Class",
                "First Class",
                "Standard Class",
            ],
            c["so_ngay_giao_thuc_te"]: [2, 2, 5, 2],
            c["so_ngay_giao_du_kien"]: [2, 2, 3, 3],
            c["trang_thai_giao_hang"]: [
                "Shipping on time",
                "Shipping on time",
                "Late delivery",
                "Advance shipping",
            ],
            c["nguy_co_giao_tre"]: [0, 0, 1, 0],
            c["tong_luot_xem_sp"]: [500, 500, 1000, 500],
            c["tong_luot_them_gio_sp"]: [50, 50, 100, 50],
            c["so_ngay_truy_cap_sp"]: [4, 4, 7, 4],
            c["co_du_lieu_nhat_ky"]: [True, True, True, True],
        }
    )


def test_cau_hinh_va_bo_tong_hop(tmp_path: Path, df_don_gian: pd.DataFrame) -> None:
    """Kiem tra doc_cau_hinh_tam va cac bang tong hop cua BoTongHop."""
    tep_yaml = tmp_path / "cau_hinh.yaml"
    tep_yaml.write_text(
        "nhom: '07'\ncot_phan_tich:\n  doanh_thu_thuc: doanh_thu_thuc\n",
        encoding="utf-8",
    )
    cau_hinh = doc_cau_hinh_tam(tep_yaml)
    assert cau_hinh["nhom"] == "07"

    bth = BoTongHop(cau_hinh)
    tong_quan = bth.tong_hop_tong_quan(df_don_gian)
    assert tong_quan["so_dong_phan_tich"] == 4
    assert tong_quan["so_don_hang_duy_nhat"] == 3
    assert tong_quan["tong_doanh_thu_thuc"] == pytest.approx(580.0)

    bang_dm = bth.bang_theo_danh_muc(df_don_gian)
    assert not bang_dm.empty
    assert bang_dm.iloc[0]["ten_danh_muc"] == "Cleats"

    bang_giao = bth.bang_theo_hinh_thuc_giao(df_don_gian)
    assert not bang_giao.empty

    bang_sp = bth.bang_san_pham_va_web(df_don_gian)
    assert not bang_sp.empty
    assert "ty_le_them_gio_tren_xem_pct" in bang_sp.columns


def test_chi_so_thong_ke_va_tra_loi_cau_hoi(df_don_gian: pd.DataFrame) -> None:
    """Kiem tra ChiSoThongKe, TraLoiCauHoi va hai ham cong khai tong_hop / tra_loi_cau_hoi."""
    tk = ChiSoThongKe()
    chi_so = tk.tinh_chi_so(df_don_gian)
    assert chi_so["so_san_pham_duy_nhat"] == 2
    assert chi_so["tong_doanh_thu_thuc"] == pytest.approx(580.0)

    bang_th = tong_hop(df_don_gian, ["ten_danh_muc"])
    assert isinstance(bang_th, pd.DataFrame)
    assert not bang_th.empty
    assert {"ten_danh_muc", "tong_doanh_thu", "tong_loi_nhuan"}.issubset(
        bang_th.columns
    )

    kq = tra_loi_cau_hoi(df_don_gian)
    assert kq["danh_muc_doanh_thu_cao_nhat"] == "Cleats"
    assert kq["hinh_thuc_giao_tre_nhat"] == "First Class"

    tl = TraLoiCauHoi()
    kq_tl = tl.giai_dap(df_don_gian)
    assert kq_tl["hinh_thuc_giao_tre_nhat"] == "First Class"


def test_ngoai_le_du_lieu_rong_va_thieu_cot(
    tmp_path: Path, df_don_gian: pd.DataFrame
) -> None:
    """Kiem tra nem dung BangRongError, ThieuCotError va LoiDuAn."""
    bth = BoTongHop()
    with pytest.raises(BangRongError):
        bth.tong_hop_tong_quan(df_don_gian.iloc[0:0])

    df_thieu = df_don_gian.drop(columns=["loi_nhuan_dong_don"])
    with pytest.raises(ThieuCotError):
        bth.tong_hop_tong_quan(df_thieu)

    tep_sai = tmp_path / "cau_hinh_sai.yaml"
    tep_sai.write_text("- khong_phai_dict\n", encoding="utf-8")
    with pytest.raises(LoiDuAn):
        doc_cau_hinh_tam(tep_sai)


def test_tong_hop_truong_hop_thuong(df_don_gian: pd.DataFrame) -> None:
    """Kiem tra ham cong khai tong_hop tra ve dung cac cot thong ke theo nhom."""
    bang_th = tong_hop(df_don_gian, ["ten_danh_muc"])
    assert isinstance(bang_th, pd.DataFrame)
    assert not bang_th.empty
    assert {"ten_danh_muc", "tong_doanh_thu", "tong_loi_nhuan"}.issubset(
        bang_th.columns
    )


def test_tong_hop_bang_rong(df_don_gian: pd.DataFrame) -> None:
    """Kiem tra tong_hop nem BangRongError khi DataFrame dau vao rong."""
    with pytest.raises(BangRongError):
        tong_hop(df_don_gian.iloc[0:0], ["ten_danh_muc"])


def test_tong_hop_thieu_cot_bat_buoc(df_don_gian: pd.DataFrame) -> None:
    """Kiem tra tong_hop nem ThieuCotError khi thieu cot nhom hoac cot chi so."""
    df_thieu = df_don_gian.drop(columns=["ten_danh_muc"])
    with pytest.raises(ThieuCotError):
        tong_hop(df_thieu, ["ten_danh_muc"])


def test_tong_hop_tham_so_theo_rong(df_don_gian: pd.DataFrame) -> None:
    """Kiem tra tong_hop nem LoiDuAn khi danh sach cot nhom `theo` rong."""
    with pytest.raises(LoiDuAn):
        tong_hop(df_don_gian, [])


def test_tra_loi_cau_hoi_truong_hop_thuong(df_don_gian: pd.DataFrame) -> None:
    """Kiem tra ham cong khai tra_loi_cau_hoi tra ve du chi so chinh."""
    kq = tra_loi_cau_hoi(df_don_gian)
    assert isinstance(kq, dict)
    assert kq["danh_muc_doanh_thu_cao_nhat"] == "Cleats"
    assert kq["hinh_thuc_giao_tre_nhat"] == "First Class"


def test_tra_loi_cau_hoi_bang_rong(df_don_gian: pd.DataFrame) -> None:
    """Kiem tra tra_loi_cau_hoi nem BangRongError khi DataFrame rong."""
    with pytest.raises(BangRongError):
        tra_loi_cau_hoi(df_don_gian.iloc[0:0])


def test_tra_loi_cau_hoi_thieu_cot_bat_buoc(df_don_gian: pd.DataFrame) -> None:
    """Kiem tra tra_loi_cau_hoi nem ThieuCotError khi thieu cot bat buoc."""
    df_thieu = df_don_gian.drop(columns=["doanh_thu_thuc"])
    with pytest.raises(ThieuCotError):
        tra_loi_cau_hoi(df_thieu)