"""Mo-dun dinh nghia lop truu tuong va cac lop ve bieu do cho du an."""

from abc import ABC, abstractmethod
from pathlib import Path

from matplotlib.axes import Axes
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import to_rgba
from matplotlib.figure import Figure
from matplotlib.patches import Patch
import numpy as np
import pandas as pd

try:
    from .lop_co_so import (
        BangRongError,
        CotToanThieuError,
        LoiDuAn,
        ThieuCotError,
    )
except ImportError:
    class LoiDuAn(Exception):
        """Ngoai le co so chung cua du an khi lop_co_so chua duoc hop nhat."""

    class BangRongError(LoiDuAn):
        """Phat ra khi bang du lieu dau vao khong co dong nao."""

    class ThieuCotError(LoiDuAn):
        """Phat ra khi bang du lieu thieu mot hoac nhieu cot bat buoc."""

    class CotToanThieuError(LoiDuAn):
        """Phat ra khi mot cot bat buoc chi chua toan gia tri thieu (NaN)."""


class LoiCauHinhBieuDoError(LoiDuAn):
    """Phat ra khi tham so cau hinh cua bieu do khong hop le."""


class BieuDoCoSo(ABC):
    """Lop truu tuong dinh nghia giao dien chung cho cac loai bieu do.

    Tham so:
        tieu_de: tieu de hien thi tren bieu do.
        nhan_truc_x: nhan truc hoanh kem don vi (neu co).
        nhan_truc_y: nhan truc tung kem don vi (neu co).
        ten_tep: ten tep PNG dau ra.
        cot_bat_buoc: danh sach ten cot bat buoc phai co trong du lieu.
        dpi: do phan giai anh xuat ra, toi thieu 150.
        kich_thuoc: cap chieu rong va chieu cao tinh bang inch.

    Ngoai le:
        LoiCauHinhBieuDoError: khi tieu de, ten tep rong hoac dpi nho hon 150.
    """

    DPI_TOI_THIEU: int = 150
    MAU_CHINH: str = "#0F766E"
    MAU_NOI_BAT: str = "#D97706"
    MAU_NAVY: str = "#1E3A8A"
    MAU_NHAN_MANH: str = "#BE123C"
    MAU_LUOI: str = "#94A3B8"
    MAU_NHOM_HOP: tuple[str, ...] = ("#E11D48", "#0284C7", "#D97706", "#0F766E")

    def __init__(
        self,
        tieu_de: str,
        nhan_truc_x: str,
        nhan_truc_y: str,
        ten_tep: str,
        cot_bat_buoc: list[str],
        dpi: int = 150,
        kich_thuoc: tuple[float, float] = (10.0, 6.0),
    ) -> None:
        if dpi < self.DPI_TOI_THIEU:
            raise LoiCauHinhBieuDoError(
                f"Do phan giai dpi={dpi} nho hon muc toi thieu {self.DPI_TOI_THIEU}."
            )
        if not tieu_de.strip():
            raise LoiCauHinhBieuDoError("Tieu de bieu do khong duoc de trong.")
        if not ten_tep.strip():
            raise LoiCauHinhBieuDoError("Ten tep bieu do khong duoc de trong.")

        ten_tep_chuan = ten_tep.strip()
        if not ten_tep_chuan.lower().endswith(".png"):
            ten_tep_chuan = f"{ten_tep_chuan}.png"

        self._tieu_de = tieu_de.strip()
        self._nhan_truc_x = nhan_truc_x.strip()
        self._nhan_truc_y = nhan_truc_y.strip()
        self._ten_tep = ten_tep_chuan
        self._cot_bat_buoc = list(cot_bat_buoc)
        self._dpi = int(dpi)
        self._kich_thuoc = kich_thuoc

    @property
    def tieu_de(self) -> str:
        """Tra ve tieu de cua bieu do.

        Tra ve:
            Chuoi tieu de bieu do.
        """
        return self._tieu_de

    @property
    def ten_tep(self) -> str:
        """Tra ve ten tep PNG dau ra.

        Tra ve:
            Chuoi ten tep co duoi .png.
        """
        return self._ten_tep

    @property
    def dpi(self) -> int:
        """Tra ve do phan giai dpi khi xuat anh.

        Tra ve:
            So nguyen do phan giai dpi.
        """
        return self._dpi

    @property
    def cot_bat_buoc(self) -> list[str]:
        """Tra ve ban sao danh sach cac cot bat buoc.

        Tra ve:
            Danh sach ten cot bat buoc.
        """
        return list(self._cot_bat_buoc)

    def __repr__(self) -> str:
        """Tra ve bieu dien chuoi phuc vu go loi.

        Tra ve:
            Chuoi mo ta ten lop, ten tep va dpi.
        """
        return (
            f"{self.__class__.__name__}("
            f"ten_tep={self._ten_tep!r}, dpi={self._dpi})"
        )

    def __eq__(self, other: object) -> bool:
        """So sanh hai doi tuong bieu do theo cau hinh chinh.

        Tham so:
            other: doi tuong can so sanh.

        Tra ve:
            True neu cung lop va cung cau hinh, nguoc lai False.
        """
        if type(self) is not type(other):
            return False
        assert isinstance(other, BieuDoCoSo)
        return (
            self._ten_tep == other._ten_tep
            and self._tieu_de == other._tieu_de
            and self._dpi == other._dpi
            and self._cot_bat_buoc == other._cot_bat_buoc
        )

    @staticmethod
    def kiem_tra_du_lieu(df: pd.DataFrame, cot_bat_buoc: list[str]) -> None:
        """Kiem tra tinh hop le cua bang du lieu truoc khi ve bieu do.

        Tham so:
            df: bang du lieu dau vao.
            cot_bat_buoc: danh sach ten cot bat buoc phai ton tai va co du lieu.

        Ngoai le:
            BangRongError: khi bang du lieu khong co dong nao.
            ThieuCotError: khi thieu mot hoac nhieu cot trong `cot_bat_buoc`.
            CotToanThieuError: khi mot cot bat buoc chi toan gia tri NaN.
        """
        if df.empty:
            raise BangRongError("Bang du lieu rong, khong the ve bieu do.")

        cot_thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]
        if cot_thieu:
            danh_sach = ", ".join(cot_thieu)
            raise ThieuCotError(f"Bang du lieu thieu cot bat buoc: {danh_sach}.")

        for cot in cot_bat_buoc:
            if df[cot].isna().all():
                raise CotToanThieuError(
                    f"Cot bat buoc '{cot}' chi chua toan gia tri thieu."
                )

    def _tao_khung_hinh(self) -> tuple[Figure, Axes]:
        """Khoi tao Figure va Axes theo kich thuoc va dpi da cau hinh.

        Tra ve:
            Cap doi tuong (Figure, Axes) san sang de ve.
        """
        fig = Figure(figsize=self._kich_thuoc, dpi=self._dpi)
        FigureCanvasAgg(fig)
        ax = fig.add_subplot(1, 1, 1)
        return fig, ax

    def _dinh_dang_truc(self, ax: Axes, truc_luoi: str = "y") -> None:
        """Ap dung tieu de, nhan truc va luoi nen chuan cho truc bieu do.

        Tham so:
            ax: doi tuong Axes can dinh dang.
            truc_luoi: truc hien thi luoi ('y', 'x', hoac 'both').
        """
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#CBD5E1")
        ax.spines["bottom"].set_color("#CBD5E1")
        ax.tick_params(colors="#334155")

        ax.set_title(
            self._tieu_de, fontsize=12.5, fontweight="bold", color="#0F172A", pad=12
        )
        ax.set_xlabel(self._nhan_truc_x, fontsize=10.5, color="#334155")
        ax.set_ylabel(self._nhan_truc_y, fontsize=10.5, color="#334155")

        if truc_luoi == "x":
            ax.grid(axis="x", linestyle="--", color=self.MAU_LUOI, alpha=0.55)
            ax.grid(axis="y", visible=False)
        elif truc_luoi == "both":
            ax.grid(True, linestyle="--", color=self.MAU_LUOI, alpha=0.45)
        else:
            ax.grid(axis="y", linestyle="--", color=self.MAU_LUOI, alpha=0.55)
            ax.grid(axis="x", visible=False)

    def _luu_hinh(self, fig: Figure, thu_muc_ra: str | Path) -> Path:
        """Luu bieu do ra tep PNG va giai phong bo nho Figure.

        Tham so:
            fig: doi tuong Figure da ve xong.
            thu_muc_ra: thu muc dich de luu tep PNG.

        Tra ve:
            Duong dan Path toi tep PNG da luu.
        """
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        duong_dan = thu_muc / self._ten_tep
        fig.savefig(duong_dan, dpi=self._dpi, bbox_inches="tight")
        fig.clear()
        return duong_dan

    @abstractmethod
    def ve(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> Path:
        """Ve bieu do tu bang du lieu va luu thanh tep PNG.

        Tham so:
            df: bang du lieu da lam sach.
            thu_muc_ra: thu muc dich de luu tep hinh anh.

        Tra ve:
            Duong dan Path toi tep PNG da tao.
        """


class BieuDoSoSanhNhom(BieuDoCoSo):
    """Bieu do cot so sanh mot chi so tong hop giua cac nhom.

    Tham so:
        cot_nhom: ten cot dung de phan nhom.
        cot_gia_tri: ten cot chua gia tri so can tong hop.
        tieu_de: tieu de bieu do.
        nhan_truc_x: nhan truc hoanh kem don vi.
        nhan_truc_y: nhan truc tung kem don vi.
        ten_tep: ten tep PNG dau ra.
        phep_tong_hop: phep tong hop ('sum', 'mean', 'median', 'count').
        top_n: so nhom dung dau can giu lai, hoac None de lay tat ca.
        he_so_chia: he so quy doi don vi (duong), mac dinh 1.0.
        ngang: True de ve bieu do cot ngang, False de ve cot dung.
        nhan_chu_giai: nhan hien thi trong chu giai.
        dpi: do phan giai anh xuat ra, toi thieu 150.
        kich_thuoc: cap chieu rong va chieu cao tinh bang inch.

    Ngoai le:
        LoiCauHinhBieuDoError: khi phep tong hop khong hop le hoac he so chia <= 0.
    """

    PHEP_TONG_HOP_HOP_LE: tuple[str, ...] = ("sum", "mean", "median", "count")

    def __init__(
        self,
        cot_nhom: str,
        cot_gia_tri: str,
        tieu_de: str,
        nhan_truc_x: str,
        nhan_truc_y: str,
        ten_tep: str,
        phep_tong_hop: str = "sum",
        top_n: int | None = None,
        he_so_chia: float = 1.0,
        ngang: bool = False,
        nhan_chu_giai: str = "Gia tri",
        dpi: int = 150,
        kich_thuoc: tuple[float, float] = (10.0, 6.0),
    ) -> None:
        if phep_tong_hop not in self.PHEP_TONG_HOP_HOP_LE:
            raise LoiCauHinhBieuDoError(
                f"Phep tong hop '{phep_tong_hop}' khong nam trong "
                f"{self.PHEP_TONG_HOP_HOP_LE}."
            )
        if he_so_chia <= 0:
            raise LoiCauHinhBieuDoError("He so chia don vi phai lon hon 0.")
        if top_n is not None and top_n <= 0:
            raise LoiCauHinhBieuDoError("top_n phai la so nguyen duong.")

        super().__init__(
            tieu_de=tieu_de,
            nhan_truc_x=nhan_truc_x,
            nhan_truc_y=nhan_truc_y,
            ten_tep=ten_tep,
            cot_bat_buoc=[cot_nhom, cot_gia_tri],
            dpi=dpi,
            kich_thuoc=kich_thuoc,
        )
        self._cot_nhom = cot_nhom
        self._cot_gia_tri = cot_gia_tri
        self._phep_tong_hop = phep_tong_hop
        self._top_n = top_n
        self._he_so_chia = float(he_so_chia)
        self._ngang = ngang
        self._nhan_chu_giai = nhan_chu_giai.strip() or "Gia tri"

    def ve(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> Path:
        """Tong hop so lieu theo nhom, ve bieu do cot va luu tep PNG.

        Tham so:
            df: bang du lieu da lam sach.
            thu_muc_ra: thu muc dich de luu tep PNG.

        Tra ve:
            Duong dan Path toi tep PNG da tao.

        Ngoai le:
            BangRongError: khi bang du lieu rong.
            ThieuCotError: khi thieu cot nhom hoac cot gia tri.
            CotToanThieuError: khi cot bat buoc chi chua toan gia tri thieu.
        """
        self.kiem_tra_du_lieu(df, self._cot_bat_buoc)

        du_lieu_so = pd.to_numeric(df[self._cot_gia_tri], errors="coerce")
        if du_lieu_so.isna().all():
            raise CotToanThieuError(
                f"Cot gia tri '{self._cot_gia_tri}' khong co gia tri so hop le."
            )

        bang_tam = pd.DataFrame({
            self._cot_nhom: df[self._cot_nhom],
            self._cot_gia_tri: du_lieu_so,
        }).dropna(subset=[self._cot_nhom, self._cot_gia_tri])

        if bang_tam.empty:
            raise CotToanThieuError(
                f"Khong con dong hop le cho cap cot "
                f"({self._cot_nhom}, {self._cot_gia_tri})."
            )

        nhom = (
            bang_tam.groupby(self._cot_nhom, as_index=True)[self._cot_gia_tri]
            .agg(self._phep_tong_hop)
            .div(self._he_so_chia)
            .sort_values(ascending=False)
        )
        if self._top_n is not None:
            nhom = nhom.head(self._top_n)

        fig, ax = self._tao_khung_hinh()
        nhan = [str(x) for x in nhom.index]
        gia_tri = nhom.to_numpy(dtype=float)
        gia_tri_lon_nhat = float(gia_tri.max())
        mau_cot = [
            self.MAU_NOI_BAT if float(v) == gia_tri_lon_nhat else self.MAU_CHINH
            for v in gia_tri
        ]

        if self._ngang:
            nhan_dao = nhan[::-1]
            gia_tri_dao = gia_tri[::-1]
            mau_cot_dao = mau_cot[::-1]
            cac_cot = ax.barh(
                nhan_dao,
                gia_tri_dao,
                color=mau_cot_dao,
                edgecolor="white",
                linewidth=0.6,
            )
            if float(gia_tri_dao.min()) >= 0:
                ax.set_xlim(
                    left=0,
                    right=gia_tri_lon_nhat * 1.13 if gia_tri_lon_nhat > 0 else 1.0,
                )
            self._dinh_dang_truc(ax, truc_luoi="x")
            for thanh, gt in zip(cac_cot, gia_tri_dao):
                rong = thanh.get_width()
                la_max = float(gt) == gia_tri_lon_nhat
                ax.text(
                    rong,
                    thanh.get_y() + thanh.get_height() / 2,
                    f" {rong:,.2f}",
                    va="center",
                    ha="left",
                    fontsize=9 if la_max else 8.5,
                    fontweight="bold" if la_max else "normal",
                    color="#92400E" if la_max else "#334155",
                )
        else:
            cac_cot = ax.bar(
                nhan,
                gia_tri,
                color=mau_cot,
                edgecolor="white",
                linewidth=0.6,
                width=0.58,
            )
            if float(gia_tri.min()) >= 0:
                ax.set_ylim(
                    bottom=0,
                    top=gia_tri_lon_nhat * 1.13 if gia_tri_lon_nhat > 0 else 1.0,
                )
            self._dinh_dang_truc(ax, truc_luoi="y")
            ax.tick_params(axis="x", rotation=15)
            for thanh, gt in zip(cac_cot, gia_tri):
                cao = thanh.get_height()
                la_max = float(gt) == gia_tri_lon_nhat
                ax.text(
                    thanh.get_x() + thanh.get_width() / 2,
                    cao,
                    f"{cao:,.2f}",
                    va="bottom",
                    ha="center",
                    fontsize=9.5 if la_max else 9,
                    fontweight="bold" if la_max else "normal",
                    color="#92400E" if la_max else "#334155",
                )

        chu_giai = [
            Patch(facecolor=self.MAU_NOI_BAT, label="Gia tri cao nhat"),
            Patch(facecolor=self.MAU_CHINH, label=self._nhan_chu_giai),
        ]
        ax.legend(
            handles=chu_giai,
            loc="best",
            frameon=True,
            facecolor="white",
            edgecolor="#E2E8F0",
        )
        return self._luu_hinh(fig, thu_muc_ra)


class BieuDoPhanBo(BieuDoCoSo):
    """Bieu do phan bo gia tri theo tan suat hoac bieu do hop theo nhom.

    Tham so:
        cot_gia_tri: ten cot so can khao sat phan bo.
        tieu_de: tieu de bieu do.
        nhan_truc_x: nhan truc hoanh kem don vi.
        nhan_truc_y: nhan truc tung kem don vi.
        ten_tep: ten tep PNG dau ra.
        cot_nhom: ten cot nhom de ve boxplot so sanh, hoac None de ve histogram.
        so_khoang: so khoang chia cho histogram khi `cot_nhom` la None.
        moc_tham_chieu: gia tri duong tham chieu (vi du 0 ngay), hoac None.
        nhan_moc: nhan chu giai cho duong tham chieu.
        dpi: do phan giai anh xuat ra, toi thieu 150.
        kich_thuoc: cap chieu rong va chieu cao tinh bang inch.

    Ngoai le:
        LoiCauHinhBieuDoError: khi so khoang chia <= 0.
    """

    def __init__(
        self,
        cot_gia_tri: str,
        tieu_de: str,
        nhan_truc_x: str,
        nhan_truc_y: str,
        ten_tep: str,
        cot_nhom: str | None = None,
        so_khoang: int = 20,
        moc_tham_chieu: float | None = 0.0,
        nhan_moc: str = "Dung han (0 ngay)",
        dpi: int = 150,
        kich_thuoc: tuple[float, float] = (10.0, 6.0),
    ) -> None:
        if so_khoang <= 0:
            raise LoiCauHinhBieuDoError("So khoang chia histogram phai lon hon 0.")

        cot_bat_buoc = [cot_gia_tri]
        if cot_nhom is not None:
            cot_bat_buoc.append(cot_nhom)

        super().__init__(
            tieu_de=tieu_de,
            nhan_truc_x=nhan_truc_x,
            nhan_truc_y=nhan_truc_y,
            ten_tep=ten_tep,
            cot_bat_buoc=cot_bat_buoc,
            dpi=dpi,
            kich_thuoc=kich_thuoc,
        )
        self._cot_gia_tri = cot_gia_tri
        self._cot_nhom = cot_nhom
        self._so_khoang = int(so_khoang)
        self._moc_tham_chieu = moc_tham_chieu
        self._nhan_moc = nhan_moc.strip() or "Moc tham chieu"

    def ve(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> Path:
        """Ve bieu do phan bo gia tri va luu thanh tep PNG.

        Tham so:
            df: bang du lieu da lam sach.
            thu_muc_ra: thu muc dich de luu tep PNG.

        Tra ve:
            Duong dan Path toi tep PNG da tao.

        Ngoai le:
            BangRongError: khi bang du lieu rong.
            ThieuCotError: khi thieu cot bat buoc.
            CotToanThieuError: khi cot gia tri hoac cot nhom toan gia tri thieu.
        """
        self.kiem_tra_du_lieu(df, self._cot_bat_buoc)

        du_lieu_so = pd.to_numeric(df[self._cot_gia_tri], errors="coerce")
        if du_lieu_so.isna().all():
            raise CotToanThieuError(
                f"Cot '{self._cot_gia_tri}' khong co gia tri so hop le."
            )

        fig, ax = self._tao_khung_hinh()

        if self._cot_nhom is not None:
            bang_tam = pd.DataFrame({
                self._cot_nhom: df[self._cot_nhom],
                self._cot_gia_tri: du_lieu_so,
            }).dropna(subset=[self._cot_nhom, self._cot_gia_tri])

            if bang_tam.empty:
                raise CotToanThieuError(
                    f"Khong co du lieu hop le cho '{self._cot_gia_tri}' theo nhom."
                )

            cac_nhom = sorted(bang_tam[self._cot_nhom].astype(str).unique())
            chuoi_nhom = bang_tam[self._cot_nhom].astype(str)
            du_lieu_hop = [
                bang_tam.loc[chuoi_nhom == ten, self._cot_gia_tri].to_numpy(dtype=float)
                for ten in cac_nhom
            ]
            bp = ax.boxplot(
                du_lieu_hop,
                tick_labels=cac_nhom,
                showmeans=True,
                patch_artist=True,
                medianprops={"color": self.MAU_NHAN_MANH, "linewidth": 2.0},
                meanprops={
                    "marker": "^",
                    "markerfacecolor": self.MAU_NAVY,
                    "markeredgecolor": "white",
                    "markersize": 7.5,
                },
                whiskerprops={"color": "#475569", "linewidth": 1.2},
                capprops={"color": "#475569", "linewidth": 1.2},
            )
            for idx, hop in enumerate(bp["boxes"]):
                mau = self.MAU_NHOM_HOP[idx % len(self.MAU_NHOM_HOP)]
                hop.set_facecolor(to_rgba(mau, 0.35))
                hop.set_edgecolor(mau)
                hop.set_linewidth(1.5)
            ax.plot([], [], color=self.MAU_NHAN_MANH, linewidth=2.0, label="Trung vi")
            ax.plot(
                [], [], marker="^", linestyle="None", color=self.MAU_NAVY, label="Trung binh"
            )
            if self._moc_tham_chieu is not None:
                ax.axhline(
                    self._moc_tham_chieu,
                    color="#334155",
                    linestyle="--",
                    linewidth=1.1,
                    label=self._nhan_moc,
                )
            ax.tick_params(axis="x", rotation=15)
        else:
            gia_tri = du_lieu_so.dropna().to_numpy(dtype=float)
            ax.hist(
                gia_tri,
                bins=self._so_khoang,
                color=self.MAU_CHINH,
                edgecolor="white",
                alpha=0.85,
                label="Tan suat",
            )
            ax.axvline(
                float(gia_tri.mean()),
                color=self.MAU_NOI_BAT,
                linestyle="--",
                linewidth=1.6,
                label=f"Trung binh ({gia_tri.mean():.2f})",
            )
            trung_vi = float(pd.Series(gia_tri).median())
            ax.axvline(
                trung_vi,
                color=self.MAU_NHAN_MANH,
                linestyle="-.",
                linewidth=1.6,
                label=f"Trung vi ({trung_vi:.2f})",
            )
            ax.set_ylim(bottom=0)

        self._dinh_dang_truc(ax, truc_luoi="y")
        ax.legend(loc="best", frameon=True, facecolor="white", edgecolor="#E2E8F0")
        return self._luu_hinh(fig, thu_muc_ra)


class BieuDoChuoiThoiGian(BieuDoCoSo):
    """Bieu do duong theo doi bien dong chi so theo ky thoi gian.

    Tham so:
        cot_thoi_gian: ten cot chua moc ngay gio.
        cot_gia_tri: ten cot chua chi so can tong hop theo ky.
        tieu_de: tieu de bieu do.
        nhan_truc_x: nhan truc hoanh kem don vi.
        nhan_truc_y: nhan truc tung kem don vi.
        ten_tep: ten tep PNG dau ra.
        tan_suat: ma ky thoi gian ('D', 'W', 'M', 'Q', 'Y').
        he_so_chia: he so quy doi don vi (duong), mac dinh 1.0.
        cua_so_truot: so ky cua duong trung binh truot, mac dinh 3.
        nhan_chu_giai: nhan cho duong du lieu chinh.
        dpi: do phan giai anh xuat ra, toi thieu 150.
        kich_thuoc: cap chieu rong va chieu cao tinh bang inch.

    Ngoai le:
        LoiCauHinhBieuDoError: khi tan suat khong hop le, he so chia <= 0 hoac
            cua so truot <= 0.
    """

    TAN_SUAT_HOP_LE: tuple[str, ...] = ("D", "W", "M", "Q", "Y")

    def __init__(
        self,
        cot_thoi_gian: str,
        cot_gia_tri: str,
        tieu_de: str,
        nhan_truc_x: str,
        nhan_truc_y: str,
        ten_tep: str,
        tan_suat: str = "M",
        he_so_chia: float = 1.0,
        cua_so_truot: int = 3,
        nhan_chu_giai: str = "Gia tri theo ky",
        dpi: int = 150,
        kich_thuoc: tuple[float, float] = (11.0, 6.0),
    ) -> None:
        if tan_suat not in self.TAN_SUAT_HOP_LE:
            raise LoiCauHinhBieuDoError(
                f"Tan suat '{tan_suat}' khong nam trong {self.TAN_SUAT_HOP_LE}."
            )
        if he_so_chia <= 0:
            raise LoiCauHinhBieuDoError("He so chia don vi phai lon hon 0.")
        if cua_so_truot <= 0:
            raise LoiCauHinhBieuDoError("Cua so truot phai lon hon 0.")

        super().__init__(
            tieu_de=tieu_de,
            nhan_truc_x=nhan_truc_x,
            nhan_truc_y=nhan_truc_y,
            ten_tep=ten_tep,
            cot_bat_buoc=[cot_thoi_gian, cot_gia_tri],
            dpi=dpi,
            kich_thuoc=kich_thuoc,
        )
        self._cot_thoi_gian = cot_thoi_gian
        self._cot_gia_tri = cot_gia_tri
        self._tan_suat = tan_suat
        self._he_so_chia = float(he_so_chia)
        self._cua_so_truot = int(cua_so_truot)
        self._nhan_chu_giai = nhan_chu_giai.strip() or "Gia tri theo ky"

    def ve(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> Path:
        """Tong hop chi so theo ky thoi gian, ve bieu do duong va luu PNG.

        Tham so:
            df: bang du lieu da lam sach.
            thu_muc_ra: thu muc dich de luu tep PNG.

        Tra ve:
            Duong dan Path toi tep PNG da tao.

        Ngoai le:
            BangRongError: khi bang du lieu rong.
            ThieuCotError: khi thieu cot thoi gian hoac cot gia tri.
            CotToanThieuError: khi khong co moc thoi gian hoac gia tri so hop le.
        """
        self.kiem_tra_du_lieu(df, self._cot_bat_buoc)

        moc_thoi_gian = pd.to_datetime(
            df[self._cot_thoi_gian], format="mixed", errors="coerce"
        )
        if moc_thoi_gian.isna().all():
            raise CotToanThieuError(
                f"Cot thoi gian '{self._cot_thoi_gian}' khong co gia tri ngay hop le."
            )

        du_lieu_so = pd.to_numeric(df[self._cot_gia_tri], errors="coerce")
        if du_lieu_so.isna().all():
            raise CotToanThieuError(
                f"Cot gia tri '{self._cot_gia_tri}' khong co gia tri so hop le."
            )

        bang_tam = pd.DataFrame({
            "ky": moc_thoi_gian,
            "gia_tri": du_lieu_so,
        }).dropna()

        if bang_tam.empty:
            raise CotToanThieuError(
                "Khong con dong hop le sau khi loc ngay gio va gia tri."
            )

        bang_tam["moc_ky"] = (
            bang_tam["ky"].dt.to_period(self._tan_suat).dt.to_timestamp()
        )
        chuoi = (
            bang_tam.groupby("moc_ky", as_index=True)["gia_tri"]
            .sum()
            .div(self._he_so_chia)
            .sort_index()
        )

        fig, ax = self._tao_khung_hinh()
        y_gia_tri = chuoi.to_numpy(dtype=float)
        ax.plot(
            chuoi.index,
            y_gia_tri,
            marker="o",
            markersize=6.0,
            markerfacecolor=self.MAU_NAVY,
            markeredgecolor="white",
            markeredgewidth=0.9,
            linewidth=2.2,
            color=self.MAU_NAVY,
            label=self._nhan_chu_giai,
        )
        if float(chuoi.min()) >= 0:
            ax.fill_between(
                chuoi.index,
                0,
                y_gia_tri,
                color=self.MAU_NAVY,
                alpha=0.08,
            )

        if len(chuoi) >= self._cua_so_truot:
            trung_binh_truot = chuoi.rolling(window=self._cua_so_truot).mean()
            ax.plot(
                trung_binh_truot.index,
                trung_binh_truot.to_numpy(dtype=float),
                linestyle="--",
                linewidth=2.0,
                color=self.MAU_NOI_BAT,
                label=f"Trung binh truot {self._cua_so_truot} ky",
            )

        if float(chuoi.min()) >= 0:
            ax.set_ylim(bottom=0)

        self._dinh_dang_truc(ax, truc_luoi="y")
        ax.tick_params(axis="x", rotation=30)
        ax.legend(loc="best", frameon=True, facecolor="white", edgecolor="#E2E8F0")
        return self._luu_hinh(fig, thu_muc_ra)


class BieuDoTuongQuan(BieuDoCoSo):
    """Bieu do phan tan the hien tuong quan giua hai chi so theo nhom.

    Tham so:
        cot_x: ten cot chi so tren truc hoanh.
        cot_y: ten cot chi so tren truc tung.
        cot_nhom: ten cot dung de gom nhom (vi du danh muc san pham).
        tieu_de: tieu de bieu do.
        nhan_truc_x: nhan truc hoanh kem don vi.
        nhan_truc_y: nhan truc tung kem don vi.
        ten_tep: ten tep PNG dau ra.
        cot_trung_gian: ten cot gom nhom trung gian de lay `max` cho `cot_x`
            nham tranh nhan lap luot xem theo dong don hang, hoac None.
        cot_loc_co_log: ten cot boolean loc cac dong co du lieu log, hoac None.
        he_so_chia_x: he so quy doi don vi truc hoanh (duong).
        he_so_chia_y: he so quy doi don vi truc tung (duong).
        so_nhan_noi_bat: so diem noi bat duoc gan nhan ten tren bieu do.
        dpi: do phan giai anh xuat ra, toi thieu 150.
        kich_thuoc: cap chieu rong va chieu cao tinh bang inch.

    Ngoai le:
        LoiCauHinhBieuDoError: khi he so chia <= 0 hoac so nhan < 0.
    """

    def __init__(
        self,
        cot_x: str,
        cot_y: str,
        cot_nhom: str,
        tieu_de: str,
        nhan_truc_x: str,
        nhan_truc_y: str,
        ten_tep: str,
        cot_trung_gian: str | None = None,
        cot_loc_co_log: str | None = None,
        he_so_chia_x: float = 1.0,
        he_so_chia_y: float = 1.0,
        so_nhan_noi_bat: int = 5,
        dpi: int = 150,
        kich_thuoc: tuple[float, float] = (10.0, 6.0),
    ) -> None:
        if he_so_chia_x <= 0 or he_so_chia_y <= 0:
            raise LoiCauHinhBieuDoError("He so chia truc X va Y phai lon hon 0.")
        if so_nhan_noi_bat < 0:
            raise LoiCauHinhBieuDoError("So nhan noi bat khong duoc am.")

        cot_bat_buoc = [cot_x, cot_y, cot_nhom]
        if cot_trung_gian is not None:
            cot_bat_buoc.append(cot_trung_gian)

        super().__init__(
            tieu_de=tieu_de,
            nhan_truc_x=nhan_truc_x,
            nhan_truc_y=nhan_truc_y,
            ten_tep=ten_tep,
            cot_bat_buoc=cot_bat_buoc,
            dpi=dpi,
            kich_thuoc=kich_thuoc,
        )
        self._cot_x = cot_x
        self._cot_y = cot_y
        self._cot_nhom = cot_nhom
        self._cot_trung_gian = cot_trung_gian
        self._cot_loc_co_log = cot_loc_co_log
        self._he_so_chia_x = float(he_so_chia_x)
        self._he_so_chia_y = float(he_so_chia_y)
        self._so_nhan_noi_bat = int(so_nhan_noi_bat)

    def ve(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> Path:
        """Tong hop theo nhom, ve bieu do phan tan kem duong xu huong va luu PNG.

        Tham so:
            df: bang du lieu da lam sach.
            thu_muc_ra: thu muc dich de luu tep PNG.

        Tra ve:
            Duong dan Path toi tep PNG da tao.

        Ngoai le:
            BangRongError: khi bang du lieu rong.
            ThieuCotError: khi thieu cot bat buoc.
            CotToanThieuError: khi khong con du lieu so hop le de ve.
        """
        self.kiem_tra_du_lieu(df, self._cot_bat_buoc)

        du_lieu = df
        if (
            self._cot_loc_co_log is not None
            and self._cot_loc_co_log in df.columns
        ):
            co_log = df[self._cot_loc_co_log].fillna(False).astype(bool)
            if bool(co_log.any()):
                du_lieu = df.loc[co_log]

        cot_x_so = pd.to_numeric(du_lieu[self._cot_x], errors="coerce")
        cot_y_so = pd.to_numeric(du_lieu[self._cot_y], errors="coerce")
        if cot_x_so.isna().all():
            raise CotToanThieuError(
                f"Cot '{self._cot_x}' khong co gia tri so hop le."
            )
        if cot_y_so.isna().all():
            raise CotToanThieuError(
                f"Cot '{self._cot_y}' khong co gia tri so hop le."
            )

        bang_tam = pd.DataFrame({
            self._cot_nhom: du_lieu[self._cot_nhom],
            self._cot_x: cot_x_so,
            self._cot_y: cot_y_so,
        })
        if self._cot_trung_gian is not None:
            bang_tam[self._cot_trung_gian] = du_lieu[self._cot_trung_gian]
            bang_tam = bang_tam.dropna(
                subset=[self._cot_nhom, self._cot_trung_gian, self._cot_x, self._cot_y]
            )
            if bang_tam.empty:
                raise CotToanThieuError(
                    "Khong con dong hop le de ve bieu do tuong quan."
                )
            bang_sp = bang_tam.groupby(
                [self._cot_trung_gian, self._cot_nhom], as_index=False
            ).agg(
                gia_tri_x=(self._cot_x, "max"),
                gia_tri_y=(self._cot_y, "sum"),
            )
            bang_nhom = bang_sp.groupby(self._cot_nhom, as_index=False).agg(
                gia_tri_x=("gia_tri_x", "sum"),
                gia_tri_y=("gia_tri_y", "sum"),
            )
        else:
            bang_tam = bang_tam.dropna(subset=[self._cot_nhom, self._cot_x, self._cot_y])
            if bang_tam.empty:
                raise CotToanThieuError(
                    "Khong con dong hop le de ve bieu do tuong quan."
                )
            bang_nhom = bang_tam.groupby(self._cot_nhom, as_index=False).agg(
                gia_tri_x=(self._cot_x, "sum"),
                gia_tri_y=(self._cot_y, "sum"),
            )

        x = bang_nhom["gia_tri_x"].to_numpy(dtype=float) / self._he_so_chia_x
        y = bang_nhom["gia_tri_y"].to_numpy(dtype=float) / self._he_so_chia_y

        fig, ax = self._tao_khung_hinh()
        y_max = float(y.max()) if y.size > 0 else 0.0
        mau_diem = [
            self.MAU_NOI_BAT if float(v) == y_max else self.MAU_CHINH for v in y
        ]
        kich_thuoc_diem = [100 if float(v) == y_max else 75 for v in y]
        ax.scatter(
            x,
            y,
            s=kich_thuoc_diem,
            color=mau_diem,
            edgecolors="white",
            linewidths=0.9,
            alpha=0.9,
            zorder=3,
            label="Danh muc san pham",
        )

        if x.size >= 2 and float(np.std(x)) > 0 and float(np.std(y)) > 0:
            he_so_r = float(np.corrcoef(x, y)[0, 1])
            he_so_a, he_so_b = np.polyfit(x, y, 1)
            x_min, x_max = float(x.min()), float(x.max())
            x_line = np.linspace(x_min, x_max, 50)
            ax.plot(
                x_line,
                he_so_a * x_line + he_so_b,
                linestyle="--",
                linewidth=2.0,
                color=self.MAU_NHAN_MANH,
                label=f"Duong xu huong (r = {he_so_r:.2f})",
            )

        if self._so_nhan_noi_bat > 0 and len(bang_nhom) > 0:
            x_chuan = x / (float(x.max()) if float(x.max()) > 0 else 1.0)
            y_chuan = y / (float(y.max()) if float(y.max()) > 0 else 1.0)
            chi_so_noi_bat = np.argsort(-(x_chuan + y_chuan))[: self._so_nhan_noi_bat]
            for idx in chi_so_noi_bat:
                ten_nhom = str(bang_nhom.iloc[int(idx)][self._cot_nhom])
                ax.annotate(
                    ten_nhom,
                    (float(x[int(idx)]), float(y[int(idx)])),
                    textcoords="offset points",
                    xytext=(5, 5),
                    fontsize=8.5,
                    color="#0F172A",
                )

        if float(x.min()) >= 0:
            ax.set_xlim(left=0)
        if float(y.min()) >= 0:
            ax.set_ylim(bottom=0)

        self._dinh_dang_truc(ax, truc_luoi="both")
        ax.legend(loc="best", frameon=True, facecolor="white", edgecolor="#E2E8F0")
        return self._luu_hinh(fig, thu_muc_ra)


class BoVeBieuDo:
    """Lop dieu phoi ve tap hop cac bieu do theo quan he chua (composition).

    Tham so:
        danh_sach_bieu_do: danh sach cac doi tuong ke thua `BieuDoCoSo`.
        cot_ngay_thuc_te: ten cot so ngay giao hang thuc te.
        cot_ngay_du_kien: ten cot so ngay giao hang du kien.
        cot_do_tre: ten cot do tre giao hang tinh bang ngay.

    Ngoai le:
        LoiCauHinhBieuDoError: khi danh sach rong hoac chua doi tuong sai kieu.
    """

    def __init__(
        self,
        danh_sach_bieu_do: list[BieuDoCoSo],
        cot_ngay_thuc_te: str = "so_ngay_giao_thuc_te",
        cot_ngay_du_kien: str = "so_ngay_giao_du_kien",
        cot_do_tre: str = "do_tre_ngay",
    ) -> None:
        if not danh_sach_bieu_do:
            raise LoiCauHinhBieuDoError("Danh sach bieu do khong duoc rong.")
        for phan_tu in danh_sach_bieu_do:
            if not isinstance(phan_tu, BieuDoCoSo):
                raise LoiCauHinhBieuDoError(
                    "Moi phan tu trong BoVeBieuDo phai ke thua BieuDoCoSo."
                )

        self._danh_sach_bieu_do = list(danh_sach_bieu_do)
        self._cot_ngay_thuc_te = cot_ngay_thuc_te
        self._cot_ngay_du_kien = cot_ngay_du_kien
        self._cot_do_tre = cot_do_tre

    @property
    def danh_sach_bieu_do(self) -> list[BieuDoCoSo]:
        """Tra ve ban sao danh sach cac bieu do dang quan ly.

        Tra ve:
            Danh sach cac doi tuong `BieuDoCoSo`.
        """
        return list(self._danh_sach_bieu_do)

    def __len__(self) -> int:
        """Tra ve so luong bieu do trong bo ve.

        Tra ve:
            So nguyen la so luong bieu do.
        """
        return len(self._danh_sach_bieu_do)

    def __getitem__(self, chi_so: int) -> BieuDoCoSo:
        """Truy cap mot bieu do theo chi so.

        Tham so:
            chi_so: vi tri cua bieu do trong danh sach.

        Tra ve:
            Doi tuong `BieuDoCoSo` tai vi tri `chi_so`.
        """
        return self._danh_sach_bieu_do[chi_so]

    def __repr__(self) -> str:
        """Tra ve mo ta chuoi cua `BoVeBieuDo`.

        Tra ve:
            Chuoi the hien so luong bieu do dang quan ly.
        """
        return f"BoVeBieuDo(so_bieu_do={len(self._danh_sach_bieu_do)})"

    @classmethod
    def mac_dinh(cls, cau_hinh: dict[str, object] | None = None) -> "BoVeBieuDo":
        """Tao `BoVeBieuDo` mac dinh phuc vu 3 cau hoi phan tich DataCo Global.

        Tham so:
            cau_hinh: tu dien tuy chon chua `dpi`, `top_danh_muc` hoac ten cot.

        Tra ve:
            Doi tuong `BoVeBieuDo` gom 4 bieu do chuan.
        """
        tham_so = cau_hinh or {}
        dpi = int(tham_so.get("dpi", 150))  # type: ignore[arg-type]
        top_danh_muc = int(tham_so.get("top_danh_muc", 10))  # type: ignore[arg-type]

        cot_phan_khuc = str(tham_so.get("cot_phan_khuc", "phan_khuc_khach_hang"))
        cot_danh_muc = str(tham_so.get("cot_danh_muc", "ten_danh_muc"))
        cot_doanh_thu = str(tham_so.get("cot_doanh_thu", "doanh_thu_thuc"))
        cot_van_chuyen = str(tham_so.get("cot_van_chuyen", "hinh_thuc_giao_hang"))
        cot_ngay_dat = str(tham_so.get("cot_ngay_dat", "ngay_dat_hang"))
        cot_ngay_thuc_te = str(
            tham_so.get("cot_ngay_thuc_te", "so_ngay_giao_thuc_te")
        )
        cot_ngay_du_kien = str(
            tham_so.get("cot_ngay_du_kien", "so_ngay_giao_du_kien")
        )
        cot_do_tre = str(tham_so.get("cot_do_tre", "do_tre_ngay"))
        cot_luot_xem = str(tham_so.get("cot_luot_xem", "tong_luot_xem_sp"))
        cot_san_pham = str(tham_so.get("cot_san_pham", "ten_san_pham"))
        cot_co_log = str(tham_so.get("cot_co_log", "co_du_lieu_nhat_ky"))

        danh_sach: list[BieuDoCoSo] = [
            BieuDoSoSanhNhom(
                cot_nhom=cot_phan_khuc,
                cot_gia_tri=cot_doanh_thu,
                tieu_de="Doanh thu theo phan khuc khach hang",
                nhan_truc_x="Phan khuc khach hang",
                nhan_truc_y="Tong doanh thu (trieu USD)",
                ten_tep="h1_doanh_thu_theo_phan_khuc.png",
                phep_tong_hop="sum",
                he_so_chia=1e6,
                nhan_chu_giai="Tong doanh thu (trieu USD)",
                dpi=dpi,
            ),
            BieuDoSoSanhNhom(
                cot_nhom=cot_danh_muc,
                cot_gia_tri=cot_doanh_thu,
                tieu_de=f"Top {top_danh_muc} danh muc san pham theo doanh thu",
                nhan_truc_x="Tong doanh thu (trieu USD)",
                nhan_truc_y="Danh muc san pham",
                ten_tep="h2_top_danh_muc_ban_chay.png",
                phep_tong_hop="sum",
                top_n=top_danh_muc,
                he_so_chia=1e6,
                ngang=True,
                nhan_chu_giai="Tong doanh thu (trieu USD)",
                dpi=dpi,
            ),
            BieuDoPhanBo(
                cot_gia_tri=cot_do_tre,
                cot_nhom=cot_van_chuyen,
                tieu_de="Phan bo do tre giao hang theo phuong thuc van chuyen",
                nhan_truc_x="Phuong thuc van chuyen",
                nhan_truc_y="Do tre giao hang (ngay)",
                ten_tep="h3_phan_bo_do_tre_giao_hang.png",
                moc_tham_chieu=0.0,
                nhan_moc="Dung han (0 ngay)",
                dpi=dpi,
            ),
            BieuDoChuoiThoiGian(
                cot_thoi_gian=cot_ngay_dat,
                cot_gia_tri=cot_doanh_thu,
                tieu_de="Bien dong doanh thu theo thang",
                nhan_truc_x="Thoi gian (thang)",
                nhan_truc_y="Tong doanh thu (trieu USD)",
                ten_tep="h4_bien_dong_doanh_thu_theo_thoi_gian.png",
                tan_suat="M",
                he_so_chia=1e6,
                cua_so_truot=3,
                nhan_chu_giai="Doanh thu thang (trieu USD)",
                dpi=dpi,
            ),
            BieuDoTuongQuan(
                cot_x=cot_luot_xem,
                cot_y=cot_doanh_thu,
                cot_nhom=cot_danh_muc,
                tieu_de="Tuong quan luot xem web va doanh thu theo danh muc",
                nhan_truc_x="Tong luot xem web (nghin luot)",
                nhan_truc_y="Tong doanh thu thuc (trieu USD)",
                ten_tep="h5_tuong_quan_truy_cap_doanh_thu.png",
                cot_trung_gian=cot_san_pham,
                cot_loc_co_log=cot_co_log,
                he_so_chia_x=1e3,
                he_so_chia_y=1e6,
                so_nhan_noi_bat=5,
                dpi=dpi,
            ),
        ]
        return cls(
            danh_sach_bieu_do=danh_sach,
            cot_ngay_thuc_te=cot_ngay_thuc_te,
            cot_ngay_du_kien=cot_ngay_du_kien,
            cot_do_tre=cot_do_tre,
        )

    def _chuan_bi_du_lieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tao ban sao an toan va bo sung cot do tre neu chua ton tai.

        Tham so:
            df: bang du lieu dau vao.

        Tra ve:
            Bang du lieu ban sao da san sang de ve.

        Ngoai le:
            BangRongError: khi bang du lieu rong.
        """
        if df.empty:
            raise BangRongError("Bang du lieu rong, khong the ve bieu do.")

        df_ve = df.copy()
        if (
            self._cot_do_tre not in df_ve.columns
            and self._cot_ngay_thuc_te in df_ve.columns
            and self._cot_ngay_du_kien in df_ve.columns
        ):
            thuc_te = pd.to_numeric(df_ve[self._cot_ngay_thuc_te], errors="coerce")
            du_kien = pd.to_numeric(df_ve[self._cot_ngay_du_kien], errors="coerce")
            df_ve[self._cot_do_tre] = thuc_te - du_kien
        return df_ve

    def ve_tat_ca(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
        """Ve lan luot tat ca cac bieu do trong bo va luu vao thu muc dich.

        Tham so:
            df: bang du lieu da lam sach.
            thu_muc_ra: thu muc dich de luu cac tep PNG.

        Tra ve:
            Danh sach duong dan Path toi cac tep PNG da tao.
        """
        df_ve = self._chuan_bi_du_lieu(df)
        ket_qua: list[Path] = []
        for bieu_do in self._danh_sach_bieu_do:
            duong_dan = bieu_do.ve(df_ve, thu_muc_ra)
            ket_qua.append(duong_dan)
        return ket_qua


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve toan bo bieu do ket qua tu bang du lieu da lam sach.

    Tham so:
        df: bang du lieu da lam sach.
        thu_muc_ra: thu muc dich de luu cac tep bieu do PNG.

    Tra ve:
        Danh sach duong dan Path toi cac tep PNG da tao.

    Ngoai le:
        BangRongError: khi bang du lieu rong.
        ThieuCotError: khi bang du lieu thieu cot bat buoc.
        CotToanThieuError: khi mot cot bat buoc chi toan gia tri thieu.
    """
    bo_ve = BoVeBieuDo.mac_dinh()
    return bo_ve.ve_tat_ca(df, thu_muc_ra)
