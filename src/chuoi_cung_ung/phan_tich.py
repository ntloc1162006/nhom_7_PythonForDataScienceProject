"""Cac lop tong hop so lieu, thong ke mo ta va giai dap cau hoi nghiep vu DataCo."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chuoi_cung_ung.cau_hinh import CauHinh, LoiCauHinh
from chuoi_cung_ung.lop_co_so import (
    BangRongError,
    LoiDuAn,
    NguonLoiError,
    ThieuCotError,
)

nhat_ky = logging.getLogger(__name__)

# Ten cot chuan mac dinh sau buoc lam sach va hop nhat hai nguon
COT_MAC_DINH: dict[str, str] = {
    "ma_dong_don_hang": "ma_dong_don_hang",
    "ma_don_hang": "ma_don_hang",
    "ma_khach_hang": "ma_khach_hang",
    "ngay_dat_hang": "ngay_dat_hang",
    "ngay_giao_hang": "ngay_giao_hang",
    "phan_khuc_khach_hang": "phan_khuc_khach_hang",
    "thi_truong": "thi_truong",
    "khu_vuc_dat_hang": "khu_vuc_dat_hang",
    "quoc_gia_dat_hang": "quoc_gia_dat_hang",
    "tinh_bang_dat_hang": "tinh_bang_dat_hang",
    "thanh_pho_dat_hang": "thanh_pho_dat_hang",
    "quoc_gia_khach_hang": "quoc_gia_khach_hang",
    "tinh_bang_khach_hang": "tinh_bang_khach_hang",
    "thanh_pho_khach_hang": "thanh_pho_khach_hang",
    "ma_bo_phan": "ma_bo_phan",
    "ten_bo_phan": "ten_bo_phan",
    "ma_danh_muc": "ma_danh_muc",
    "ten_danh_muc": "ten_danh_muc",
    "ma_san_pham": "ma_san_pham",
    "ten_san_pham": "ten_san_pham",
    "phuong_thuc_thanh_toan": "phuong_thuc_thanh_toan",
    "don_gia_san_pham": "don_gia_san_pham",
    "so_luong_dat": "so_luong_dat",
    "doanh_thu_gop": "doanh_thu_gop",
    "tien_chiet_khau": "tien_chiet_khau",
    "ty_le_chiet_khau": "ty_le_chiet_khau",
    "doanh_thu_thuc": "doanh_thu_thuc",
    "loi_nhuan_dong_don": "loi_nhuan_dong_don",
    "ty_suat_loi_nhuan": "ty_suat_loi_nhuan",
    "trang_thai_don_hang": "trang_thai_don_hang",
    "hinh_thuc_giao_hang": "hinh_thuc_giao_hang",
    "so_ngay_giao_thuc_te": "so_ngay_giao_thuc_te",
    "so_ngay_giao_du_kien": "so_ngay_giao_du_kien",
    "trang_thai_giao_hang": "trang_thai_giao_hang",
    "nguy_co_giao_tre": "nguy_co_giao_tre",
    "tong_luot_xem_sp": "tong_luot_xem_sp",
    "tong_luot_them_gio_sp": "tong_luot_them_gio_sp",
    "so_ngay_truy_cap_sp": "so_ngay_truy_cap_sp",
    "co_du_lieu_nhat_ky": "co_du_lieu_nhat_ky",
}


def doc_cau_hinh_tam(duong_dan: str | Path) -> dict[str, Any]:
    """Doc tep cau hinh YAML va tra ve tu dien cau hinh du an.

    Tham so:
        duong_dan: duong dan toi tep cau hinh YAML.

    Tra ve:
        Tu dien cau hinh du an da duoc doc.

    Ngoai le:
        NguonLoiError: khi tep cau hinh khong ton tai hoac khong doc duoc.
        LoiDuAn: khi cau hinh khong hop le.
    """
    tep = Path(duong_dan)
    if not tep.exists() or not tep.is_file():
        raise NguonLoiError(f"Khong tim thay tep cau hinh: {tep}")
    try:
        cau_hinh = CauHinh.tu_tep_yaml(tep)
        if hasattr(cau_hinh, "du_lieu") and isinstance(cau_hinh.du_lieu, dict):
            du_lieu = dict(cau_hinh.du_lieu)
        elif hasattr(cau_hinh, "cau_hinh") and isinstance(cau_hinh.cau_hinh, dict):
            du_lieu = dict(cau_hinh.cau_hinh)
        elif isinstance(cau_hinh, dict):
            du_lieu = dict(cau_hinh)
        else:
            import yaml

            with tep.open(mode="r", encoding="utf-8") as f:
                du_lieu = yaml.safe_load(f)
    except LoiCauHinh as exc:
        raise LoiDuAn(str(exc)) from exc
    except Exception as exc:
        raise NguonLoiError(f"Khong doc duoc cau hinh tu {tep}: {exc}") from exc

    if not isinstance(du_lieu, dict):
        raise LoiDuAn("Cau hinh du an phai la mot tu dien (dict).")
    return du_lieu


def _kiem_tra_bang_va_cot(df: pd.DataFrame, cac_cot: list[str]) -> None:
    """Kiem tra bang khong rong va co du cac cot bat buoc.

    Tham so:
        df: bang du lieu can kiem tra.
        cac_cot: danh sach ten cot bat buoc phai co trong `df`.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        BangRongError: khi `df` la None hoac khong co dong nao.
        ThieuCotError: khi con it nhat mot cot trong `cac_cot` khong co trong `df`.
    """
    if df is None or df.empty:
        raise BangRongError("Bang du lieu truyen vao khau phan tich dang rong.")
    cot_thieu = [c for c in cac_cot if c not in df.columns]
    if cot_thieu:
        raise ThieuCotError(cot_thieu)


def _chuyen_so_an_toan(series: pd.Series) -> pd.Series:
    """Chuyen chuoi so sang so thuc an toan, giu NA neu khong hop le.

    Tham so:
        series: chuoi du lieu dau vao can ep kieu so.

    Tra ve:
        Series dang so, cac gia tri khong ep duoc chuyen thanh NaN/NA.

    Ngoai le:
        Khong phat sinh ngoai le khi ep kieu.
    """
    return pd.to_numeric(series, errors="coerce")


class BoTongHop:
    """Tong hop du lieu don hang va hanh vi truy cap san pham.

    Tham so:
        cau_hinh: tu dien cau hinh tuy chon, co the chua `cot_phan_tich`.

    Tra ve:
        Doi tuong tong hop du lieu theo ban do cot chuan.

    Ngoai le:
        Khong phat sinh ngoai le khi khoi tao.
    """

    def __init__(self, cau_hinh: dict[str, Any] | None = None) -> None:
        """Khoi tao BoTongHop voi cau hinh tuy chon.

        Tham so:
            cau_hinh: tu dien cau hinh tuy chon de ghi de ten cot mac dinh.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            Khong phat sinh ngoai le khi khoi tao.
        """
        self.cau_hinh = dict(cau_hinh) if cau_hinh else {}
        ghi_de = self.cau_hinh.get("cot_phan_tich")
        self._cot = dict(COT_MAC_DINH)
        if isinstance(ghi_de, dict):
            for k, v in ghi_de.items():
                if k in self._cot and isinstance(v, str) and v.strip():
                    self._cot[k] = v.strip()

    @property
    def cot(self) -> dict[str, str]:
        """Lay ban do ten cot chuan dang su dung.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien anh xa khoa chuan sang ten cot trong DataFrame.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return dict(self._cot)

    def tong_hop_tong_quan(self, df: pd.DataFrame) -> dict[str, Any]:
        """Tinh cac chi so tong quan ve don hang, doanh thu, loi nhuan va giao hang.

        Tham so:
            df: bang du lieu da lam sach.

        Tra ve:
            Tu dien chua cac chi so tong quan va ty le giao tre.

        Ngoai le:
            BangRongError: khi `df` rong.
            ThieuCotError: khi `df` thieu cac cot bat buoc.
        """
        can_co = [
            self._cot["ma_don_hang"],
            self._cot["ma_khach_hang"],
            self._cot["doanh_thu_thuc"],
            self._cot["loi_nhuan_dong_don"],
            self._cot["nguy_co_giao_tre"],
        ]
        _kiem_tra_bang_va_cot(df, can_co)

        doanh_thu = _chuyen_so_an_toan(df[self._cot["doanh_thu_thuc"]])
        loi_nhuan = _chuyen_so_an_toan(df[self._cot["loi_nhuan_dong_don"]])
        nguy_co_tre = _chuyen_so_an_toan(df[self._cot["nguy_co_giao_tre"]])

        tong_doanh_thu = float(doanh_thu.sum(skipna=True))
        tong_loi_nhuan = float(loi_nhuan.sum(skipna=True))
        ty_le_tre = (
            float((nguy_co_tre > 0).mean() * 100.0) if len(nguy_co_tre) > 0 else 0.0
        )

        ket_qua: dict[str, Any] = {
            "so_dong_phan_tich": int(len(df)),
            "so_don_hang_duy_nhat": int(df[self._cot["ma_don_hang"]].nunique(dropna=True)),
            "so_khach_hang_duy_nhat": int(df[self._cot["ma_khach_hang"]].nunique(dropna=True)),
            "tong_doanh_thu_thuc": round(tong_doanh_thu, 2),
            "tong_loi_nhuan_dong_don": round(tong_loi_nhuan, 2),
            "bien_loi_nhuan_pct": (
                round((tong_loi_nhuan / tong_doanh_thu) * 100.0, 2)
                if tong_doanh_thu != 0
                else 0.0
            ),
            "ty_le_giao_tre_pct": round(ty_le_tre, 2),
        }

        if self._cot["so_ngay_giao_thuc_te"] in df.columns:
            ngay_thuc = _chuyen_so_an_toan(df[self._cot["so_ngay_giao_thuc_te"]])
            ket_qua["so_ngay_giao_thuc_te_tb"] = (
                round(float(ngay_thuc.mean(skipna=True)), 2)
                if ngay_thuc.notna().any()
                else None
            )
        if self._cot["so_ngay_giao_du_kien"] in df.columns:
            ngay_du_kien = _chuyen_so_an_toan(df[self._cot["so_ngay_giao_du_kien"]])
            ket_qua["so_ngay_giao_du_kien_tb"] = (
                round(float(ngay_du_kien.mean(skipna=True)), 2)
                if ngay_du_kien.notna().any()
                else None
            )
        return ket_qua

    def bang_theo_danh_muc(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tong hop doanh thu, loi nhuan, so luong ban va ty le giao tre theo danh muc.

        Tham so:
            df: bang du lieu da lam sach.

        Tra ve:
            Bang moi, moi dong la mot danh muc, kem cac cot thong ke mo ta.

        Ngoai le:
            BangRongError: khi `df` rong.
            ThieuCotError: khi `df` thieu cac cot bat buoc.
        """
        can_co = [
            self._cot["ten_danh_muc"],
            self._cot["ma_don_hang"],
            self._cot["so_luong_dat"],
            self._cot["doanh_thu_thuc"],
            self._cot["loi_nhuan_dong_don"],
            self._cot["nguy_co_giao_tre"],
        ]
        _kiem_tra_bang_va_cot(df, can_co)

        lam_viec = df.copy()
        lam_viec["_so_luong"] = _chuyen_so_an_toan(lam_viec[self._cot["so_luong_dat"]])
        lam_viec["_doanh_thu"] = _chuyen_so_an_toan(lam_viec[self._cot["doanh_thu_thuc"]])
        lam_viec["_loi_nhuan"] = _chuyen_so_an_toan(lam_viec[self._cot["loi_nhuan_dong_don"]])
        lam_viec["_giao_tre"] = (
            _chuyen_so_an_toan(lam_viec[self._cot["nguy_co_giao_tre"]]) > 0
        ).astype(float)

        bang = (
            lam_viec.groupby(self._cot["ten_danh_muc"], dropna=False, as_index=False)
            .agg(
                so_dong=("_doanh_thu", "count"),
                so_don_hang=(self._cot["ma_don_hang"], "nunique"),
                tong_so_luong=("_so_luong", "sum"),
                tong_doanh_thu=("_doanh_thu", "sum"),
                tong_loi_nhuan=("_loi_nhuan", "sum"),
                ty_le_giao_tre_pct=("_giao_tre", lambda s: round(float(s.mean() * 100.0), 2)),
            )
            .sort_values("tong_doanh_thu", ascending=False)
            .reset_index(drop=True)
        )
        return bang

    def bang_theo_hinh_thuc_giao(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tong hop hieu qua giao hang va loi nhuan theo hinh thuc van chuyen.

        Tham so:
            df: bang du lieu da lam sach.

        Tra ve:
            Bang moi, moi dong la mot hinh thuc giao, kem cac cot thong ke mo ta.

        Ngoai le:
            BangRongError: khi `df` rong.
            ThieuCotError: khi `df` thieu cac cot bat buoc.
        """
        can_co = [
            self._cot["hinh_thuc_giao_hang"],
            self._cot["ma_don_hang"],
            self._cot["doanh_thu_thuc"],
            self._cot["loi_nhuan_dong_don"],
            self._cot["nguy_co_giao_tre"],
        ]
        _kiem_tra_bang_va_cot(df, can_co)

        lam_viec = df.copy()
        lam_viec["_doanh_thu"] = _chuyen_so_an_toan(lam_viec[self._cot["doanh_thu_thuc"]])
        lam_viec["_loi_nhuan"] = _chuyen_so_an_toan(lam_viec[self._cot["loi_nhuan_dong_don"]])
        lam_viec["_giao_tre"] = (
            _chuyen_so_an_toan(lam_viec[self._cot["nguy_co_giao_tre"]]) > 0
        ).astype(float)

        agg_dict: dict[str, Any] = {
            "so_dong": ("_doanh_thu", "count"),
            "so_don_hang": (self._cot["ma_don_hang"], "nunique"),
            "tong_doanh_thu": ("_doanh_thu", "sum"),
            "tong_loi_nhuan": ("_loi_nhuan", "sum"),
            "ty_le_giao_tre_pct": (
                "_giao_tre",
                lambda s: round(float(s.mean() * 100.0), 2),
            ),
        }
        if self._cot["so_ngay_giao_thuc_te"] in lam_viec.columns:
            lam_viec["_ngay_thuc"] = _chuyen_so_an_toan(
                lam_viec[self._cot["so_ngay_giao_thuc_te"]]
            )
            agg_dict["ngay_giao_thuc_te_tb"] = ("_ngay_thuc", "mean")
        if self._cot["so_ngay_giao_du_kien"] in lam_viec.columns:
            lam_viec["_ngay_du_kien"] = _chuyen_so_an_toan(
                lam_viec[self._cot["so_ngay_giao_du_kien"]]
            )
            agg_dict["ngay_giao_du_kien_tb"] = ("_ngay_du_kien", "mean")

        bang = (
            lam_viec.groupby(
                self._cot["hinh_thuc_giao_hang"], dropna=False, as_index=False
            )
            .agg(**agg_dict)
            .sort_values("so_dong", ascending=False)
            .reset_index(drop=True)
        )
        return bang

    def bang_san_pham_va_web(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gop cap san pham va doi chieu doanh so voi hanh vi truy cap web.

        Tham so:
            df: bang du lieu da lam sach.

        Tra ve:
            Bang moi, moi dong la mot san pham, kem chi so log va chuyen doi.

        Ngoai le:
            BangRongError: khi `df` rong.
            ThieuCotError: khi `df` thieu cac cot bat buoc.
        """
        can_co = [
            self._cot["ma_san_pham"],
            self._cot["ten_san_pham"],
            self._cot["so_luong_dat"],
            self._cot["doanh_thu_thuc"],
            self._cot["loi_nhuan_dong_don"],
            self._cot["tong_luot_xem_sp"],
            self._cot["tong_luot_them_gio_sp"],
            self._cot["so_ngay_truy_cap_sp"],
        ]
        _kiem_tra_bang_va_cot(df, can_co)

        lam_viec = df.copy()
        lam_viec["_so_luong"] = _chuyen_so_an_toan(lam_viec[self._cot["so_luong_dat"]])
        lam_viec["_doanh_thu"] = _chuyen_so_an_toan(lam_viec[self._cot["doanh_thu_thuc"]])
        lam_viec["_loi_nhuan"] = _chuyen_so_an_toan(lam_viec[self._cot["loi_nhuan_dong_don"]])
        lam_viec["_xem"] = _chuyen_so_an_toan(lam_viec[self._cot["tong_luot_xem_sp"]])
        lam_viec["_them_gio"] = _chuyen_so_an_toan(
            lam_viec[self._cot["tong_luot_them_gio_sp"]]
        )
        lam_viec["_so_ngay_log"] = _chuyen_so_an_toan(
            lam_viec[self._cot["so_ngay_truy_cap_sp"]]
        )

        bang = (
            lam_viec.groupby(
                [self._cot["ma_san_pham"], self._cot["ten_san_pham"]],
                dropna=False,
                as_index=False,
            )
            .agg(
                tong_so_luong=("_so_luong", "sum"),
                tong_doanh_thu=("_doanh_thu", "sum"),
                tong_loi_nhuan=("_loi_nhuan", "sum"),
                tong_luot_xem_sp=("_xem", "max"),
                tong_luot_them_gio_sp=("_them_gio", "max"),
                so_ngay_truy_cap_sp=("_so_ngay_log", "max"),
            )
            .sort_values("tong_doanh_thu", ascending=False)
            .reset_index(drop=True)
        )

        xem_an_toan = bang["tong_luot_xem_sp"].replace(0, np.nan)
        bang["ty_le_them_gio_tren_xem_pct"] = (
            (bang["tong_luot_them_gio_sp"] / xem_an_toan) * 100.0
        ).round(2).fillna(0.0)
        bang["doanh_thu_tren_luot_xem"] = (
            (bang["tong_doanh_thu"] / xem_an_toan).round(2).fillna(0.0)
        )
        return bang


class ChiSoThongKe:
    """Tinh cac chi so thong ke mo ta va tuong quan phuc vu tra loi cau hoi.

    Tham so:
        bo_tong_hop: doi tuong BoTongHop tuy chon.
        cau_hinh: tu dien cau hinh tuy chon.

    Tra ve:
        Doi tuong tinh chi so thong ke.

    Ngoai le:
        Khong phat sinh ngoai le khi khoi tao.
    """

    def __init__(
        self,
        bo_tong_hop: BoTongHop | None = None,
        cau_hinh: dict[str, Any] | None = None,
    ) -> None:
        """Khoi tao ChiSoThongKe voi BoTongHop va cau hinh tuy chon.

        Tham so:
            bo_tong_hop: thuc the BoTongHop dung de tong hop du lieu.
            cau_hinh: tu dien cau hinh du phong neu chua truyen `bo_tong_hop`.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            Khong phat sinh ngoai le khi khoi tao.
        """
        self.bo_tong_hop = bo_tong_hop or BoTongHop(cau_hinh)
        self.cau_hinh = dict(cau_hinh) if cau_hinh else dict(self.bo_tong_hop.cau_hinh)

    def tinh_chi_so(self, df: pd.DataFrame) -> dict[str, Any]:
        """Tra ve tap chi so thong ke chinh tu bang da lam sach.

        Tham so:
            df: bang du lieu da lam sach.

        Tra ve:
            Tu dien gom chi so tong quan, luot truy cap va he so tuong quan.

        Ngoai le:
            BangRongError: khi `df` rong.
            ThieuCotError: khi `df` thieu cac cot bat buoc.
        """
        tong_quan = self.bo_tong_hop.tong_hop_tong_quan(df)
        bang_sp = self.bo_tong_hop.bang_san_pham_va_web(df)

        xem = bang_sp["tong_luot_xem_sp"].to_numpy(dtype=float)
        doanh_thu = bang_sp["tong_doanh_thu"].to_numpy(dtype=float)

        tuong_quan_xem_doanh_thu: float | None = None
        if len(bang_sp) >= 2 and np.std(xem) > 0 and np.std(doanh_thu) > 0:
            he_so = float(np.corrcoef(xem, doanh_thu)[0, 1])
            if np.isfinite(he_so):
                tuong_quan_xem_doanh_thu = round(he_so, 4)

        return {
            **tong_quan,
            "so_san_pham_duy_nhat": int(len(bang_sp)),
            "tong_luot_xem_cac_sp": int(bang_sp["tong_luot_xem_sp"].sum()),
            "tong_luot_them_gio_cac_sp": int(bang_sp["tong_luot_them_gio_sp"].sum()),
            "tuong_quan_xem_doanh_thu_sp": tuong_quan_xem_doanh_thu,
        }


class TraLoiCauHoi:
    """Tong hop ket qua va sinh cac bang chi tiet cho giai doan phan tich.

    Tham so:
        bo_tong_hop: doi tuong BoTongHop tuy chon.
        chi_so_thong_ke: doi tuong ChiSoThongKe tuy chon.
        cau_hinh: tu dien cau hinh tuy chon.

    Tra ve:
        Doi tuong giai dap cau hoi nghiep vu.

    Ngoai le:
        Khong phat sinh ngoai le khi khoi tao.
    """

    def __init__(
        self,
        bo_tong_hop: BoTongHop | None = None,
        chi_so_thong_ke: ChiSoThongKe | None = None,
        cau_hinh: dict[str, Any] | None = None,
    ) -> None:
        """Khoi tao TraLoiCauHoi voi cac thanh phan tong hop va thong ke.

        Tham so:
            bo_tong_hop: thuc the BoTongHop dung de tao bang chi tiet.
            chi_so_thong_ke: thuc the ChiSoThongKe dung de tinh chi so.
            cau_hinh: tu dien cau hinh tuy chon.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            Khong phat sinh ngoai le khi khoi tao.
        """
        self.bo_tong_hop = bo_tong_hop or BoTongHop(cau_hinh)
        self.chi_so_thong_ke = chi_so_thong_ke or ChiSoThongKe(
            bo_tong_hop=self.bo_tong_hop, cau_hinh=cau_hinh
        )
        self.cau_hinh = dict(cau_hinh) if cau_hinh else dict(self.bo_tong_hop.cau_hinh)
        self.ket_qua: dict[str, Any] = {}
        self.bang_chi_tiet: dict[str, pd.DataFrame] = {}

    def giai_dap(self, df: pd.DataFrame) -> dict[str, Any]:
        """Tinh toan toan bo chi so va bang chi tiet tu bang du lieu da lam sach.

        Tham so:
            df: bang du lieu da lam sach.

        Tra ve:
            Tu dien ket qua tong hop va cac nhan nhom noi bat.

        Ngoai le:
            BangRongError: khi `df` rong.
            ThieuCotError: khi `df` thieu cac cot bat buoc.
        """
        chi_so = self.chi_so_thong_ke.tinh_chi_so(df)
        bang_danh_muc = self.bo_tong_hop.bang_theo_danh_muc(df)
        bang_giao_hang = self.bo_tong_hop.bang_theo_hinh_thuc_giao(df)
        bang_san_pham = self.bo_tong_hop.bang_san_pham_va_web(df)

        danh_muc_top = (
            str(bang_danh_muc.iloc[0][self.bo_tong_hop.cot["ten_danh_muc"]])
            if not bang_danh_muc.empty
            else None
        )
        hinh_thuc_tre_nhat: str | None = None
        if not bang_giao_hang.empty:
            dong_tre_nhat = bang_giao_hang.sort_values(
                "ty_le_giao_tre_pct", ascending=False
            ).iloc[0]
            hinh_thuc_tre_nhat = str(
                dong_tre_nhat[self.bo_tong_hop.cot["hinh_thuc_giao_hang"]]
            )

        self.bang_chi_tiet = {
            "tong_hop_danh_muc": bang_danh_muc,
            "tong_hop_hinh_thuc_giao": bang_giao_hang,
            "tong_hop_san_pham_web": bang_san_pham,
        }
        self.ket_qua = {
            **chi_so,
            "danh_muc_doanh_thu_cao_nhat": danh_muc_top,
            "hinh_thuc_giao_tre_nhat": hinh_thuc_tre_nhat,
        }
        nhat_ky.info(
            "TraLoiCauHoi: hoan tat %d chi so va %d bang tong hop.",
            len(self.ket_qua),
            len(self.bang_chi_tiet),
        )
        return dict(self.ket_qua)
    
def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

    Ngoai le:
        LoiDuAn: Tham so `theo` phai la danh sach ten cot khong rong (list[str]).
    """
    if (
        not isinstance(theo, list)
        or not theo
        or not all(isinstance(c, str) and c.strip() for c in theo)
    ):
        raise LoiDuAn("Tham so `theo` phai la danh sach ten cot khong rong (list[str]).")

    cot_nhom = [c.strip() for c in theo]
    bo = BoTongHop()
    can_co = list(
        dict.fromkeys(
            cot_nhom
            + [
                bo.cot["ma_don_hang"],
                bo.cot["so_luong_dat"],
                bo.cot["doanh_thu_thuc"],
                bo.cot["loi_nhuan_dong_don"],
                bo.cot["nguy_co_giao_tre"],
            ]
        )
    )
    _kiem_tra_bang_va_cot(df, can_co)

    lam_viec = df.copy()
    lam_viec["_so_luong"] = _chuyen_so_an_toan(lam_viec[bo.cot["so_luong_dat"]])
    lam_viec["_doanh_thu"] = _chuyen_so_an_toan(lam_viec[bo.cot["doanh_thu_thuc"]])
    lam_viec["_loi_nhuan"] = _chuyen_so_an_toan(lam_viec[bo.cot["loi_nhuan_dong_don"]])
    lam_viec["_giao_tre"] = (
        _chuyen_so_an_toan(lam_viec[bo.cot["nguy_co_giao_tre"]]) > 0
    ).astype(float)

    bang = (
        lam_viec.groupby(cot_nhom, dropna=False, as_index=False)
        .agg(
            so_dong=("_doanh_thu", "count"),
            so_don_hang=(bo.cot["ma_don_hang"], "nunique"),
            tong_so_luong=("_so_luong", "sum"),
            tong_doanh_thu=("_doanh_thu", "sum"),
            tong_loi_nhuan=("_loi_nhuan", "sum"),
            ty_le_giao_tre_pct=(
                "_giao_tre",
                lambda s: round(float(s.mean() * 100.0), 2),
            ),
        )
        .sort_values("tong_doanh_thu", ascending=False)
        .reset_index(drop=True)
    )
    return bang


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cac cau hoi nghiep vu va tra ve tu dien chi so ket qua.

    Tham so:
        df: bang du lieu da lam sach.

    Tra ve:
        Tu dien chua cac chi so tong quan, thong ke va ket luan tu du lieu.

    Ngoai le:
        BangRongError: khi `df` rong.
        ThieuCotError: khi `df` thieu cac cot bat buoc.
    """
    bo_tong_hop = BoTongHop()
    chi_so_thong_ke = ChiSoThongKe(bo_tong_hop=bo_tong_hop)
    bo_tra_loi = TraLoiCauHoi(
        bo_tong_hop=bo_tong_hop,
        chi_so_thong_ke=chi_so_thong_ke,
    )
    return bo_tra_loi.giai_dap(df)