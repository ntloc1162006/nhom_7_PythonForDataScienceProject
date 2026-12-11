from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import yaml

try:
    from chuoi_cung_ung.lop_co_so import LoiDuLieuRong, LoiPhanTich
except ImportError:

    class LoiPhanTich(Exception):
        """Ngoai le phat sinh trong qua trinh tong hop va phan tich du lieu."""

    class LoiDuLieuRong(LoiPhanTich):
        """Ngoai le khi bang du lieu dau vao rong."""


CAU_HINH_MAC_DINH: dict[str, object] = {
    "nhom": "07",
    "seed": 42,
    "khung_log_web": {
        "tu_ngay": "2017-09-01",
        "den_ngay": "2018-01-31",
    },
    "cot_du_lieu": {
        "ma_dong": "ma_dong_don_hang",
        "ma_don": "ma_don_hang",
        "ma_khach_hang": "ma_khach_hang",
        "ngay_dat": "ngay_dat_hang",
        "ngay_giao": "ngay_giao_hang",
        "phan_khuc": "phan_khuc_khach_hang",
        "thi_truong": "thi_truong",
        "khu_vuc": "khu_vuc_dat_hang",
        "quoc_gia_don": "quoc_gia_dat_hang",
        "tinh_bang_don": "tinh_bang_dat_hang",
        "thanh_pho_don": "thanh_pho_dat_hang",
        "quoc_gia_khach": "quoc_gia_khach_hang",
        "tinh_bang_khach": "tinh_bang_khach_hang",
        "thanh_pho_khach": "thanh_pho_khach_hang",
        "ma_bo_phan": "ma_bo_phan",
        "bo_phan": "ten_bo_phan",
        "ma_danh_muc": "ma_danh_muc",
        "danh_muc": "ten_danh_muc",
        "ma_san_pham": "ma_san_pham",
        "san_pham": "ten_san_pham",
        "thanh_toan": "phuong_thuc_thanh_toan",
        "don_gia": "don_gia_san_pham",
        "so_luong": "so_luong_dat",
        "doanh_thu_gop": "doanh_thu_gop",
        "tien_chiet_khau": "tien_chiet_khau",
        "chiet_khau": "ty_le_chiet_khau",
        "doanh_so": "doanh_thu_thuc",
        "loi_nhuan": "loi_nhuan_dong_don",
        "ty_suat_loi_nhuan": "ty_suat_loi_nhuan",
        "trang_thai_don": "trang_thai_don_hang",
        "hinh_thuc_van_chuyen": "hinh_thuc_giao_hang",
        "ngay_giao_thuc_te": "so_ngay_giao_thuc_te",
        "ngay_giao_du_kien": "so_ngay_giao_du_kien",
        "trang_thai_giao": "trang_thai_giao_hang",
        "giao_tre": "nguy_co_giao_tre",
        "luot_xem_sp": "tong_luot_xem_sp",
        "luot_them_gio_sp": "tong_luot_them_gio_sp",
        "so_ngay_truy_cap_sp": "so_ngay_truy_cap_sp",
        "co_du_lieu_log": "co_du_lieu_log",
    },
}


def doc_cau_hinh_tam(duong_dan: str | Path = "cau_hinh.yaml") -> dict[str, object]:
    """Doc tep cau hinh YAML, neu chua ton tai thi dung cau hinh mac dinh."""
    tep = Path(duong_dan)
    if not tep.exists():
        return dict(CAU_HINH_MAC_DINH)

    with tep.open(mode="r", encoding="utf-8") as f:
        du_lieu = yaml.safe_load(f)

    if du_lieu is None:
        return dict(CAU_HINH_MAC_DINH)
    if not isinstance(du_lieu, dict):
        raise LoiPhanTich(f"Noi dung {tep} phai la tu dien YAML hop le.")

    ket_qua = dict(CAU_HINH_MAC_DINH)
    ket_qua.update(du_lieu)
    if isinstance(du_lieu.get("cot_du_lieu"), dict):
        cot_mac_dinh = dict(CAU_HINH_MAC_DINH["cot_du_lieu"])  # type: ignore[arg-type]
        cot_mac_dinh.update(du_lieu["cot_du_lieu"])
        ket_qua["cot_du_lieu"] = cot_mac_dinh
    return ket_qua


class BoTongHopDuLieu:
    """Thuc hien gom nhom, lap bang cheo va tinh chi so tang truong theo thoi gian."""

    def __init__(self, cau_hinh: dict[str, object] | None = None) -> None:
        """Khoi tao bo tong hop du lieu tu cau hinh."""
        self._cau_hinh = cau_hinh if cau_hinh is not None else doc_cau_hinh_tam()
        self._cot: dict[str, str] = self._cau_hinh["cot_du_lieu"]  # type: ignore[assignment]
        self._so_bang_da_tao: int = 0

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta trang thai bo tong hop."""
        return f"BoTongHopDuLieu(so_bang_da_tao={self._so_bang_da_tao})"

    def __len__(self) -> int:
        """Tra ve so luong bang tong hop da duoc xu ly."""
        return self._so_bang_da_tao

    @staticmethod
    def tinh_ty_le_tang_truong(chuoi_gia_tri: np.ndarray) -> np.ndarray:
        """Tinh ty le tang truong phan tram giua cac ky bang NumPy vector hoa."""
        arr = np.asarray(chuoi_gia_tri, dtype=float)
        if arr.ndim != 1 or arr.size < 2:
            raise LoiPhanTich("Mang gia tri can la 1 chieu va co it nhat 2 phan tu.")
        ky_truoc = arr[:-1]
        ky_sau = arr[1:]
        ty_le = np.where(ky_truoc != 0, (ky_sau - ky_truoc) / ky_truoc * 100.0, np.nan)
        return np.concatenate(([np.nan], ty_le))

    def _kiem_tra_df_va_cot(self, df: pd.DataFrame, cac_cot: list[str]) -> None:
        """Kiem tra bang du lieu khong rong va co du cac cot can thiet."""
        if df.empty:
            raise LoiDuLieuRong("Bang du lieu dau vao rong, khong the xu ly.")
        cot_thieu = [cot for cot in cac_cot if cot not in df.columns]
        if cot_thieu:
            raise LoiPhanTich(f"Thieu cac cot bat buoc: {cot_thieu}")

    def gom_nhom(self, df: pd.DataFrame, cot_nhom: list[str]) -> pd.DataFrame:
        """Tong hop doanh thu thuc, loi nhuan dong don va nguy co giao tre theo nhom."""
        if not cot_nhom:
            raise LoiPhanTich("Danh sach cot_nhom khong duoc de trong.")
        cot_doanh_so = self._cot["doanh_so"]
        cot_loi_nhuan = self._cot["loi_nhuan"]
        cot_giao_tre = self._cot["giao_tre"]
        self._kiem_tra_df_va_cot(df, [*cot_nhom, cot_doanh_so, cot_loi_nhuan, cot_giao_tre])

        ket_qua = (
            df.groupby(cot_nhom, as_index=False, dropna=False)
            .agg(
                so_dong=(cot_doanh_so, "count"),
                tong_doanh_thu_thuc=(cot_doanh_so, "sum"),
                trung_binh_doanh_thu_thuc=(cot_doanh_so, "mean"),
                do_lech_chuan_doanh_thu_thuc=(cot_doanh_so, "std"),
                tong_loi_nhuan_dong_don=(cot_loi_nhuan, "sum"),
                ty_le_nguy_co_giao_tre=(cot_giao_tre, "mean"),
            )
        )
        ket_qua["ty_suat_loi_nhuan_tinh"] = np.where(
            ket_qua["tong_doanh_thu_thuc"] != 0,
            ket_qua["tong_loi_nhuan_dong_don"] / ket_qua["tong_doanh_thu_thuc"],
            np.nan,
        )
        self._so_bang_da_tao += 1
        return ket_qua

    def tong_hop_theo_thang(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tong hop doanh thu thuc, loi nhuan dong don, chiet khau va rolling theo thang."""
        cot_ngay = self._cot["ngay_dat"]
        cot_doanh_so = self._cot["doanh_so"]
        cot_loi_nhuan = self._cot["loi_nhuan"]
        cot_chiet_khau = self._cot["chiet_khau"]
        self._kiem_tra_df_va_cot(
            df, [cot_ngay, cot_doanh_so, cot_loi_nhuan, cot_chiet_khau]
        )

        du_lieu = df.copy()
        ngay_dt = pd.to_datetime(du_lieu[cot_ngay], errors="coerce")
        if ngay_dt.isna().all():
            raise LoiPhanTich(f"Cot ngay '{cot_ngay}' khong co gia tri ngay hop le.")
        du_lieu["_thang"] = ngay_dt.dt.to_period("M").astype(str)

        bang = (
            du_lieu.groupby("_thang", as_index=False, dropna=False)
            .agg(
                so_dong=(cot_doanh_so, "count"),
                tong_doanh_thu_thuc=(cot_doanh_so, "sum"),
                tong_loi_nhuan_dong_don=(cot_loi_nhuan, "sum"),
                ty_le_chiet_khau_trung_binh=(cot_chiet_khau, "mean"),
            )
            .sort_values("_thang")
            .reset_index(drop=True)
            .rename(columns={"_thang": "thang"})
        )

        bang["tang_truong_doanh_thu_pct"] = self.tinh_ty_le_tang_truong(
            bang["tong_doanh_thu_thuc"].to_numpy()
        )
        bang["tang_truong_loi_nhuan_pct"] = self.tinh_ty_le_tang_truong(
            bang["tong_loi_nhuan_dong_don"].to_numpy()
        )
        bang["doanh_thu_truot_3_thang"] = (
            bang["tong_doanh_thu_thuc"].rolling(window=3, min_periods=1).mean()
        )
        bang["loi_nhuan_truot_3_thang"] = (
            bang["tong_loi_nhuan_dong_don"].rolling(window=3, min_periods=1).mean()
        )
        self._so_bang_da_tao += 1
        return bang

    def tong_hop_theo_nam(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tong hop doanh thu thuc, loi nhuan dong don, chiet khau va tang truong theo nam."""
        cot_ngay = self._cot["ngay_dat"]
        cot_doanh_so = self._cot["doanh_so"]
        cot_loi_nhuan = self._cot["loi_nhuan"]
        cot_chiet_khau = self._cot["chiet_khau"]
        self._kiem_tra_df_va_cot(
            df, [cot_ngay, cot_doanh_so, cot_loi_nhuan, cot_chiet_khau]
        )

        du_lieu = df.copy()
        ngay_dt = pd.to_datetime(du_lieu[cot_ngay], errors="coerce")
        if ngay_dt.isna().all():
            raise LoiPhanTich(f"Cot ngay '{cot_ngay}' khong co gia tri ngay hop le.")
        du_lieu["_nam"] = ngay_dt.dt.year.astype(int)

        bang = (
            du_lieu.groupby("_nam", as_index=False, dropna=False)
            .agg(
                so_dong=(cot_doanh_so, "count"),
                tong_doanh_thu_thuc=(cot_doanh_so, "sum"),
                tong_loi_nhuan_dong_don=(cot_loi_nhuan, "sum"),
                ty_le_chiet_khau_trung_binh=(cot_chiet_khau, "mean"),
            )
            .sort_values("_nam")
            .reset_index(drop=True)
            .rename(columns={"_nam": "nam"})
        )

        bang["ty_suat_loi_nhuan_tinh"] = np.where(
            bang["tong_doanh_thu_thuc"] != 0,
            bang["tong_loi_nhuan_dong_don"] / bang["tong_doanh_thu_thuc"],
            np.nan,
        )
        bang["tang_truong_doanh_thu_pct"] = self.tinh_ty_le_tang_truong(
            bang["tong_doanh_thu_thuc"].to_numpy()
        )
        bang["tang_truong_loi_nhuan_pct"] = self.tinh_ty_le_tang_truong(
            bang["tong_loi_nhuan_dong_don"].to_numpy()
        )
        self._so_bang_da_tao += 1
        return bang

    def bang_cheo_giao_tre(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lap bang cheo ty le nguy co giao tre theo hinh thuc giao hang va thi truong."""
        cot_van_chuyen = self._cot["hinh_thuc_van_chuyen"]
        cot_thi_truong = self._cot["thi_truong"]
        cot_giao_tre = self._cot["giao_tre"]
        self._kiem_tra_df_va_cot(df, [cot_van_chuyen, cot_thi_truong, cot_giao_tre])

        bang = df.pivot_table(
            index=cot_van_chuyen,
            columns=cot_thi_truong,
            values=cot_giao_tre,
            aggfunc="mean",
            fill_value=0.0,
        )
        self._so_bang_da_tao += 1
        return bang


class BoPhanTichNghiepVu:
    """Tinh thong ke mo ta va rut trich ket qua tra loi 5 cau hoi phan tich."""

    def __init__(
        self,
        bo_tong_hop: BoTongHopDuLieu | None = None,
        cau_hinh: dict[str, object] | None = None,
    ) -> None:
        """Khoi tao bo phan tich su dung quan he chua voi BoTongHopDuLieu."""
        self._cau_hinh = cau_hinh if cau_hinh is not None else doc_cau_hinh_tam()
        self._cot: dict[str, str] = self._cau_hinh["cot_du_lieu"]  # type: ignore[assignment]
        self._bo_tong_hop = (
            bo_tong_hop if bo_tong_hop is not None else BoTongHopDuLieu(self._cau_hinh)
        )
        self._ket_qua: dict[str, object] = {}
        self._bang_chi_tiet: dict[str, pd.DataFrame] = {}

    @property
    def ket_qua_hien_tai(self) -> dict[str, object]:
        """Tra ve ban sao tu dien chi so ket qua phan tich gan nhat."""
        return dict(self._ket_qua)

    @property
    def bang_chi_tiet(self) -> dict[str, pd.DataFrame]:
        """Tra ve tu dien cac bang du lieu chi tiet da tinh toan."""
        return dict(self._bang_chi_tiet)

    def __getitem__(self, khoa: str) -> object:
        """Truy xuat nhanh mot chi so ket qua theo ten khoa."""
        if khoa not in self._ket_qua:
            raise LoiPhanTich(f"Khong tim thay khoa ket qua: {khoa}")
        return self._ket_qua[khoa]

    def _kiem_tra_df(self, df: pd.DataFrame, cac_cot: list[str]) -> None:
        """Kiem tra bang du lieu khong rong va co du cac cot can thiet."""
        if df.empty:
            raise LoiDuLieuRong("Bang du lieu dau vao rong, khong the phan tich.")
        cot_thieu = [cot for cot in cac_cot if cot not in df.columns]
        if cot_thieu:
            raise LoiPhanTich(f"Thieu cac cot bat buoc: {cot_thieu}")

    def phan_tich_tang_truong_loi_nhuan(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, object]]:
        """Cau 1: Bien dong doanh thu thuc & loi nhuan dong don theo thang va nam."""
        cot_ngay = self._cot["ngay_dat"]
        cot_doanh_so = self._cot["doanh_so"]
        cot_loi_nhuan = self._cot["loi_nhuan"]
        cot_chiet_khau = self._cot["chiet_khau"]
        cot_trang_thai = self._cot["trang_thai_don"]
        self._kiem_tra_df(
            df, [cot_ngay, cot_doanh_so, cot_loi_nhuan, cot_chiet_khau, cot_trang_thai]
        )

        du_lieu = df.copy()
        ngay_dt = pd.to_datetime(du_lieu[cot_ngay], errors="coerce")
        if ngay_dt.isna().all():
            raise LoiPhanTich(f"Cot ngay '{cot_ngay}' khong co gia tri ngay hop le.")
        du_lieu["_thang"] = ngay_dt.dt.to_period("M").astype(str)
        du_lieu["_nam"] = ngay_dt.dt.year.astype(int)
        la_don_huy_hoac_nghi_ngo = (
            du_lieu[cot_trang_thai]
            .astype(str)
            .str.upper()
            .isin(["CANCELED", "SUSPECTED_FRAUD"])
        )

        bang_thang = self._bo_tong_hop.tong_hop_theo_thang(df)
        don_huy_thang = (
            du_lieu[la_don_huy_hoac_nghi_ngo]
            .groupby("_thang", as_index=False, dropna=False)
            .agg(so_don_huy_hoac_nghi_ngo=(cot_doanh_so, "count"))
        )
        bang_thang = bang_thang.merge(
            don_huy_thang, left_on="thang", right_on="_thang", how="left"
        ).drop(columns=["_thang"])
        bang_thang["so_don_huy_hoac_nghi_ngo"] = (
            bang_thang["so_don_huy_hoac_nghi_ngo"].fillna(0).astype(int)
        )
        bang_thang["loi_nhuan_am"] = bang_thang["tong_loi_nhuan_dong_don"] < 0

        bang_nam = self._bo_tong_hop.tong_hop_theo_nam(df)
        don_huy_nam = (
            du_lieu[la_don_huy_hoac_nghi_ngo]
            .groupby("_nam", as_index=False, dropna=False)
            .agg(so_don_huy_hoac_nghi_ngo=(cot_doanh_so, "count"))
        )
        bang_nam = bang_nam.merge(
            don_huy_nam, left_on="nam", right_on="_nam", how="left"
        ).drop(columns=["_nam"])
        bang_nam["so_don_huy_hoac_nghi_ngo"] = (
            bang_nam["so_don_huy_hoac_nghi_ngo"].fillna(0).astype(int)
        )
        bang_nam["loi_nhuan_am"] = bang_nam["tong_loi_nhuan_dong_don"] < 0

        tang_truong_thang_hop_le = bang_thang["tang_truong_doanh_thu_pct"].dropna().to_numpy()
        tb_tang_truong_thang = (
            round(float(np.mean(tang_truong_thang_hop_le)), 2)
            if tang_truong_thang_hop_le.size > 0
            else 0.0
        )

        tang_truong_nam_hop_le = bang_nam["tang_truong_doanh_thu_pct"].dropna().to_numpy()
        tb_tang_truong_nam = (
            round(float(np.mean(tang_truong_nam_hop_le)), 2)
            if tang_truong_nam_hop_le.size > 0
            else 0.0
        )

        chi_so: dict[str, object] = {
            "ty_le_tang_truong_doanh_thu_tb_thang": tb_tang_truong_thang,
            "ty_le_tang_truong_doanh_thu_tb_nam": tb_tang_truong_nam,
            "so_thang_loi_nhuan_am": int(bang_thang["loi_nhuan_am"].sum()),
            "so_nam_loi_nhuan_am": int(bang_nam["loi_nhuan_am"].sum()),
        }
        return bang_thang, bang_nam, chi_so

    def phan_tich_phan_khuc_thanh_toan(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, dict[str, object]]:
        """Cau 2: Doanh thu thuc va gia tri trung binh moi don theo phan khuc & thanh toan."""
        cot_ma_don = self._cot["ma_don"]
        cot_phan_khuc = self._cot["phan_khuc"]
        cot_thanh_toan = self._cot["thanh_toan"]
        cot_doanh_so = self._cot["doanh_so"]
        self._kiem_tra_df(df, [cot_ma_don, cot_phan_khuc, cot_thanh_toan, cot_doanh_so])

        bang_theo_don = df.groupby(
            [cot_ma_don, cot_phan_khuc, cot_thanh_toan], as_index=False, dropna=False
        ).agg(gia_tri_don=(cot_doanh_so, "sum"))

        tong_bang = (
            bang_theo_don.groupby(
                [cot_phan_khuc, cot_thanh_toan], as_index=False, dropna=False
            )
            .agg(
                so_don_hang=(cot_ma_don, "count"),
                tong_doanh_thu_thuc=("gia_tri_don", "sum"),
                gia_tri_don_trung_binh=("gia_tri_don", "mean"),
                gia_tri_don_trung_vi=("gia_tri_don", "median"),
            )
            .sort_values("tong_doanh_thu_thuc", ascending=False)
            .reset_index(drop=True)
        )

        tong_phan_khuc = bang_theo_don.groupby(cot_phan_khuc, dropna=False)[
            "gia_tri_don"
        ].sum()
        aov_thanh_toan = bang_theo_don.groupby(cot_thanh_toan, dropna=False)[
            "gia_tri_don"
        ].mean()

        chi_so: dict[str, object] = {
            "phan_khuc_dong_gop_cao_nhat": str(tong_phan_khuc.idxmax()),
            "phuong_thuc_thanh_toan_aov_cao_nhat": str(aov_thanh_toan.idxmax()),
        }
        return tong_bang, chi_so

    def phan_tich_thi_truong_danh_muc(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, dict[str, object]]:
        """Cau 3: Thi truong va danh muc/bo phan dan dau, nhom ty suat loi nhuan yeu."""
        cot_thi_truong = self._cot["thi_truong"]
        cot_danh_muc = self._cot["danh_muc"]
        cot_bo_phan = self._cot["bo_phan"]
        cot_doanh_so = self._cot["doanh_so"]
        cot_loi_nhuan = self._cot["loi_nhuan"]
        self._kiem_tra_df(
            df, [cot_thi_truong, cot_danh_muc, cot_bo_phan, cot_doanh_so, cot_loi_nhuan]
        )

        bang_danh_muc = df.groupby(
            [cot_thi_truong, cot_bo_phan, cot_danh_muc], as_index=False, dropna=False
        ).agg(
            tong_doanh_thu_thuc=(cot_doanh_so, "sum"),
            tong_loi_nhuan_dong_don=(cot_loi_nhuan, "sum"),
        )
        bang_danh_muc["ty_suat_loi_nhuan_tinh"] = np.where(
            bang_danh_muc["tong_doanh_thu_thuc"] != 0,
            bang_danh_muc["tong_loi_nhuan_dong_don"]
            / bang_danh_muc["tong_doanh_thu_thuc"],
            np.nan,
        )
        bang_danh_muc = bang_danh_muc.sort_values(
            "tong_loi_nhuan_dong_don", ascending=False
        ).reset_index(drop=True)

        danh_muc_loi_nhuan_cao_nhat = str(bang_danh_muc.iloc[0][cot_danh_muc])
        bang_co_bien = bang_danh_muc.dropna(subset=["ty_suat_loi_nhuan_tinh"])
        danh_muc_bien_thap_nhat = (
            str(
                bang_co_bien.sort_values("ty_suat_loi_nhuan_tinh", ascending=True).iloc[
                    0
                ][cot_danh_muc]
            )
            if not bang_co_bien.empty
            else "N/A"
        )

        chi_so: dict[str, object] = {
            "danh_muc_loi_nhuan_cao_nhat": danh_muc_loi_nhuan_cao_nhat,
            "danh_muc_bien_loi_nhuan_thap_nhat": danh_muc_bien_thap_nhat,
        }
        return bang_danh_muc, chi_so

    def phan_tich_rui_ro_giao_tre(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, dict[str, object]]:
        """Cau 4: Nguy co giao tre va chenh lech ngay giao theo hinh thuc giao hang & thi truong."""
        cot_giao_tre = self._cot["giao_tre"]
        cot_thuc_te = self._cot["ngay_giao_thuc_te"]
        cot_du_kien = self._cot["ngay_giao_du_kien"]
        cot_van_chuyen = self._cot["hinh_thuc_van_chuyen"]
        cot_thi_truong = self._cot["thi_truong"]
        self._kiem_tra_df(
            df, [cot_giao_tre, cot_thuc_te, cot_du_kien, cot_van_chuyen, cot_thi_truong]
        )

        du_lieu = df.copy()
        du_lieu["chenh_lech_ngay_giao"] = du_lieu[cot_thuc_te] - du_lieu[cot_du_kien]

        bang_van_chuyen = (
            du_lieu.groupby(
                [cot_van_chuyen, cot_thi_truong], as_index=False, dropna=False
            )
            .agg(
                so_dong=(cot_giao_tre, "count"),
                ty_le_nguy_co_giao_tre=(cot_giao_tre, "mean"),
                chenh_lech_ngay_trung_binh=("chenh_lech_ngay_giao", "mean"),
                do_lech_chuan_ngay=("chenh_lech_ngay_giao", "std"),
            )
            .sort_values("ty_le_nguy_co_giao_tre", ascending=False)
            .reset_index(drop=True)
        )

        ty_le_toan_he_thong = round(float(du_lieu[cot_giao_tre].mean() * 100.0), 2)
        hinh_thuc_tre_nhat = str(
            du_lieu.groupby(cot_van_chuyen, dropna=False)[cot_giao_tre].mean().idxmax()
        )

        chi_so: dict[str, object] = {
            "ty_le_giao_tre_toan_he_thong": ty_le_toan_he_thong,
            "hinh_thuc_van_chuyen_tre_nhat": hinh_thuc_tre_nhat,
        }
        return bang_van_chuyen, chi_so

    def phan_tich_truy_cap_web_va_ban_hang(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, dict[str, object]]:
        """Cau 5: Tuong quan luot xem/them gio/truy cap sp voi doanh thu thuc."""
        cot_san_pham = self._cot["san_pham"]
        cot_danh_muc = self._cot["danh_muc"]
        cot_doanh_so = self._cot["doanh_so"]
        cot_ma_don = self._cot["ma_don"]
        cot_luot_xem = self._cot["luot_xem_sp"]
        cot_them_gio = self._cot["luot_them_gio_sp"]
        cot_so_ngay_truy_cap = self._cot["so_ngay_truy_cap_sp"]
        cot_co_log = self._cot["co_du_lieu_log"]

        self._kiem_tra_df(
            df,
            [
                cot_san_pham,
                cot_danh_muc,
                cot_doanh_so,
                cot_ma_don,
                cot_luot_xem,
                cot_them_gio,
                cot_so_ngay_truy_cap,
            ],
        )

        du_lieu = df.copy()
        if cot_co_log in du_lieu.columns:
            du_lieu = du_lieu[du_lieu[cot_co_log].astype(bool)].copy()
        if du_lieu.empty:
            raise LoiDuLieuRong("Khong co dong nao co du lieu log web hop le.")

        bang_sp = du_lieu.groupby(
            [cot_san_pham, cot_danh_muc], as_index=False, dropna=False
        ).agg(
            tong_luot_xem_sp=(cot_luot_xem, "max"),
            tong_luot_them_gio_sp=(cot_them_gio, "max"),
            so_ngay_truy_cap_sp=(cot_so_ngay_truy_cap, "max"),
            tong_doanh_thu_thuc=(cot_doanh_so, "sum"),
            so_don_hang=(cot_ma_don, "nunique"),
        )

        bang_web = (
            bang_sp.groupby(cot_danh_muc, as_index=False, dropna=False)
            .agg(
                tong_luot_xem_sp=("tong_luot_xem_sp", "sum"),
                tong_luot_them_gio_sp=("tong_luot_them_gio_sp", "sum"),
                so_ngay_truy_cap_trung_binh=("so_ngay_truy_cap_sp", "mean"),
                tong_doanh_thu_thuc=("tong_doanh_thu_thuc", "sum"),
                so_don_hang=("so_don_hang", "sum"),
            )
            .reset_index(drop=True)
        )

        bang_web["ty_le_them_gio_tren_luot_xem"] = np.where(
            bang_web["tong_luot_xem_sp"] > 0,
            bang_web["tong_luot_them_gio_sp"] / bang_web["tong_luot_xem_sp"],
            0.0,
        )
        bang_web["don_hang_tren_1000_luot_xem"] = np.where(
            bang_web["tong_luot_xem_sp"] > 0,
            bang_web["so_don_hang"] / bang_web["tong_luot_xem_sp"] * 1000.0,
            0.0,
        )

        if bang_web.shape[0] >= 2:
            ma_tran_corr = np.corrcoef(
                bang_web["tong_luot_xem_sp"].to_numpy(dtype=float),
                bang_web["tong_doanh_thu_thuc"].to_numpy(dtype=float),
            )
            he_so_tuong_quan = round(float(ma_tran_corr[0, 1]), 4)
        else:
            he_so_tuong_quan = 0.0

        nhom_xem_nhieu = bang_web.sort_values("tong_luot_xem_sp", ascending=False)
        danh_muc_xem_nhieu_chuyen_doi_thap = str(
            nhom_xem_nhieu.sort_values("don_hang_tren_1000_luot_xem", ascending=True).iloc[
                0
            ][cot_danh_muc]
        )

        chi_so: dict[str, object] = {
            "he_so_tuong_quan_truy_cap_doanh_thu": he_so_tuong_quan,
            "danh_muc_xem_nhieu_chuyen_doi_thap": danh_muc_xem_nhieu_chuyen_doi_thap,
        }
        return bang_web, chi_so

    def phan_tich(self, df: pd.DataFrame) -> dict[str, object]:
        """Tong hop toan bo 5 cau hoi phan tich va luu bang chi tiet."""
        self._kiem_tra_df(df, list(self._cot.values()))

        bang_thang, bang_nam, chi_so_1 = self.phan_tich_tang_truong_loi_nhuan(df)
        bang_2, chi_so_2 = self.phan_tich_phan_khuc_thanh_toan(df)
        bang_3, chi_so_3 = self.phan_tich_thi_truong_danh_muc(df)
        bang_4, chi_so_4 = self.phan_tich_rui_ro_giao_tre(df)
        bang_5, chi_so_5 = self.phan_tich_truy_cap_web_va_ban_hang(df)

        self._bang_chi_tiet = {
            "tang_truong_theo_thang": bang_thang,
            "tang_truong_theo_nam": bang_nam,
            "doanh_thu_phan_khuc_thanh_toan": bang_2,
            "hieu_qua_thi_truong_danh_muc": bang_3,
            "rui_ro_giao_tre_van_chuyen": bang_4,
            "tuong_quan_truy_cap_ban_hang": bang_5,
        }

        tong_hop_chi_so: dict[str, object] = {}
        for muc in (chi_so_1, chi_so_2, chi_so_3, chi_so_4, chi_so_5):
            tong_hop_chi_so.update(muc)

        self._ket_qua = tong_hop_chi_so
        return self.ket_qua_hien_tai