"""Mo-dun dinh nghia lop truu tuong va cac lop ve bieu do cho du an."""

from abc import ABC, abstractmethod
from pathlib import Path

from matplotlib.axes import Axes
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
import pandas as pd

try:
    from .lop_co_so import BangRongError, LoiDuAn, ThieuCotError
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

    def _dinh_dang_truc(self, ax: Axes) -> None:
        """Ap dung tieu de, nhan truc va luoi nen chuan cho truc bieu do.

        Tham so:
            ax: doi tuong Axes can dinh dang.
        """
        ax.set_title(self._tieu_de, fontsize=12, fontweight="bold", pad=12)
        ax.set_xlabel(self._nhan_truc_x, fontsize=10)
        ax.set_ylabel(self._nhan_truc_y, fontsize=10)
        ax.grid(axis="y", linestyle="--", alpha=0.4)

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
