"""Diem vao chay 4 giai doan (nap -> lam-sach -> phan-tich -> bieu-do) DataCo."""
from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import json
import logging
from pathlib import Path
import platform
import random
import sys
import time
from typing import Any

import numpy as np
import pandas as pd

GOC_KHO = Path(__file__).resolve().parent
if str(GOC_KHO / "src") not in sys.path:
    sys.path.insert(0, str(GOC_KHO / "src"))

from chuoi_cung_ung import (  # noqa: E402
    lam_sach,
    nap_du_lieu,
    thong_ke_lam_sach,
    ve_bieu_do,
)
from chuoi_cung_ung.cau_hinh import CauHinh  # noqa: E402
from chuoi_cung_ung.lop_co_so import (  # noqa: E402
    BangRongError,
    LoiDuAn,
    NguonLoiError,
    ThieuCotError,
)
from chuoi_cung_ung.phan_tich import (  # noqa: E402
    BoTongHop,
    ChiSoThongKe,
    TraLoiCauHoi,
    doc_cau_hinh_tam,
)

try:
    from chuoi_cung_ung.lam_sach import BoLamSach, HopNhatNguon  # noqa: E402
except ImportError:
    BoLamSach = None  # type: ignore[assignment,misc]
    HopNhatNguon = None  # type: ignore[assignment,misc]


MA_THOAT_THANH_CONG = 0
MA_THOAT_LOI_HE_THONG = 1
MA_THOAT_LOI_DU_LIEU = 2
MA_THOAT_LOI_PHAN_TICH = 3

BON_GIAI_DOAN: tuple[str, ...] = ("nap", "lam-sach", "phan-tich", "bieu-do")
LUA_CHON_GIAI_DOAN: tuple[str, ...] = (*BON_GIAI_DOAN, "tat-ca")

THU_MUC_KET_QUA = GOC_KHO / "ket_qua"
THU_MUC_PROCESSED = GOC_KHO / "data" / "processed"
TEN_THU_MUC_BANG = "bang"
TEN_THU_MUC_HINH = "hinh"

KHOA_THONG_KE_LAM_SACH: tuple[str, ...] = (
    "gia_tri_thieu",
    "ban_ghi_trung",
    "kieu_sai",
    "danh_muc_chuan_hoa",
)


def _chuan_hoa_gia_tri_json(gia_tri: Any) -> Any:
    """Chuyen doi cac kieu numpy/pandas/Path/datetime ve kieu chuan JSON."""
    if gia_tri is None or gia_tri is pd.NaT:
        return None
    if isinstance(gia_tri, dict):
        return {str(k): _chuan_hoa_gia_tri_json(v) for k, v in gia_tri.items()}
    if isinstance(gia_tri, (list, tuple, set, frozenset)):
        return [_chuan_hoa_gia_tri_json(x) for x in gia_tri]
    if isinstance(gia_tri, np.ndarray):
        return [_chuan_hoa_gia_tri_json(x) for x in gia_tri.tolist()]
    if isinstance(gia_tri, pd.DataFrame):
        return _chuan_hoa_gia_tri_json(gia_tri.to_dict(orient="records"))
    if isinstance(gia_tri, pd.Series):
        return _chuan_hoa_gia_tri_json(gia_tri.to_dict())
    if isinstance(gia_tri, Path):
        return gia_tri.as_posix()
    if isinstance(gia_tri, (bool, np.bool_)):
        return bool(gia_tri)
    if isinstance(gia_tri, (int, np.integer)):
        return int(gia_tri)
    if isinstance(gia_tri, (float, np.floating)):
        return float(gia_tri) if np.isfinite(gia_tri) else None
    if isinstance(gia_tri, (datetime, pd.Timestamp)):
        return gia_tri.isoformat()
    return gia_tri


class DinhDangGonGang(logging.Formatter):
    """Dinh dang log gon cho stderr, giu traceback day du o tep log."""

    def format(self, record: logging.LogRecord) -> str:
        """Dinh dang ban ghi log khong kem traceback.

        Tham so:
            record: ban ghi log can dinh dang.

        Tra ve:
            Chuoi log da dinh dang gon de in ra stderr.
        """
        ban_sao = copy.copy(record)
        ban_sao.exc_info = None
        ban_sao.exc_text = None
        ban_sao.stack_info = None
        return super().format(ban_sao)


class GhiTomTat:
    """Ghi cac bang CSV ket qua va tep tom_tat.json."""

    def __init__(
        self,
        thu_muc_ket_qua: str | Path = THU_MUC_KET_QUA,
        logger: logging.Logger | None = None,
    ) -> None:
        """Khoi tao bo ghi tom tat."""
        self.thu_muc_ket_qua = Path(thu_muc_ket_qua)
        self.thu_muc_bang = self.thu_muc_ket_qua / TEN_THU_MUC_BANG
        self.thu_muc_hinh = self.thu_muc_ket_qua / TEN_THU_MUC_HINH
        self.duong_dan_json = self.thu_muc_ket_qua / "tom_tat.json"
        self._logger = logger or logging.getLogger("dieu_phoi_4_giai_doan")

    def chuan_bi_thu_muc(self) -> None:
        """Tao ket_qua/, ket_qua/bang/ va ket_qua/hinh/ neu chua ton tai.

        Tra ve:
            Khong tra ve gia tri.
        """
        self.thu_muc_ket_qua.mkdir(parents=True, exist_ok=True)
        self.thu_muc_bang.mkdir(parents=True, exist_ok=True)
        self.thu_muc_hinh.mkdir(parents=True, exist_ok=True)

    def ghi_bang_csv(self, cac_bang: dict[str, pd.DataFrame]) -> dict[str, Path]:
        """Xuat tung bang tong hop ra ket_qua/bang/<ten_bang>.csv.

        Tham so:
            cac_bang: tu dien anh xa ten bang sang DataFrame ket qua.

        Tra ve:
            Tu dien anh xa ten bang sang duong dan tep CSV da ghi.
        """
        self.chuan_bi_thu_muc()
        tep_da_ghi: dict[str, Path] = {}
        for ten_bang, bang in cac_bang.items():
            duong_dan = self.thu_muc_bang / f"{ten_bang}.csv"
            giu_index = bang.index.name is not None or not isinstance(
                bang.index, pd.RangeIndex
            )
            bang.to_csv(duong_dan, index=giu_index, encoding="utf-8-sig")
            tep_da_ghi[ten_bang] = duong_dan
            self._logger.info("Da ghi bang CSV: %s (%d dong)", duong_dan, len(bang))
        return tep_da_ghi

    def ghi_tom_tat_json(self, noi_dung: dict[str, Any]) -> Path:
        """Ghi ket_qua/tom_tat.json (UTF-8).

        Tham so:
            noi_dung: tu dien ket qua tong hop dung khuon Mục 5.4.

        Tra ve:
            Duong dan tep JSON da ghi.
        """
        self.chuan_bi_thu_muc()
        payload = _chuan_hoa_gia_tri_json(noi_dung)
        with self.duong_dan_json.open(mode="w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        self._logger.info("Da ghi tep tom tat JSON: %s", self.duong_dan_json)
        return self.duong_dan_json


class DieuPhoi4GiaiDoan:
    """Dieu phoi 4 giai doan: nap -> lam-sach -> phan-tich -> bieu-do."""

    def __init__(
        self,
        duong_dan_cau_hinh: str | Path = GOC_KHO / "cau_hinh.yaml",
        thu_muc_ket_qua: str | Path = THU_MUC_KET_QUA,
    ) -> None:
        """Khoi tao pipeline va logger ghi vao ket_qua/nhat_ky.log."""
        self.duong_dan_cau_hinh = Path(duong_dan_cau_hinh)
        self.thu_muc_ket_qua = Path(thu_muc_ket_qua)
        self.logger = self._thiet_lap_logger()
        self.ghi_tom_tat = GhiTomTat(
            thu_muc_ket_qua=self.thu_muc_ket_qua, logger=self.logger
        )
        self.cau_hinh: dict[str, Any] = {}
        self.cac_tep_nguon: list[tuple[str, Path]] = []
        self.df_tho: pd.DataFrame = pd.DataFrame()
        self.df_nhat_ky_tho: pd.DataFrame | None = None
        self.df_sach: pd.DataFrame = pd.DataFrame()
        self.thong_ke_lam_sach: dict[str, int] = {}
        self.ket_qua: dict[str, Any] = {}
        self.cac_tep_bang: dict[str, Path] = {}
        self.cac_hinh: list[Path] = []

    def _thiet_lap_logger(self) -> logging.Logger:
        """Ghi log chi tiet ra ket_qua/nhat_ky.log, canh bao/loi ra stderr."""
        self.thu_muc_ket_qua.mkdir(parents=True, exist_ok=True)
        logger = logging.getLogger(f"chuoi_cung_ung.4gd.{id(self)}")
        logger.setLevel(logging.INFO)
        logger.propagate = False
        logger.handlers.clear()

        dinh_dang = "%(asctime)s | %(levelname)s | %(message)s"
        dinh_dang_ngay = "%Y-%m-%d %H:%M:%S"

        luong_loi = logging.StreamHandler(sys.stderr)
        luong_loi.setLevel(logging.WARNING)
        luong_loi.setFormatter(DinhDangGonGang(dinh_dang, datefmt=dinh_dang_ngay))
        logger.addHandler(luong_loi)

        luong_tep = logging.FileHandler(
            self.thu_muc_ket_qua / "nhat_ky.log", mode="w", encoding="utf-8"
        )
        luong_tep.setFormatter(logging.Formatter(dinh_dang, datefmt=dinh_dang_ngay))
        logger.addHandler(luong_tep)
        return logger

    def dong_logger(self) -> None:
        """Dong cac handler de giai phong tep log.

        Tra ve:
            Khong tra ve gia tri.
        """
        for handler in list(self.logger.handlers):
            handler.flush()
            handler.close()
            self.logger.removeHandler(handler)

    def tai_cau_hinh(self) -> dict[str, Any]:
        """Tai cau hinh tu tep YAML.

        Tra ve:
            Tu dien cau hinh duoc doc tu `cau_hinh.yaml`.

        Ngoai le:
            NguonLoiError: khi tep cau hinh khong ton tai hoac khong doc duoc.
            LoiDuAn: khi noi dung cau hinh khong hop le.
        """
        self.logger.info("Dang tai cau hinh tu: %s", self.duong_dan_cau_hinh)
        self.cau_hinh = doc_cau_hinh_tam(self.duong_dan_cau_hinh)
        return self.cau_hinh

    def _dat_seed(self) -> int | None:
        """Dat seed tu cau hinh cho random va numpy."""
        seed = self.cau_hinh.get("seed")
        if isinstance(seed, int) and not isinstance(seed, bool):
            random.seed(seed)
            np.random.seed(seed)
            return seed
        return None

    def _chuan_hoa_duong_dan(self, raw_path: str | Path) -> Path:
        """Chuyen duong dan tuong doi thanh duong dan tuyet doi tinh tu GOC_KHO."""
        p = Path(raw_path)
        return p if p.is_absolute() else (GOC_KHO / p)

    def _tuong_doi(self, duong_dan: Path) -> str:
        """Doi duong dan thanh dang tuong doi (posix) tinh tu goc kho."""
        try:
            return Path(duong_dan).resolve().relative_to(GOC_KHO).as_posix()
        except ValueError:
            return Path(duong_dan).as_posix()

    def _lay_danh_sach_nguon(self) -> list[tuple[str, Path]]:
        """Trich danh sach (ten_nguon, duong_dan_tep) tu nguon_du_lieu trong cau hinh."""
        nguon = self.cau_hinh.get("nguon_du_lieu")
        ket_qua: list[tuple[str, Path]] = []

        if isinstance(nguon, list):
            for idx, muc in enumerate(nguon):
                if isinstance(muc, dict) and muc.get("duong_dan"):
                    ten = str(muc.get("ten") or f"nguon_{idx}")
                    ket_qua.append((ten, self._chuan_hoa_duong_dan(muc["duong_dan"])))
                elif isinstance(muc, (str, Path)):
                    ket_qua.append((f"nguon_{idx}", self._chuan_hoa_duong_dan(muc)))
        elif isinstance(nguon, dict):
            for ten, val in nguon.items():
                if isinstance(val, dict) and val.get("duong_dan"):
                    ket_qua.append((str(ten), self._chuan_hoa_duong_dan(val["duong_dan"])))
                elif isinstance(val, (str, Path)):
                    ket_qua.append((str(ten), self._chuan_hoa_duong_dan(val)))
        elif isinstance(nguon, (str, Path)):
            ket_qua.append(("don_hang", self._chuan_hoa_duong_dan(nguon)))

        if not ket_qua:
            raise NguonLoiError(
                f"{self.duong_dan_cau_hinh.name}: khong tim thay nguon_du_lieu."
            )
        return ket_qua

    def _doc_tep_du_lieu(self, tep: Path) -> pd.DataFrame:
        """Doc mot tep CSV/JSON qua nap_du_lieu(duong_dan) dung 1 tham so."""
        if not tep.exists() or not tep.is_file():
            raise NguonLoiError(f"Khong tim thay tep du lieu: {tep}")
        return nap_du_lieu(tep)

    @staticmethod
    def _la_nhat_ky(ten: str, tep: Path, df: pd.DataFrame) -> bool:
        """Nhan dien bang nhat ky truy cap."""
        ten_chuan = f"{ten} {tep.stem}".lower()
        if "nhat" in ten_chuan or "log" in ten_chuan or "access" in ten_chuan:
            return True
        cot = set(df.columns)
        return {"url", "Date"}.issubset(cot) or {"duong_dan", "thoi_diem"}.issubset(cot)

    def giai_doan_nap(self) -> pd.DataFrame:
        """Giai doan 1: Nap du lieu don hang va nhat ky truy cap.

        Tra ve:
            Bang du lieu don hang tho da nap.

        Ngoai le:
            NguonLoiError: khi thieu hoac khong doc duoc tep nguon.
            BangRongError: khi bang don hang tho sau khi nap bi rong.
        """
        self.cac_tep_nguon = self._lay_danh_sach_nguon()
        self.logger.info("[nap] Bat dau, so nguon=%d", len(self.cac_tep_nguon))

        df_don_hang: pd.DataFrame | None = None
        df_nhat_ky: pd.DataFrame | None = None

        for ten, tep in self.cac_tep_nguon:
            df_tam = self._doc_tep_du_lieu(tep)
            if df_tam is None or df_tam.empty:
                continue
            if self._la_nhat_ky(ten, tep, df_tam):
                df_nhat_ky = df_tam
            elif df_don_hang is None:
                df_don_hang = df_tam
            else:
                df_nhat_ky = df_tam

        if df_don_hang is None or df_don_hang.empty:
            raise BangRongError("Du lieu don hang sau khi nap rong, khong the tiep tuc.")

        self.df_tho = df_don_hang
        self.df_nhat_ky_tho = df_nhat_ky
        self.logger.info(
            "[nap] Xong: don_hang=(%d dong, %d cot), nhat_ky=%s",
            len(self.df_tho),
            len(self.df_tho.columns),
            f"({len(self.df_nhat_ky_tho)} dong, {len(self.df_nhat_ky_tho.columns)} cot)"
            if self.df_nhat_ky_tho is not None
            else "None",
        )
        return self.df_tho

    def _tao_bo_lam_sach(self) -> Any | None:
        """Khoi tao BoLamSach tu CauHinh neu kha dung."""
        if BoLamSach is None:
            return None
        cau_hinh_obj = CauHinh.tu_tep_yaml(self.duong_dan_cau_hinh)
        return BoLamSach.tu_cau_hinh(cau_hinh_obj)

    def giai_doan_lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Giai doan 2: Lam sach va hop nhat 2 nguon, ghi data/processed/du_lieu_sach.csv.

        Tham so:
            df: bang du lieu don hang tho.

        Tra ve:
            Bang du lieu sach (va da hop nhat neu co nhat ky truy cap).

        Ngoai le:
            BangRongError: khi du lieu dau vao hoac sau lam sach bi rong.
            LoiDuAn: khi thieu cau hinh hoac bo hop nhat nguon.
        """
        if df is None or df.empty:
            raise BangRongError("Du lieu dau vao khau lam sach dang rong.")
        self.logger.info("[lam-sach] Bat dau, dong vao=%d", len(df))

        bo_ls = self._tao_bo_lam_sach()
        da_hop_nhat = False

        if self.df_nhat_ky_tho is not None and not self.df_nhat_ky_tho.empty:
            if bo_ls is not None and hasattr(bo_ls, "xu_ly_va_hop_nhat"):
                df_sach = bo_ls.xu_ly_va_hop_nhat(df, self.df_nhat_ky_tho)
                da_hop_nhat = True
                if hasattr(bo_ls, "thong_ke_theo_nguon"):
                    tk_dh = bo_ls.thong_ke_theo_nguon.get("don_hang")
                    if isinstance(tk_dh, dict):
                        self.thong_ke_lam_sach = {
                            k: int(tk_dh.get(k, 0)) for k in KHOA_THONG_KE_LAM_SACH
                        }
            elif HopNhatNguon is not None:
                dh_sach = lam_sach(df)
                nk_sach = lam_sach(self.df_nhat_ky_tho)
                cau_hinh_hn = (
                    self.cau_hinh.get("lam_sach", {}).get("hop_nhat")
                    or self.cau_hinh.get("hop_nhat")
                )
                if not isinstance(cau_hinh_hn, dict):
                    raise LoiDuAn("Thieu cau hinh hop_nhat trong cau_hinh.yaml.")
                df_sach = HopNhatNguon(cau_hinh_hn).hop_nhat(dh_sach, nk_sach)
                da_hop_nhat = True
            else:
                raise LoiDuAn("Khong co bo hop nhat nguon kha dung.")
        else:
            df_sach = lam_sach(df)

        if df_sach is None or df_sach.empty:
            raise BangRongError("Du lieu rong sau buoc lam sach.")

        if not self.thong_ke_lam_sach:
            try:
                tk = thong_ke_lam_sach(df, df_sach)
                if isinstance(tk, dict):
                    self.thong_ke_lam_sach = {
                        k: int(tk.get(k, 0)) for k in KHOA_THONG_KE_LAM_SACH
                    }
            except Exception as exc:
                self.logger.warning("Bo qua thong_ke_lam_sach: %s", exc)

        if not self.thong_ke_lam_sach:
            self.thong_ke_lam_sach = {k: 0 for k in KHOA_THONG_KE_LAM_SACH}

        self.df_sach = df_sach
        THU_MUC_PROCESSED.mkdir(parents=True, exist_ok=True)
        df_sach.to_csv(
            THU_MUC_PROCESSED / "du_lieu_sach.csv", index=False, encoding="utf-8-sig"
        )
        self.logger.info(
            "[lam-sach] Xong: dong ra=%d, so cot=%d, da_hop_nhat=%s",
            len(df_sach),
            len(df_sach.columns),
            da_hop_nhat,
        )
        return self.df_sach

    def giai_doan_phan_tich(self, df: pd.DataFrame) -> dict[str, Any]:
        """Giai doan 3: Tong hop bang, tra loi cau hoi, ghi CSV.

        Tham so:
            df: bang du lieu da lam sach.

        Tra ve:
            Tu dien cac chi so ket qua phan tich.

        Ngoai le:
            BangRongError: khi bang du lieu dau vao rong.
            ThieuCotError: khi thieu cot bat buoc cho phan tich.
        """
        if df is None or df.empty:
            raise BangRongError("Du lieu dau vao khau phan tich dang rong.")
        self.logger.info("[phan-tich] Bat dau, dong vao=%d", len(df))

        bo_tong_hop = BoTongHop(self.cau_hinh)
        chi_so_tk = ChiSoThongKe(bo_tong_hop=bo_tong_hop, cau_hinh=self.cau_hinh)
        tra_loi = TraLoiCauHoi(
            bo_tong_hop=bo_tong_hop,
            chi_so_thong_ke=chi_so_tk,
            cau_hinh=self.cau_hinh,
        )

        tra_loi.giai_dap(df)
        self.ket_qua = dict(tra_loi.ket_qua)
        self.cac_tep_bang = self.ghi_tom_tat.ghi_bang_csv(tra_loi.bang_chi_tiet)
        self.logger.info(
            "[phan-tich] Xong: tao %d bang va %d chi so.",
            len(self.cac_tep_bang),
            len(self.ket_qua),
        )
        return self.ket_qua

    def giai_doan_bieu_do(self, df: pd.DataFrame) -> list[Path]:
        """Giai doan 4: Goi ve_bieu_do(df_sach, ket_qua/hinh) dung 2 tham so.

        Tham so:
            df: bang du lieu da lam sach.

        Tra ve:
            Danh sach duong dan cac tep PNG bieu do da xuat.

        Ngoai le:
            BangRongError: khi bang du lieu dau vao rong.
            ThieuCotError: khi thieu cot bat buoc de ve bieu do.
        """
        if df is None or df.empty:
            raise BangRongError("Du lieu dau vao khau bieu do dang rong.")
        self.logger.info("[bieu-do] Bat dau, dong vao=%d", len(df))
        thu_muc_hinh = self.thu_muc_ket_qua / TEN_THU_MUC_HINH
        thu_muc_hinh.mkdir(parents=True, exist_ok=True)
        kq = ve_bieu_do(df, thu_muc_hinh)
        self.cac_hinh = [Path(p) for p in kq] if kq else sorted(thu_muc_hinh.glob("*.png"))
        self.logger.info(
            "[bieu-do] Xong: da ve %d hinh vao %s", len(self.cac_hinh), thu_muc_hinh
        )
        return self.cac_hinh

    def _ghi_tom_tat(self, thoi_gian_giay: float) -> Path:
        """Ghi ket_qua/tom_tat.json."""
        hinh_hien_co = (
            self.cac_hinh
            if self.cac_hinh
            else sorted((self.thu_muc_ket_qua / TEN_THU_MUC_HINH).glob("*.png"))
        )
        noi_dung: dict[str, Any] = {
            "nhom": self.cau_hinh.get("nhom"),
            "thanh_vien": self.cau_hinh.get("thanh_vien"),
            "cau_hoi": self.cau_hinh.get("cau_hoi"),
            "nguon_du_lieu": _chuan_hoa_gia_tri_json(self.cau_hinh.get("nguon_du_lieu")),
            "so_dong_tho": int(len(self.df_tho)),
            "so_dong_sach": int(len(self.df_sach)),
            "thong_ke_lam_sach": self.thong_ke_lam_sach,
            "ket_qua": self.ket_qua,
            "bang": [self._tuong_doi(Path(v)) for v in self.cac_tep_bang.values()],
            "hinh": [self._tuong_doi(Path(p)) for p in hinh_hien_co],
            "seed": self.cau_hinh.get("seed"),
            "phien_ban_python": platform.python_version(),
            "thoi_gian_chay_giay": round(float(thoi_gian_giay), 3),
        }
        return self.ghi_tom_tat.ghi_tom_tat_json(noi_dung)

    @staticmethod
    def chuoi_can_chay(giai_doan: str) -> tuple[str, ...]:
        """Xac dinh thu tu cac giai doan can chay trong 4 giai doan.

        Tham so:
            giai_doan: ten giai doan ('nap', 'lam-sach', 'phan-tich', 'bieu-do', 'tat-ca').

        Tra ve:
            Tuple ten cac giai doan can thuc thi theo thu tu.
        """
        if giai_doan == "tat-ca":
            return BON_GIAI_DOAN
        return BON_GIAI_DOAN[: BON_GIAI_DOAN.index(giai_doan) + 1]

    def chay(self, giai_doan: str = "tat-ca") -> int:
        """Chay 4 giai doan theo lua chon va tra ve ma thoat.

        Tham so:
            giai_doan: ten giai doan can chay, mac dinh 'tat-ca'.

        Tra ve:
            Ma thoat chuong trinh (0 neu thanh cong, khac 0 neu co loi).
        """
        bat_dau = time.perf_counter()
        if giai_doan not in LUA_CHON_GIAI_DOAN:
            self.logger.error("Gia tri --giai-doan khong hop le: %r", giai_doan)
            self.dong_logger()
            return MA_THOAT_LOI_HE_THONG
        if not self.logger.handlers:
            self.logger = self._thiet_lap_logger()

        can_in = set(BON_GIAI_DOAN) if giai_doan == "tat-ca" else {giai_doan}
        try:
            self.tai_cau_hinh()
            self._dat_seed()
            chuoi = self.chuoi_can_chay(giai_doan)

            for ten in chuoi:
                if ten == "nap":
                    self.giai_doan_nap()
                elif ten == "lam-sach":
                    self.giai_doan_lam_sach(self.df_tho)
                elif ten == "phan-tich":
                    self.giai_doan_phan_tich(self.df_sach)
                elif ten == "bieu-do":
                    self.giai_doan_bieu_do(self.df_sach)

                if ten in can_in:
                    sys.stdout.write(f"[xong] {ten}\n")
                    sys.stdout.flush()

            if "phan-tich" in chuoi or "bieu-do" in chuoi:
                self._ghi_tom_tat(time.perf_counter() - bat_dau)
            return MA_THOAT_THANH_CONG
        except (BangRongError, ThieuCotError, NguonLoiError) as exc:
            self.logger.error("Loi du lieu (%s): %s", type(exc).__name__, exc)
            return MA_THOAT_LOI_DU_LIEU
        except LoiDuAn as exc:
            self.logger.error("Loi phan tich du lieu (%s): %s", type(exc).__name__, exc)
            return MA_THOAT_LOI_PHAN_TICH
        except Exception as exc:
            self.logger.error(
                "Loi he thong (%s): %s", type(exc).__name__, exc, exc_info=True
            )
            return MA_THOAT_LOI_HE_THONG
        finally:
            self.dong_logger()


def xay_dung_parser() -> argparse.ArgumentParser:
    """Khoi tao bo phan tich tham so CLI cho chay.py.

    Tra ve:
        Doi tuong ArgumentParser da cau hinh `--giai-doan` va `--cau-hinh`.
    """
    parser = argparse.ArgumentParser(
        description="Chay 4 giai doan (nap, lam-sach, phan-tich, bieu-do) cho DataCo."
    )
    parser.add_argument(
        "--giai-doan",
        type=str,
        choices=LUA_CHON_GIAI_DOAN,
        default="tat-ca",
        help="Giai doan can chay: nap, lam-sach, phan-tich, bieu-do, tat-ca.",
    )
    parser.add_argument(
        "--cau-hinh",
        type=str,
        default="cau_hinh.yaml",
        help="Duong dan toi tep cau hinh YAML (mac dinh: cau_hinh.yaml).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Ham diem vao chinh cua chuong trinh.

    Tham so:
        argv: danh sach tham so dong lenh tuy chon (mac dinh lay tu sys.argv).

    Tra ve:
        Ma thoat chuong trinh (0 neu thanh cong, khac 0 neu co loi).
    """
    args = xay_dung_parser().parse_args(argv)
    dieu_phoi = DieuPhoi4GiaiDoan(duong_dan_cau_hinh=GOC_KHO / args.cau_hinh)
    return dieu_phoi.chay(giai_doan=args.giai_doan)


if __name__ == "__main__":
    sys.exit(main())