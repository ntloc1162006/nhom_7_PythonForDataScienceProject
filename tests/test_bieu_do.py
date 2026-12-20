"""Kiem thu don vi va ca bien cho mo-dun ve bieu do."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from chuoi_cung_ung.bieu_do import (  # noqa: E402
    BangRongError,
    BieuDoPhanBo,
    BieuDoSoSanhNhom,
    BieuDoTuongQuan,
    BoVeBieuDo,
    CotToanThieuError,
    LoiCauHinhBieuDoError,
    ThieuCotError,
    ve_bieu_do,
)


@pytest.fixture
def df_mau_bieu_do() -> pd.DataFrame:
    """Tao bang du lieu mau nho theo luoc do cot chuan phuc vu kiem thu."""
    return pd.DataFrame({
        "phan_khuc_khach_hang": [
            "Consumer",
            "Corporate",
            "Home Office",
            "Consumer",
            "Corporate",
            "Consumer",
        ],
        "ten_danh_muc": [
            "Cleats",
            "Fishing",
            "Cleats",
            "Camping & Hiking",
            "Water Sports",
            "Fishing",
        ],
        "ten_san_pham": [
            "Giay Cleats A",
            "Can cau B",
            "Giay Cleats C",
            "Leu trai D",
            "Ao phao E",
            "Can cau B",
        ],
        "doanh_thu_thuc": [
            1200000.0,
            850000.0,
            500000.0,
            650000.0,
            920000.0,
            740000.0,
        ],
        "hinh_thuc_giao_hang": [
            "Standard Class",
            "First Class",
            "Second Class",
            "Same Day",
            "Standard Class",
            "Second Class",
        ],
        "so_ngay_giao_thuc_te": [4, 2, 5, 1, 3, 6],
        "so_ngay_giao_du_kien": [4, 1, 3, 0, 4, 3],
        "ngay_dat_hang": [
            "2017-01-15",
            "2017-02-10",
            "2017-03-05",
            "2017-04-20",
            "2017-05-11",
            "2017-06-18",
        ],
        "tong_luot_xem_sp": [24000, 18000, 15000, 12000, 21000, 18000],
        "co_du_lieu_nhat_ky": [True, True, True, True, True, True],
    })


def test_ve_bieu_do_truong_hop_thuong(
    df_mau_bieu_do: pd.DataFrame,
    tmp_path: Path,
) -> None:
    """Kiem tra ve_bieu_do sinh du 5 tep PNG hop le va khong sua df goc."""
    cot_ban_dau = list(df_mau_bieu_do.columns)
    ban_sao_goc = df_mau_bieu_do.copy()

    cac_tep = ve_bieu_do(df_mau_bieu_do, tmp_path)

    assert len(cac_tep) == 5
    for tep in cac_tep:
        assert isinstance(tep, Path)
        assert tep.parent == tmp_path
        assert tep.exists()
        assert tep.suffix == ".png"
        assert tep.stat().st_size > 0
        with tep.open("rb") as f:
            assert f.read(8) == b"\x89PNG\r\n\x1a\n"

    assert list(df_mau_bieu_do.columns) == cot_ban_dau
    pd.testing.assert_frame_equal(df_mau_bieu_do, ban_sao_goc)


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Kiem tra phat BangRongError khi truyen vao bang du lieu rong."""
    df_rong = pd.DataFrame()
    with pytest.raises(BangRongError):
        ve_bieu_do(df_rong, tmp_path)


def test_ve_bieu_do_thieu_cot_bat_buoc(
    df_mau_bieu_do: pd.DataFrame,
    tmp_path: Path,
) -> None:
    """Kiem tra phat ThieuCotError khi thieu mot cot bat buoc."""
    df_thieu = df_mau_bieu_do.drop(columns=["doanh_thu_thuc"])
    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_thieu, tmp_path)


def test_ve_bieu_do_cot_toan_gia_tri_thieu(
    df_mau_bieu_do: pd.DataFrame,
    tmp_path: Path,
) -> None:
    """Kiem tra phat CotToanThieuError khi cot gia tri chi toan NaN."""
    df_nan = df_mau_bieu_do.copy()
    df_nan["doanh_thu_thuc"] = np.nan
    with pytest.raises(CotToanThieuError):
        ve_bieu_do(df_nan, tmp_path)


def test_ve_bieu_do_cot_thoi_gian_sai_dinh_dang(
    df_mau_bieu_do: pd.DataFrame,
    tmp_path: Path,
) -> None:
    """Kiem tra phat CotToanThieuError khi cot ngay gio khong parse duoc."""
    df_sai_ngay = df_mau_bieu_do.copy()
    df_sai_ngay["ngay_dat_hang"] = "khong-hop-le"
    with pytest.raises(CotToanThieuError):
        ve_bieu_do(df_sai_ngay, tmp_path)


def test_bieu_do_phan_bo_che_do_histogram(
    df_mau_bieu_do: pd.DataFrame,
    tmp_path: Path,
) -> None:
    """Kiem tra BieuDoPhanBo ve histogram khi khong truyen cot nhom."""
    bieu_do = BieuDoPhanBo(
        cot_gia_tri="doanh_thu_thuc",
        tieu_de="Phan bo doanh thu mau",
        nhan_truc_x="Doanh thu (USD)",
        nhan_truc_y="Tan suat (don)",
        ten_tep="h_hist_sales",
        cot_nhom=None,
        so_khoang=5,
        moc_tham_chieu=None,
    )
    tep = bieu_do.ve(df_mau_bieu_do, tmp_path)

    assert tep.exists()
    assert tep.name == "h_hist_sales.png"
    assert tep.stat().st_size > 0


def test_bieu_do_tuong_quan_truong_hop_thuong(
    df_mau_bieu_do: pd.DataFrame,
    tmp_path: Path,
) -> None:
    """Kiem tra BieuDoTuongQuan ve bieu do phan tan va xuat PNG hop le."""
    bieu_do = BieuDoTuongQuan(
        cot_x="tong_luot_xem_sp",
        cot_y="doanh_thu_thuc",
        cot_nhom="ten_danh_muc",
        tieu_de="Tuong quan luot xem va doanh thu",
        nhan_truc_x="Tong luot xem (nghin luot)",
        nhan_truc_y="Doanh thu (trieu USD)",
        ten_tep="h_tuong_quan_mau",
        cot_trung_gian="ten_san_pham",
        cot_loc_co_log="co_du_lieu_nhat_ky",
        he_so_chia_x=1e3,
        he_so_chia_y=1e6,
    )
    tep = bieu_do.ve(df_mau_bieu_do, tmp_path)

    assert tep.exists()
    assert tep.name == "h_tuong_quan_mau.png"
    assert tep.stat().st_size > 0


def test_bieu_do_co_so_dpi_khong_hop_le() -> None:
    """Kiem tra phat LoiCauHinhBieuDoError khi dpi nho hon 150."""
    with pytest.raises(LoiCauHinhBieuDoError):
        BieuDoSoSanhNhom(
            cot_nhom="phan_khuc_khach_hang",
            cot_gia_tri="doanh_thu_thuc",
            tieu_de="Test DPI thap",
            nhan_truc_x="Phan khuc",
            nhan_truc_y="Doanh thu",
            ten_tep="test.png",
            dpi=100,
        )


def test_bo_ve_bieu_do_quan_he_chua_va_dac_biet() -> None:
    """Kiem tra BoVeBieuDo ho tro len, getitem, repr, eq va chan danh sach rong."""
    bo_ve_1 = BoVeBieuDo.mac_dinh()
    bo_ve_2 = BoVeBieuDo.mac_dinh()

    assert len(bo_ve_1) == 5
    assert bo_ve_1[0] == bo_ve_2[0]
    assert "BoVeBieuDo" in repr(bo_ve_1)

    with pytest.raises(LoiCauHinhBieuDoError):
        BoVeBieuDo([])
