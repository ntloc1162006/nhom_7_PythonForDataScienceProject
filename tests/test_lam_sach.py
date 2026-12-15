"""Kiem thu khau lam sach, chuan hoa va hop nhat du lieu (Nhiem vu 2)."""

import logging
import sys
from pathlib import Path

import pandas as pd
import pytest

GOC_KHO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC_KHO / "src"))

from chuoi_cung_ung.cau_hinh import CauHinh, LoiCauHinh  # noqa: E402
from chuoi_cung_ung.lam_sach import (  # noqa: E402
    BoLamSach,
    ChuanHoaDanhMuc,
    CotToanThieuError,
    HopNhatNguon,
    LoaiBanGhiTrung,
    lam_sach,
    thong_ke_lam_sach,
)
from chuoi_cung_ung.lop_co_so import (  # noqa: E402
    BangRongError,
    LoiDuAn,
    ThieuCotError,
)

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"
TEP_DON_HANG_MAU = THU_MUC_MAU / "don_hang_mau.csv"
TEP_NHAT_KY_MAU = THU_MUC_MAU / "nhat_ky_mau.csv"
TEP_CAU_HINH = GOC_KHO / "cau_hinh.yaml"


def _doc_don_hang_mau() -> pd.DataFrame:
    """Đọc tệp mẫu đơn hàng cục bộ dưới 100 KB."""
    return pd.read_csv(TEP_DON_HANG_MAU, encoding="utf-8")


def _doc_nhat_ky_mau() -> pd.DataFrame:
    """Đọc tệp mẫu nhật ký truy cập cục bộ dưới 100 KB."""
    return pd.read_csv(TEP_NHAT_KY_MAU, encoding="utf-8")


def test_lam_sach_don_hang_mau_thuong() -> None:
    """Làm sạch bảng đơn hàng mẫu cho đúng 8 dòng × 35 cột và 0 giá trị thiếu."""
    df_tho = _doc_don_hang_mau()
    df_sach = lam_sach(df_tho)

    assert df_sach.shape == (8, 35)
    assert int(df_sach.isna().sum().sum()) == 0
    assert pd.api.types.is_datetime64_any_dtype(df_sach["ngay_dat_hang"])
    assert pd.api.types.is_datetime64_any_dtype(df_sach["ngay_giao_hang"])
    for cot_pii in ("Customer Fname", "Customer Email", "Customer Password", "Order Zipcode"):
        assert cot_pii not in df_sach.columns


def test_lam_sach_khong_sua_df_dau_vao() -> None:
    """Hàm lam_sach không được làm biến đổi DataFrame truyền vào."""
    df_tho = _doc_don_hang_mau()
    ban_chup = df_tho.copy(deep=True)

    _ = lam_sach(df_tho)
    pd.testing.assert_frame_equal(df_tho, ban_chup)


def test_lam_sach_goi_hai_lan_bang_nhau() -> None:
    """Gọi lam_sach(df) hai lần trên cùng một df cho hai kết quả bằng nhau."""
    df_tho = _doc_don_hang_mau()
    kq_1 = lam_sach(df_tho)
    kq_2 = lam_sach(df_tho)

    pd.testing.assert_frame_equal(kq_1, kq_2)


def test_lam_sach_bang_rong() -> None:
    """Ca biên 1: bảng rỗng phải phát sinh BangRongError."""
    bang_rong = pd.DataFrame()
    with pytest.raises(BangRongError):
        lam_sach(bang_rong)


def test_lam_sach_thieu_cot_bat_buoc() -> None:
    """Ca biên 2: thiếu cột bắt buộc (kể cả thiếu ip ở nhật ký thô) phát sinh ThieuCotError."""
    df_thieu_dh = _doc_don_hang_mau().drop(columns=["Order Item Total"])
    with pytest.raises(ThieuCotError) as loi_dh:
        lam_sach(df_thieu_dh)
    assert loi_dh.value.cot_thieu == ["Order Item Total"]

    df_thieu_ip = _doc_nhat_ky_mau().drop(columns=["ip"])
    with pytest.raises(ThieuCotError) as loi_nk:
        lam_sach(df_thieu_ip)
    assert loi_nk.value.cot_thieu == ["ip"]


def test_lam_sach_cot_toan_thieu() -> None:
    """Ca biên 3: bất kỳ cột giữ lại nào (kể cả giu_thieu) toàn thiếu phải báo CotToanThieuError."""
    df_toan_thieu = _doc_don_hang_mau()
    df_toan_thieu["Sales"] = pd.NA
    with pytest.raises(CotToanThieuError):
        lam_sach(df_toan_thieu)

    df_giu_thieu_toan_na = _doc_don_hang_mau()
    df_giu_thieu_toan_na["shipping date (DateOrders)"] = pd.NA
    with pytest.raises(CotToanThieuError):
        lam_sach(df_giu_thieu_toan_na)


def test_lam_sach_quy_tac_chuan_hoa_danh_muc() -> None:
    """Kiểm chứng đủ 5 quy tắc chuẩn hoá danh mục và giữ nguyên đơn bị huỷ."""
    df_sach = lam_sach(_doc_don_hang_mau()).set_index("ma_dong_don_hang")

    assert df_sach.loc[102, "ten_san_pham"] == "Field & Stream Gun Safe"
    assert df_sach.loc[102, "ten_danh_muc"] == "Hunting & Shooting"
    assert df_sach.loc[102, "ten_bo_phan"] == "Fan Shop"
    assert df_sach.loc[102, "khu_vuc_dat_hang"] == "Central America"
    assert df_sach.loc[102, "quoc_gia_khach_hang"] == "Estados Unidos"

    assert df_sach.loc[103, "tinh_bang_khach_hang"] == "CA"
    assert df_sach.loc[103, "thanh_pho_khach_hang"] == "Khong xac dinh"

    assert df_sach.loc[104, "tinh_bang_dat_hang"] == "Thủ Đô Hà Nội"
    assert df_sach.loc[104, "thanh_pho_dat_hang"] == "Kahramanmaraş"
    assert df_sach.loc[107, "tinh_bang_dat_hang"] == "Tỉnh Cần Thơ"
    assert df_sach.loc[107, "trang_thai_don_hang"] == "CANCELED"

    assert df_sach.loc[105, "ten_danh_muc"] == "Electronics (Footwear)"
    assert df_sach.loc[106, "ten_danh_muc"] == "Electronics (Outdoors)"
    assert df_sach.loc[108, "thanh_pho_dat_hang"] == "Khong xac dinh"


def test_lam_sach_xu_ly_thieu_ba_nhom_cot(caplog: pytest.LogCaptureFixture) -> None:
    """Kiểm chứng chính sách 3 nhóm thiếu và cảnh báo khi gặp ngày sai định dạng."""
    df_moi = _doc_don_hang_mau()
    # Nhom 1 (bat buoc): thieu Order Item Total o dong ID 101 -> loai dong 101
    df_moi.loc[df_moi["Order Item Id"] == 101, "Order Item Total"] = pd.NA
    # Nhom 2 (mo ta): chuoi toan khoang trang o Order City dong 105 -> dien Khong xac dinh
    df_moi.loc[df_moi["Order Item Id"] == 105, "Order City"] = "   "
    # Nhom 3 (khong bat buoc): ngay sai dinh dang va thieu so ngay giao dong 106 -> giu NaT / NA
    df_moi.loc[
        df_moi["Order Item Id"] == 106, "shipping date (DateOrders)"
    ] = "2018-99-99"
    df_moi.loc[df_moi["Order Item Id"] == 106, "Days for shipping (real)"] = pd.NA

    with caplog.at_level(logging.WARNING):
        df_sach = lam_sach(df_moi).set_index("ma_dong_don_hang")

    assert 101 not in df_sach.index
    assert len(df_sach) == 7
    assert df_sach.loc[105, "thanh_pho_dat_hang"] == "Khong xac dinh"
    assert pd.isna(df_sach.loc[106, "ngay_giao_hang"])
    assert pd.isna(df_sach.loc[106, "so_ngay_giao_thuc_te"])
    assert "sai dinh dang ngay" in caplog.text


def test_lam_sach_nhat_ky_giu_dong_khac_ip() -> None:
    """Nhật ký mẫu 15 dòng khử đúng 2 bản ghi trùng 8 cột, giữ dòng cùng phút khác IP."""
    df_nk_tho = _doc_nhat_ky_mau()
    df_nk_sach = lam_sach(df_nk_tho)

    assert df_nk_sach.shape == (13, 7)
    assert "ip" not in df_nk_sach.columns
    assert "duong_dan" in df_nk_sach.columns
    assert pd.api.types.is_datetime64_any_dtype(df_nk_sach["thoi_diem_truy_cap"])
    so_gun_safe = int((df_nk_sach["ten_san_pham"] == "Field & Stream Gun Safe").sum())
    assert so_gun_safe == 3


def test_thong_ke_lam_sach_bat_bien_tinh_tay() -> None:
    """Kiểm thử bất biến: so sánh thong_ke_lam_sach với đáp số tính tay trên tệp mẫu."""
    df_tho = _doc_don_hang_mau()
    df_sach = lam_sach(df_tho)
    tk = thong_ke_lam_sach(df_tho, df_sach)

    assert tk == {
        "gia_tri_thieu": 15,
        "ban_ghi_trung": 2,
        "kieu_sai": 16,
        "danh_muc_chuan_hoa": 13,
    }


def test_thong_ke_lam_sach_nhat_ky_bat_bien() -> None:
    """Kiểm thử bất biến trên tệp mẫu nhật ký truy cập."""
    df_nk_tho = _doc_nhat_ky_mau()
    df_nk_sach = lam_sach(df_nk_tho)
    tk = thong_ke_lam_sach(df_nk_tho, df_nk_sach)

    assert tk == {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 2,
        "kieu_sai": 13,
        "danh_muc_chuan_hoa": 13,
    }


def test_thong_ke_lam_sach_du_bon_khoa_int() -> None:
    """Hàm thong_ke_lam_sach trả về đúng 4 khoá quy định, mọi giá trị là int."""
    df_tho = _doc_don_hang_mau()
    tk = thong_ke_lam_sach(df_tho, lam_sach(df_tho))

    assert set(tk.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    for gia_tri in tk.values():
        assert type(gia_tri) is int


def test_thong_ke_lam_sach_dong_bi_loai_do_chuoi_loi() -> None:
    """Đọc từ 4 property bảo đảm đếm chính xác cả khi có dòng bị loại do chuỗi lỗi."""
    df_loi = _doc_don_hang_mau()
    df_loi["Order Item Total"] = df_loi["Order Item Total"].astype(str)
    df_loi.loc[df_loi["Order Item Id"] == 101, "Order Item Total"] = "abc"
    df_loi.loc[df_loi["Order Item Id"] == 108, "Product Name"] = "   "

    df_sach = lam_sach(df_loi)
    assert len(df_sach) == 6
    tk = thong_ke_lam_sach(df_loi, df_sach)
    assert tk == {
        "gia_tri_thieu": 17,
        "ban_ghi_trung": 2,
        "kieu_sai": 24,
        "danh_muc_chuan_hoa": 13,
    }

    # Truyền cùng một bảng chưa làm sạch phải cho 0 trên cả 4 chỉ số
    df_tho = _doc_don_hang_mau()
    assert thong_ke_lam_sach(df_tho, df_tho.copy()) == {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }


def test_lam_sach_hop_nhat_nguon_khong_nhan_dong() -> None:
    """Hợp nhất đơn hàng mẫu và nhật ký mẫu giữ đúng 8 dòng × 39 cột, khớp đáp án tay."""
    bo = BoLamSach.tu_cau_hinh(CauHinh.tu_tep_yaml(TEP_CAU_HINH))
    ket_qua = bo.xu_ly_va_hop_nhat(_doc_don_hang_mau(), _doc_nhat_ky_mau())

    assert ket_qua.shape == (8, 39)
    assert "duong_dan" not in ket_qua.columns

    kq = ket_qua.set_index("ma_dong_don_hang")
    # ID 101 & 108 khong co trong nhat ky
    assert bool(kq.loc[101, "co_du_lieu_nhat_ky"]) is False
    assert kq.loc[101, "tong_luot_xem_sp"] == 0
    assert bool(kq.loc[108, "co_du_lieu_nhat_ky"]) is False

    # ID 102 & 107: Field & Stream Gun Safe -> 2 xem (ke ca dong khac IP), 1 them gio, 2 ngay
    for ma in (102, 107):
        assert bool(kq.loc[ma, "co_du_lieu_nhat_ky"]) is True
        assert kq.loc[ma, "tong_luot_xem_sp"] == 2
        assert kq.loc[ma, "tong_luot_them_gio_sp"] == 1
        assert kq.loc[ma, "so_ngay_truy_cap_sp"] == 2

    # ID 103 & 104: Nike Men's Free 5.0 -> 2 xem, 1 them gio, 2 ngay
    for ma in (103, 104):
        assert kq.loc[ma, "tong_luot_xem_sp"] == 2
        assert kq.loc[ma, "tong_luot_them_gio_sp"] == 1
        assert kq.loc[ma, "so_ngay_truy_cap_sp"] == 2

    # ID 105: Under Armour -> 1 xem, 1 them gio, 2 ngay
    assert kq.loc[105, "tong_luot_xem_sp"] == 1
    assert kq.loc[105, "tong_luot_them_gio_sp"] == 1
    assert kq.loc[105, "so_ngay_truy_cap_sp"] == 2

    # ID 106: Titleist -> 2 xem cung ngay, 1 them gio ngay sau -> 2 ngay
    assert kq.loc[106, "tong_luot_xem_sp"] == 2
    assert kq.loc[106, "tong_luot_them_gio_sp"] == 1
    assert kq.loc[106, "so_ngay_truy_cap_sp"] == 2

    tk_hn = bo.hop_nhat_nguon.thong_ke_hop_nhat
    assert tk_hn["so_dong_trai"] == 8
    assert tk_hn["so_dong_ket_qua"] == 8
    assert tk_hn["so_dong_khop"] == 6
    assert tk_hn["so_dong_khong_khop"] == 2
    assert tk_hn["so_sp_khop"] == 4
    assert tk_hn["so_sp_chi_don_hang"] == 2
    assert tk_hn["so_sp_chi_nhat_ky"] == 1

    # Thong ke theo tung nguon khong bi ghi de sau xu_ly_va_hop_nhat
    assert bo.thong_ke_theo_nguon["don_hang"] == {
        "gia_tri_thieu": 15,
        "ban_ghi_trung": 2,
        "kieu_sai": 16,
        "danh_muc_chuan_hoa": 13,
    }
    assert bo.thong_ke_theo_nguon["nhat_ky"] == {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 2,
        "kieu_sai": 13,
        "danh_muc_chuan_hoa": 13,
    }
    assert thong_ke_lam_sach(_doc_don_hang_mau(), ket_qua) == (
        bo.thong_ke_theo_nguon["don_hang"]
    )


def test_lam_sach_bo_lam_sach_eq_va_repr() -> None:
    """Kiểm tra __eq__, __repr__, thong_ke_gan_nhat và @staticmethod chuan_hoa_chuoi."""
    ch = CauHinh.tu_tep_yaml(TEP_CAU_HINH)
    bo_1 = BoLamSach.tu_cau_hinh(ch)
    bo_2 = BoLamSach.tu_cau_hinh(ch)

    assert bo_1 == bo_2
    assert (bo_1 == "khong_phai_bo_lam_sach") is False
    chuoi_mo_ta = repr(bo_1)
    assert "don_hang=" in chuoi_mo_ta
    assert "nhat_ky=" in chuoi_mo_ta
    assert "HopNhatNguon" in chuoi_mo_ta
    assert "LoaiBanGhiTrung" in chuoi_mo_ta
    assert ChuanHoaDanhMuc.chuan_hoa_chuoi("  Central   America  ") == "Central America"

    _ = bo_1.lam_sach(_doc_don_hang_mau())
    assert bo_1.thong_ke_gan_nhat == {
        "gia_tri_thieu": 15,
        "ban_ghi_trung": 2,
        "kieu_sai": 16,
        "danh_muc_chuan_hoa": 13,
    }


def test_lam_sach_ep_kieu_int32_float32_ve_64bit() -> None:
    """Cột int32 và float32 đầu vào vẫn phải chuẩn hoá chính xác về int64 và float64."""
    df_32 = _doc_don_hang_mau()
    df_32["Order Item Quantity"] = df_32["Order Item Quantity"].astype("int32")
    df_32["Sales"] = df_32["Sales"].astype("float32")

    df_sach = lam_sach(df_32)
    assert str(df_sach["so_luong_dat"].dtype) == "int64"
    assert str(df_sach["doanh_thu_gop"].dtype) == "float64"


def test_thong_ke_lam_sach_bang_sau_khong_khop(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Bảng 'sau' sai lược đồ, số dòng hoặc giá trị phải báo lỗi; gọi hợp lệ không lặp nhật ký."""
    df_tho = _doc_don_hang_mau()
    df_sach = lam_sach(df_tho)

    with caplog.at_level(logging.INFO, logger="chuoi_cung_ung.lam_sach"):
        caplog.clear()
        _ = thong_ke_lam_sach(df_tho, df_sach)
    assert len(caplog.records) == 0

    with pytest.raises(BangRongError):
        thong_ke_lam_sach(df_tho, pd.DataFrame())

    with pytest.raises(ThieuCotError):
        thong_ke_lam_sach(df_tho, pd.DataFrame({"x": [1, 2, 3]}))

    with pytest.raises(LoiDuAn):
        thong_ke_lam_sach(df_tho, df_sach.iloc[:3].copy())

    df_sai_gia_tri = df_sach.copy()
    df_sai_gia_tri.loc[0, "doanh_thu_thuc"] = -999999.0
    with pytest.raises(LoiDuAn):
        thong_ke_lam_sach(df_tho, df_sai_gia_tri)


def test_lam_sach_ca_bien_lop_con() -> None:
    """Kiểm chứng nhánh báo lỗi biên của LoaiBanGhiTrung, HopNhatNguon và BoLamSach."""
    dh_tho = _doc_don_hang_mau()
    with pytest.raises(LoiCauHinh):
        LoaiBanGhiTrung([])
    with pytest.raises(ThieuCotError):
        LoaiBanGhiTrung(["cot_khong_ton_tai"]).xu_ly(dh_tho)

    ch = CauHinh.tu_tep_yaml(TEP_CAU_HINH)
    with pytest.raises(LoiCauHinh):
        HopNhatNguon({})
    with pytest.raises(LoiCauHinh):
        HopNhatNguon({"cot_khoa_don_hang": "ten_san_pham"})
    with pytest.raises(LoiCauHinh):
        BoLamSach({})
    with pytest.raises(LoiCauHinh):
        BoLamSach(ch.lay("lam_sach"), bo_don_hang={})

    bo = BoLamSach.tu_cau_hinh(ch)
    dh_sach = bo.lam_sach(dh_tho)
    nk_sach = bo.lam_sach(_doc_nhat_ky_mau())

    with pytest.raises(BangRongError):
        bo.hop_nhat_nguon.hop_nhat(pd.DataFrame(), nk_sach)
    with pytest.raises(BangRongError):
        bo.hop_nhat_nguon.hop_nhat(dh_sach, pd.DataFrame())

    with pytest.raises(ThieuCotError):
        bo.hop_nhat_nguon.hop_nhat(
            dh_sach.drop(columns=["ten_san_pham"]), nk_sach
        )
    with pytest.raises(ThieuCotError):
        bo.hop_nhat_nguon.hop_nhat(
            dh_sach, nk_sach.drop(columns=["duong_dan"])
        )

    da_hop_nhat = bo.hop_nhat_nguon.hop_nhat(dh_sach, nk_sach)
    with pytest.raises(LoiDuAn):
        bo.hop_nhat_nguon.hop_nhat(da_hop_nhat, nk_sach)


def test_lam_sach_ngay_khoang_trang_so_le_va_bang_so() -> None:
    """Kiểm chứng ngày có khoảng trắng, số lẻ ở cột nguyên và Customer State toàn số."""
    df_ngay_le = _doc_don_hang_mau()
    df_ngay_le.loc[
        df_ngay_le["Order Item Id"] == 102, "order date (DateOrders)"
    ] = "  10/15/2017 12:30  "
    df_ngay_le["Order Item Quantity"] = df_ngay_le[
        "Order Item Quantity"
    ].astype("float64")
    df_ngay_le.loc[df_ngay_le["Order Item Id"] == 101, "Order Item Quantity"] = 1.5
    df_ngay_le["Days for shipping (real)"] = df_ngay_le[
        "Days for shipping (real)"
    ].astype("float64")
    df_ngay_le.loc[
        df_ngay_le["Order Item Id"] == 106, "Days for shipping (real)"
    ] = 3.5

    kq = lam_sach(df_ngay_le).set_index("ma_dong_don_hang")
    assert 101 not in kq.index
    assert pd.notna(kq.loc[102, "ngay_dat_hang"])
    assert pd.isna(kq.loc[106, "so_ngay_giao_thuc_te"])
    assert str(kq["so_ngay_giao_thuc_te"].dtype) == "Int64"

    df_truot_so = _doc_don_hang_mau()
    df_truot_so = df_truot_so.loc[df_truot_so["Order Item Id"] == 103].copy()
    df_truot_so["Customer State"] = df_truot_so["Customer State"].astype("int64")
    kq_truot = lam_sach(df_truot_so)
    assert kq_truot.loc[0, "tinh_bang_khach_hang"] == "CA"
    assert kq_truot.loc[0, "thanh_pho_khach_hang"] == "Khong xac dinh"
