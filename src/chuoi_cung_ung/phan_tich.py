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


def _kiem_tra_df_va_cot(df: pd.DataFrame, cac_cot: list[str]) -> None:
    """Kiem tra bang du lieu khong rong va co du cac cot bat buoc."""
    if df.empty:
        raise LoiDuLieuRong("Bang du lieu dau vao rong, khong the phan tich.")
    cot_thieu = [cot for cot in cac_cot if cot not in df.columns]
    if cot_thieu:
        raise LoiPhanTich(f"Thieu cac cot bat buoc: {cot_thieu}")


class BoTongHop:
    """Thuc hien groupby, lap bang cheo va tinh cua so truot theo thoi gian."""

    def __init__(self, cau_hinh: dict[str, object] | None = None) -> None:
        self._cau_hinh = cau_hinh if cau_hinh is not None else doc_cau_hinh_tam()
        self._cot: dict[str, str] = self._cau_hinh["cot_du_lieu"]  # type: ignore[assignment]
        self._so_bang_da_tao: int = 0

    def __repr__(self) -> str:
        return f"BoTongHop(so_bang_da_tao={self._so_bang_da_tao})"

    def __len__(self) -> int:
        return self._so_bang_da_tao

    def gom_nhom(self, df: pd.DataFrame, cot_nhom: list[str]) -> pd.DataFrame:
        """Tong hop doanh thu thuc, loi nhuan dong don va nguy co giao tre theo nhom."""
        if not cot_nhom:
            raise LoiPhanTich("Danh sach cot_nhom khong duoc de trong.")
        cot_doanh_so = self._cot["doanh_so"]
        cot_loi_nhuan = self._cot["loi_nhuan"]
        cot_giao_tre = self._cot["giao_tre"]
        _kiem_tra_df_va_cot(df, [*cot_nhom, cot_doanh_so, cot_loi_nhuan, cot_giao_tre])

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

    def bang_cheo(
        self,
        df: pd.DataFrame,
        hang: str | None = None,
        cot: str | None = None,
        gia_tri: str | None = None,
        aggfunc: str = "mean",
    ) -> pd.DataFrame:
        """Lap bang cheo (pivot_table) mac dinh theo hinh thuc giao hang va thi truong."""
        hang_thuc = hang or self._cot["hinh_thuc_van_chuyen"]
        cot_thuc = cot or self._cot["thi_truong"]
        gia_tri_thuc = gia_tri or self._cot["giao_tre"]
        _kiem_tra_df_va_cot(df, [hang_thuc, cot_thuc, gia_tri_thuc])

        bang = df.pivot_table(
            index=hang_thuc,
            columns=cot_thuc,
            values=gia_tri_thuc,
            aggfunc=aggfunc,
            fill_value=0.0,
        )
        self._so_bang_da_tao += 1
        return bang

    def cua_so_truot_theo_thang(
        self, df: pd.DataFrame, kich_thuoc_cua_so: int = 3
    ) -> pd.DataFrame:
        """Tong hop theo thang va tinh cua so truot (rolling) cho doanh thu & loi nhuan."""
        if kich_thuoc_cua_so < 1:
            raise LoiPhanTich("kich_thuoc_cua_so phai >= 1.")
        cot_ngay = self._cot["ngay_dat"]
        cot_doanh_so = self._cot["doanh_so"]
        cot_loi_nhuan = self._cot["loi_nhuan"]
        cot_chiet_khau = self._cot["chiet_khau"]
        _kiem_tra_df_va_cot(df, [cot_ngay, cot_doanh_so, cot_loi_nhuan, cot_chiet_khau])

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
        bang[f"doanh_thu_truot_{kich_thuoc_cua_so}_ky"] = (
            bang["tong_doanh_thu_thuc"]
            .rolling(window=kich_thuoc_cua_so, min_periods=1)
            .mean()
        )
        bang[f"loi_nhuan_truot_{kich_thuoc_cua_so}_ky"] = (
            bang["tong_loi_nhuan_dong_don"]
            .rolling(window=kich_thuoc_cua_so, min_periods=1)
            .mean()
        )
        self._so_bang_da_tao += 1
        return bang


class ChiSoThongKe:
    """Tinh trung vi, phan vi, ty so va tang truong, phoi hop voi BoTongHop."""

    def __init__(
        self,
        bo_tong_hop: BoTongHop | None = None,
        cau_hinh: dict[str, object] | None = None,
    ) -> None:
        self._cau_hinh = cau_hinh if cau_hinh is not None else doc_cau_hinh_tam()
        self._cot: dict[str, str] = self._cau_hinh["cot_du_lieu"]  # type: ignore[assignment]
        self._bo_tong_hop = (
            bo_tong_hop if bo_tong_hop is not None else BoTongHop(self._cau_hinh)
        )
        self._thong_ke: dict[str, object] = {}

    @property
    def bo_tong_hop(self) -> BoTongHop:
        return self._bo_tong_hop

    @property
    def thong_ke(self) -> dict[str, object]:
        return dict(self._thong_ke)

    @staticmethod
    def tinh_tang_truong(chuoi_gia_tri: np.ndarray | pd.Series | list[float]) -> np.ndarray:
        """Tinh ty le tang truong (%) giua cac ky lien tiep bang NumPy."""
        arr = np.asarray(chuoi_gia_tri, dtype=float)
        if arr.ndim != 1 or arr.size < 2:
            raise LoiPhanTich("Mang gia tri can la 1 chieu va co it nhat 2 phan tu.")
        ky_truoc = arr[:-1]
        ky_sau = arr[1:]
        ty_le = np.where(ky_truoc != 0, (ky_sau - ky_truoc) / ky_truoc * 100.0, np.nan)
        return np.concatenate(([np.nan], ty_le))

    @staticmethod
    def tinh_ty_so(tu_so: float | int, mau_so: float | int) -> float:
        """Tinh ty so an toan, tra ve 0.0 neu mau so bang 0."""
        if mau_so == 0:
            return 0.0
        return float(tu_so) / float(mau_so)

    def tinh_trung_vi_va_phan_vi(
        self, df: pd.DataFrame, ten_cot: str
    ) -> dict[str, float]:
        """Tinh trung vi (q50) va cac moc phan vi q25, q75, q90 cho mot cot so."""
        _kiem_tra_df_va_cot(df, [ten_cot])
        chuoi = pd.to_numeric(df[ten_cot], errors="coerce").dropna().to_numpy(dtype=float)
        if chuoi.size == 0:
            raise LoiPhanTich(f"Cot '{ten_cot}' khong co gia tri so hop le.")
        return {
            "trung_vi": round(float(np.median(chuoi)), 4),
            "phan_vi_25": round(float(np.percentile(chuoi, 25)), 4),
            "phan_vi_75": round(float(np.percentile(chuoi, 75)), 4),
            "phan_vi_90": round(float(np.percentile(chuoi, 90)), 4),
        }

    def tinh_bo_chi_so(self, df: pd.DataFrame) -> dict[str, object]:
        """Tong hop cac chi so thong ke cot loi cho bang du lieu."""
        cot_doanh_so = self._cot["doanh_so"]
        cot_loi_nhuan = self._cot["loi_nhuan"]
        cot_giao_tre = self._cot["giao_tre"]
        _kiem_tra_df_va_cot(df, [cot_doanh_so, cot_loi_nhuan, cot_giao_tre])

        bang_thang = self._bo_tong_hop.cua_so_truot_theo_thang(df, kich_thuoc_cua_so=3)
        tang_truong_dt = (
            self.tinh_tang_truong(bang_thang["tong_doanh_thu_thuc"].to_numpy())
            if bang_thang.shape[0] >= 2
            else np.array([], dtype=float)
        )
        tang_truong_hop_le = tang_truong_dt[~np.isnan(tang_truong_dt)]

        tong_dt = float(df[cot_doanh_so].sum())
        tong_ln = float(df[cot_loi_nhuan].sum())

        self._thong_ke = {
            "tong_doanh_thu_thuc": round(tong_dt, 2),
            "tong_loi_nhuan_dong_don": round(tong_ln, 2),
            "ty_suat_loi_nhuan_tong": round(self.tinh_ty_so(tong_ln, tong_dt), 4),
            "ty_le_giao_tre_toan_he_thong": round(
                float(df[cot_giao_tre].mean() * 100.0), 2
            ),
            "tang_truong_doanh_thu_tb_thang": (
                round(float(np.mean(tang_truong_hop_le)), 2)
                if tang_truong_hop_le.size > 0
                else 0.0
            ),
            "phan_vi_doanh_thu": self.tinh_trung_vi_va_phan_vi(df, cot_doanh_so),
            "phan_vi_loi_nhuan": self.tinh_trung_vi_va_phan_vi(df, cot_loi_nhuan),
        }
        return self.thong_ke


class TraLoiCauHoi:
    """Tong hop bang chi tiet va gom cac con so cua khoa 'ket_qua' cho 5 cau hoi."""

    def __init__(
        self,
        bo_tong_hop: BoTongHop | None = None,
        chi_so_thong_ke: ChiSoThongKe | None = None,
        cau_hinh: dict[str, object] | None = None,
    ) -> None:
        self._cau_hinh = cau_hinh if cau_hinh is not None else doc_cau_hinh_tam()
        self._cot: dict[str, str] = self._cau_hinh["cot_du_lieu"]  # type: ignore[assignment]
        self._bo_tong_hop = (
            bo_tong_hop if bo_tong_hop is not None else BoTongHop(self._cau_hinh)
        )
        self._chi_so = (
            chi_so_thong_ke
            if chi_so_thong_ke is not None
            else ChiSoThongKe(self._bo_tong_hop, self._cau_hinh)
        )
        self._bang_chi_tiet: dict[str, pd.DataFrame] = {}
        self._ket_qua: dict[str, object] = {}

    @property
    def bang_chi_tiet(self) -> dict[str, pd.DataFrame]:
        return dict(self._bang_chi_tiet)

    @property
    def ket_qua(self) -> dict[str, object]:
        return dict(self._ket_qua)

    def __getitem__(self, khoa: str) -> object:
        if khoa not in self._ket_qua:
            raise LoiPhanTich(f"Khong tim thay khoa trong ket_qua: {khoa}")
        return self._ket_qua[khoa]

    def giai_dap(self, df: pd.DataFrame) -> dict[str, object]:
        """Chay 5 nhom cau hoi nghiep vu, luu bang chi tiet va tra ve khoa 'ket_qua'."""
        cot_ngay = self._cot["ngay_dat"]
        cot_ma_don = self._cot["ma_don"]
        cot_phan_khuc = self._cot["phan_khuc"]
        cot_thanh_toan = self._cot["thanh_toan"]
        cot_thi_truong = self._cot["thi_truong"]
        cot_bo_phan = self._cot["bo_phan"]
        cot_danh_muc = self._cot["danh_muc"]
        cot_san_pham = self._cot["san_pham"]
        cot_doanh_so = self._cot["doanh_so"]
        cot_loi_nhuan = self._cot["loi_nhuan"]
        cot_trang_thai = self._cot["trang_thai_don"]
        cot_van_chuyen = self._cot["hinh_thuc_van_chuyen"]
        cot_thuc_te = self._cot["ngay_giao_thuc_te"]
        cot_du_kien = self._cot["ngay_giao_du_kien"]
        cot_giao_tre = self._cot["giao_tre"]
        cot_luot_xem = self._cot["luot_xem_sp"]
        cot_them_gio = self._cot["luot_them_gio_sp"]
        cot_so_ngay_truy_cap = self._cot["so_ngay_truy_cap_sp"]
        cot_co_log = self._cot["co_du_lieu_log"]

        _kiem_tra_df_va_cot(
            df,
            [
                cot_ngay,
                cot_ma_don,
                cot_phan_khuc,
                cot_thanh_toan,
                cot_thi_truong,
                cot_bo_phan,
                cot_danh_muc,
                cot_san_pham,
                cot_doanh_so,
                cot_loi_nhuan,
                cot_trang_thai,
                cot_van_chuyen,
                cot_thuc_te,
                cot_du_kien,
                cot_giao_tre,
                cot_luot_xem,
                cot_them_gio,
                cot_so_ngay_truy_cap,
            ],
        )

        du_lieu = df.copy()
        ngay_dt = pd.to_datetime(du_lieu[cot_ngay], errors="coerce")
        if ngay_dt.isna().all():
            raise LoiPhanTich(f"Cot ngay '{cot_ngay}' khong co gia tri ngay hop le.")
        du_lieu["_thang"] = ngay_dt.dt.to_period("M").astype(str)
        du_lieu["_nam"] = ngay_dt.dt.year.astype(int)

        # Cau 1: Tang truong & loi nhuan theo thang va nam
        bang_thang = self._bo_tong_hop.cua_so_truot_theo_thang(du_lieu, kich_thuoc_cua_so=3)
        if bang_thang.shape[0] >= 2:
            bang_thang["tang_truong_doanh_thu_pct"] = self._chi_so.tinh_tang_truong(
                bang_thang["tong_doanh_thu_thuc"].to_numpy()
            )
            bang_thang["tang_truong_loi_nhuan_pct"] = self._chi_so.tinh_tang_truong(
                bang_thang["tong_loi_nhuan_dong_don"].to_numpy()
            )
        else:
            bang_thang["tang_truong_doanh_thu_pct"] = np.nan
            bang_thang["tang_truong_loi_nhuan_pct"] = np.nan

        la_don_huy = (
            du_lieu[cot_trang_thai]
            .astype(str)
            .str.upper()
            .isin(["CANCELED", "SUSPECTED_FRAUD"])
        )
        don_huy_thang = (
            du_lieu[la_don_huy]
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

        bang_nam = (
            du_lieu.groupby("_nam", as_index=False, dropna=False)
            .agg(
                so_dong=(cot_doanh_so, "count"),
                tong_doanh_thu_thuc=(cot_doanh_so, "sum"),
                tong_loi_nhuan_dong_don=(cot_loi_nhuan, "sum"),
            )
            .sort_values("_nam")
            .reset_index(drop=True)
            .rename(columns={"_nam": "nam"})
        )
        bang_nam["loi_nhuan_am"] = bang_nam["tong_loi_nhuan_dong_don"] < 0
        if bang_nam.shape[0] >= 2:
            bang_nam["tang_truong_doanh_thu_pct"] = self._chi_so.tinh_tang_truong(
                bang_nam["tong_doanh_thu_thuc"].to_numpy()
            )
        else:
            bang_nam["tang_truong_doanh_thu_pct"] = np.nan

        # Cau 2: Phan khuc & thanh toan
        bang_theo_don = du_lieu.groupby(
            [cot_ma_don, cot_phan_khuc, cot_thanh_toan], as_index=False, dropna=False
        ).agg(gia_tri_don=(cot_doanh_so, "sum"))
        bang_khach_thanh_toan = (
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

        # Cau 3: Thi truong & danh muc
        bang_danh_muc = self._bo_tong_hop.gom_nhom(
            du_lieu, [cot_thi_truong, cot_bo_phan, cot_danh_muc]
        ).sort_values("tong_loi_nhuan_dong_don", ascending=False).reset_index(drop=True)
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

        # Cau 4: Rui ro giao tre & bang cheo
        du_lieu["chenh_lech_ngay_giao"] = du_lieu[cot_thuc_te] - du_lieu[cot_du_kien]
        bang_giao_tre = (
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
        bang_pivot_giao_tre = self._bo_tong_hop.bang_cheo(du_lieu)
        hinh_thuc_tre_nhat = str(
            du_lieu.groupby(cot_van_chuyen, dropna=False)[cot_giao_tre].mean().idxmax()
        )

        # Cau 5: Truy cap web & ban hang
        du_lieu_web = (
            du_lieu[du_lieu[cot_co_log].astype(bool)].copy()
            if cot_co_log in du_lieu.columns
            else du_lieu
        )
        if du_lieu_web.empty:
            raise LoiDuLieuRong("Khong co dong nao co du lieu log web hop le.")
        bang_sp = du_lieu_web.groupby(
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
        bang_web["don_hang_tren_1000_luot_xem"] = np.where(
            bang_web["tong_luot_xem_sp"] > 0,
            bang_web["so_don_hang"] / bang_web["tong_luot_xem_sp"] * 1000.0,
            0.0,
        )
        he_so_tuong_quan = (
            round(
                float(
                    np.corrcoef(
                        bang_web["tong_luot_xem_sp"].to_numpy(dtype=float),
                        bang_web["tong_doanh_thu_thuc"].to_numpy(dtype=float),
                    )[0, 1]
                ),
                4,
            )
            if bang_web.shape[0] >= 2
            else 0.0
        )
        danh_muc_xem_nhieu_chuyen_doi_thap = str(
            bang_web.sort_values("tong_luot_xem_sp", ascending=False)
            .sort_values("don_hang_tren_1000_luot_xem", ascending=True)
            .iloc[0][cot_danh_muc]
        )

        self._bang_chi_tiet = {
            "tang_truong_theo_thang": bang_thang,
            "tang_truong_theo_nam": bang_nam,
            "doanh_thu_phan_khuc_thanh_toan": bang_khach_thanh_toan,
            "hieu_qua_thi_truong_danh_muc": bang_danh_muc,
            "rui_ro_giao_tre_van_chuyen": bang_giao_tre,
            "bang_cheo_giao_tre": bang_pivot_giao_tre,
            "tuong_quan_truy_cap_ban_hang": bang_web,
        }

        chi_so_chung = self._chi_so.tinh_bo_chi_so(du_lieu)
        self._ket_qua = {
            "tong_doanh_thu_thuc": chi_so_chung["tong_doanh_thu_thuc"],
            "tong_loi_nhuan_dong_don": chi_so_chung["tong_loi_nhuan_dong_don"],
            "ty_suat_loi_nhuan_tong": chi_so_chung["ty_suat_loi_nhuan_tong"],
            "ty_le_giao_tre_toan_he_thong": chi_so_chung["ty_le_giao_tre_toan_he_thong"],
            "tang_truong_doanh_thu_tb_thang": chi_so_chung[
                "tang_truong_doanh_thu_tb_thang"
            ],
            "so_thang_loi_nhuan_am": int(bang_thang["loi_nhuan_am"].sum()),
            "phan_khuc_dong_gop_cao_nhat": str(tong_phan_khuc.idxmax()),
            "phuong_thuc_thanh_toan_aov_cao_nhat": str(aov_thanh_toan.idxmax()),
            "danh_muc_loi_nhuan_cao_nhat": danh_muc_loi_nhuan_cao_nhat,
            "danh_muc_bien_loi_nhuan_thap_nhat": danh_muc_bien_thap_nhat,
            "hinh_thuc_van_chuyen_tre_nhat": hinh_thuc_tre_nhat,
            "he_so_tuong_quan_truy_cap_doanh_thu": he_so_tuong_quan,
            "danh_muc_xem_nhieu_chuyen_doi_thap": danh_muc_xem_nhieu_chuyen_doi_thap,
        }
        return self.ket_qua


def tong_hop(
    df: pd.DataFrame, cau_hinh: dict[str, object] | None = None
) -> dict[str, pd.DataFrame]:
    """Ham cong khai tra ve cac bang tong hop va bang chi tiet."""
    bo_tong_hop = BoTongHop(cau_hinh)
    tra_loi = TraLoiCauHoi(bo_tong_hop=bo_tong_hop, cau_hinh=cau_hinh)
    tra_loi.giai_dap(df)
    return tra_loi.bang_chi_tiet


def tra_loi_cau_hoi(
    df: pd.DataFrame, cau_hinh: dict[str, object] | None = None
) -> dict[str, object]:
    """Ham cong khai tra ve tu dien ket qua gom cac con so cua khoa 'ket_qua'."""
    tra_loi = TraLoiCauHoi(cau_hinh=cau_hinh)
    tra_loi.giai_dap(df)
    return {"ket_qua": tra_loi.ket_qua}