from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import logging
from pathlib import Path
import sys
from typing import Any
import numpy as np
import pandas as pd

try:
    from chuoi_cung_ung.lop_co_so import LoiDuAn, LoiDuLieuRong, LoiPhanTich
except ImportError:
    class LoiDuAn(Exception):
        """Ngoai le co so cua du an."""

    class LoiPhanTich(LoiDuAn):
        """Ngoai le trong qua trinh tong hop va phan tich."""

    class LoiDuLieuRong(LoiPhanTich):
        """Ngoai le khi du lieu dau vao rong."""

try:
    from chuoi_cung_ung.phan_tich import (
        CAU_HINH_MAC_DINH,
        BoTongHop,
        ChiSoThongKe,
        TraLoiCauHoi,
        doc_cau_hinh_tam,
        tong_hop,
        tra_loi_cau_hoi,
    )
except ImportError:
    from phan_tich import (  # type: ignore[no-redef]
        CAU_HINH_MAC_DINH,
        BoTongHop,
        ChiSoThongKe,
        TraLoiCauHoi,
        doc_cau_hinh_tam,
        tong_hop,
        tra_loi_cau_hoi,
    )

try:
    from chuoi_cung_ung.lam_sach import lam_sach as _ham_lam_sach
except ImportError:
    _ham_lam_sach = None

try:
    from chuoi_cung_ung.nap import nap_du_lieu as _ham_nap_du_lieu
except ImportError:
    _ham_nap_du_lieu = None

try:
    from chuoi_cung_ung.bieu_do import ve_bieu_do as _ham_ve_bieu_do
except ImportError:
    _ham_ve_bieu_do = None


MA_THOAT_THANH_CONG = 0
MA_THOAT_LOI_DU_LIEU = 2
MA_THOAT_LOI_PHAN_TICH = 3
MA_THOAT_LOI_HE_THONG = 1


def _chuan_hoa_gia_tri_json(gia_tri: Any) -> Any:
    """Chuyen doi cac kieu numpy/pandas/Path ve kieu chuan JSON."""
    if isinstance(gia_tri, dict):
        return {str(k): _chuan_hoa_gia_tri_json(v) for k, v in gia_tri.items()}
    if isinstance(gia_tri, (list, tuple)):
        return [_chuan_hoa_gia_tri_json(x) for x in gia_tri]
    if isinstance(gia_tri, Path):
        return str(gia_tri)
    if isinstance(gia_tri, (np.integer,)):
        return int(gia_tri)
    if isinstance(gia_tri, (np.floating, float)):
        return None if np.isnan(gia_tri) or np.isinf(gia_tri) else float(gia_tri)
    if isinstance(gia_tri, (np.bool_, bool)):
        return bool(gia_tri)
    if isinstance(gia_tri, pd.Timestamp):
        return gia_tri.isoformat()
    if gia_tri is None or (isinstance(gia_tri, float) and np.isnan(gia_tri)):
        return None
    return gia_tri


class GhiTomTat:
    """Ghi ket qua tom tat JSON, cac bang CSV va nhat ky chay pipeline."""

    def __init__(
        self,
        thu_muc_ket_qua: str | Path = "ket_qua",
        logger: logging.Logger | None = None,
    ) -> None:
        self.thu_muc_ket_qua = Path(thu_muc_ket_qua)
        self.thu_muc_bang = self.thu_muc_ket_qua / "bang"
        self.duong_dan_json = self.thu_muc_ket_qua / "tom_tat.json"
        self.duong_dan_nhat_ky = self.thu_muc_ket_qua / "nhat_ky.log"
        self._logger = logger or logging.getLogger("dieu_phoi_pipeline")

    def chuan_bi_thu_muc(self) -> None:
        """Tao thu muc ket_qua va ket_qua/bang neu chua ton tai."""
        self.thu_muc_ket_qua.mkdir(parents=True, exist_ok=True)
        self.thu_muc_bang.mkdir(parents=True, exist_ok=True)

    def ghi_bang_csv(self, cac_bang: dict[str, pd.DataFrame]) -> dict[str, Path]:
        """Xuat tung bang tong hop ra ket_qua/bang/<ten_bang>.csv."""
        self.chuan_bi_thu_muc()
        tep_da_ghi: dict[str, Path] = {}
        for ten_bang, bang in cac_bang.items():
            duong_dan = self.thu_muc_bang / f"{ten_bang}.csv"
            # Bang pivot co index ten danh muc/van chuyen can giu index neu ten cot index None
            giu_index = bang.index.name is not None or not isinstance(
                bang.index, pd.RangeIndex
            )
            bang.to_csv(duong_dan, index=giu_index, encoding="utf-8-sig")
            tep_da_ghi[ten_bang] = duong_dan
            self._logger.info("Da ghi bang CSV: %s (%d dong)", duong_dan, len(bang))
        return tep_da_ghi

    def ghi_tom_tat_json(
        self,
        ket_qua_cau_hoi: dict[str, Any],
        thong_ke_cot_loi: dict[str, Any] | None = None,
        si_so_dong: int = 0,
        duong_dan_dau_vao: str | Path | None = None,
    ) -> Path:
        """Ghi ket_qua/tom_tat.json voi khoa 'ket_qua' va thong tin dieu phoi."""
        self.chuan_bi_thu_muc()
        noi_dung_ket_qua = (
            ket_qua_cau_hoi["ket_qua"]
            if "ket_qua" in ket_qua_cau_hoi and isinstance(ket_qua_cau_hoi["ket_qua"], dict)
            else ket_qua_cau_hoi
        )
        payload = {
            "thoi_diem_cap_nhat": datetime.now(timezone.utc).isoformat(),
            "so_dong_phan_tich": int(si_so_dong),
            "nguon_du_lieu": str(duong_dan_dau_vao) if duong_dan_dau_vao else None,
            "ket_qua": _chuan_hoa_gia_tri_json(noi_dung_ket_qua),
            "chi_so_thong_ke": _chuan_hoa_gia_tri_json(thong_ke_cot_loi or {}),
        }
        with self.duong_dan_json.open(mode="w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        self._logger.info("Da ghi tep tom tat JSON: %s", self.duong_dan_json)
        return self.duong_dan_json


class DieuPhoiPipeline:
    """Dieu phoi 5 giai doan: cau hinh -> nap -> lam sach -> phan tich -> xuat & truc quan."""

    def __init__(
        self,
        duong_dan_cau_hinh: str | Path = "cau_hinh.yaml",
        thu_muc_ket_qua: str | Path = "ket_qua",
        ve_bieu_do_flag: bool = False,
    ) -> None:
        self.duong_dan_cau_hinh = Path(duong_dan_cau_hinh)
        self.thu_muc_ket_qua = Path(thu_muc_ket_qua)
        self.ve_bieu_do_flag = ve_bieu_do_flag
        self.logger = self._thiet_lap_logger()
        self.ghi_tom_tat = GhiTomTat(
            thu_muc_ket_qua=self.thu_muc_ket_qua, logger=self.logger
        )
        self.cau_hinh: dict[str, object] = {}
        self.df_raw: pd.DataFrame = pd.DataFrame()
        self.df_sach: pd.DataFrame = pd.DataFrame()
        self.cac_bang: dict[str, pd.DataFrame] = {}
        self.ket_qua: dict[str, Any] = {}

    def _thiet_lap_logger(self) -> logging.Logger:
        """Thiet lap ghi log ra console va tep ket_qua/nhat_ky.log."""
        self.thu_muc_ket_qua.mkdir(parents=True, exist_ok=True)
        logger = logging.getLogger(f"chuoi_cung_ung.chay.{id(self)}")
        logger.setLevel(logging.INFO)
        logger.propagate = False
        logger.handlers.clear()

        dinh_dang = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        luong_console = logging.StreamHandler(sys.stdout)
        luong_console.setFormatter(dinh_dang)
        logger.addHandler(luong_console)

        duong_dan_log = self.thu_muc_ket_qua / "nhat_ky.log"
        luong_tep = logging.FileHandler(duong_dan_log, mode="a", encoding="utf-8")
        luong_tep.setFormatter(dinh_dang)
        logger.addHandler(luong_tep)
        return logger

    def giai_doan_1_cau_hinh(self) -> dict[str, object]:
        """Giai doan 1: Tai va hop nhat cau hinh."""
        self.logger.info("[1/5] Dang tai cau hinh tu: %s", self.duong_dan_cau_hinh)
        self.cau_hinh = doc_cau_hinh_tam(self.duong_dan_cau_hinh)
        return self.cau_hinh

    def giai_doan_2_nap(
        self, duong_dan_du_lieu: str | Path | None = None
    ) -> pd.DataFrame:
        """Giai doan 2: Nap du lieu dau vao."""
        self.logger.info("[2/5] Dang nap du lieu dau vao...")
        if _ham_nap_du_lieu is not None:
            df = _ham_nap_du_lieu(duong_dan_du_lieu, self.cau_hinh)  # type: ignore[call-arg]
        else:
            if duong_dan_du_lieu is None:
                raise LoiDuLieuRong("Chua cung cap duong dan du lieu dau vao.")
            tep = Path(duong_dan_du_lieu)
            if not tep.exists():
                raise LoiDuLieuRong(f"Khong tim thay tep du lieu: {tep}")
            df = pd.read_csv(tep)

        if df is None or df.empty:
            raise LoiDuLieuRong("Du lieu sau khi nap rong, khong the tiep tuc.")
        self.df_raw = df
        self.logger.info("[2/5] Da nap %d dong, %d cot.", len(df), len(df.columns))
        return self.df_raw

    def giai_doan_3_lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Giai doan 3: Lam sach du lieu truoc khi phan tich."""
        self.logger.info("[3/5] Dang lam sach du lieu...")
        if _ham_lam_sach is not None:
            df_sach = _ham_lam_sach(df, self.cau_hinh)  # type: ignore[call-arg]
        else:
            df_sach = df.copy()
            cot_ngay = str(self.cau_hinh["cot_du_lieu"]["ngay_dat"])  # type: ignore[index]
            if cot_ngay in df_sach.columns:
                df_sach[cot_ngay] = pd.to_datetime(df_sach[cot_ngay], errors="coerce")

        if df_sach is None or df_sach.empty:
            raise LoiDuLieuRong("Du lieu rong sau buoc lam sach.")
        self.df_sach = df_sach
        self.logger.info("[3/5] Hoan tat lam sach (%d dong).", len(df_sach))
        return self.df_sach

    def giai_doan_4_phan_tich(
        self, df: pd.DataFrame
    ) -> tuple[dict[str, pd.DataFrame], dict[str, Any], dict[str, Any]]:
        """Giai doan 4: Tong hop bang, tinh chi so thong ke va tra loi 5 cau hoi."""
        self.logger.info("[4/5] Dang chay tong hop, chi so thong ke va tra loi cau hoi...")
        bo_tong_hop = BoTongHop(self.cau_hinh)
        chi_so_tk = ChiSoThongKe(bo_tong_hop=bo_tong_hop, cau_hinh=self.cau_hinh)
        tra_loi = TraLoiCauHoi(
            bo_tong_hop=bo_tong_hop, chi_so_thong_ke=chi_so_tk, cau_hinh=self.cau_hinh
        )

        tra_loi.giai_dap(df)
        self.cac_bang = tra_loi.bang_chi_tiet
        self.ket_qua = {"ket_qua": tra_loi.ket_qua}
        thong_ke_cot_loi = chi_so_tk.tinh_bo_chi_so(df)

        self.logger.info(
            "[4/5] Da tao %d bang tong hop va %d chi so ket qua.",
            len(self.cac_bang),
            len(tra_loi.ket_qua),
        )
        return self.cac_bang, self.ket_qua, thong_ke_cot_loi

    def giai_doan_5_xuat_va_truc_quan(
        self,
        cac_bang: dict[str, pd.DataFrame],
        ket_qua_cau_hoi: dict[str, Any],
        thong_ke_cot_loi: dict[str, Any],
        si_so_dong: int,
        duong_dan_du_lieu: str | Path | None = None,
    ) -> Path:
        """Giai doan 5: Ghi CSV, tom_tat.json va tuy chon ve bieu do."""
        self.logger.info("[5/5] Dang ghi ket qua ra tep CSV va tom_tat.json...")
        self.ghi_tom_tat.ghi_bang_csv(cac_bang)
        duong_dan_json = self.ghi_tom_tat.ghi_tom_tat_json(
            ket_qua_cau_hoi=ket_qua_cau_hoi,
            thong_ke_cot_loi=thong_ke_cot_loi,
            si_so_dong=si_so_dong,
            duong_dan_dau_vao=duong_dan_du_lieu,
        )

        if self.ve_bieu_do_flag and _ham_ve_bieu_do is not None:
            self.logger.info("[5/5] Dang ve bieu do...")
            _ham_ve_bieu_do(cac_bang, self.thu_muc_ket_qua / "bieu_do", self.cau_hinh)  # type: ignore[call-arg]

        self.logger.info("[5/5] Hoan tat toan bo 5 giai doan.")
        return duong_dan_json

    def chay(self, duong_dan_du_lieu: str | Path | None = None) -> int:
        """Chay tron ven 5 giai doan va tra ve ma thoat chuan."""
        try:
            self.giai_doan_1_cau_hinh()
            df_nap = self.giai_doan_2_nap(duong_dan_du_lieu)
            df_sach = self.giai_doan_3_lam_sach(df_nap)
            cac_bang, ket_qua_ch, thong_ke = self.giai_doan_4_phan_tich(df_sach)
            self.giai_doan_5_xuat_va_truc_quan(
                cac_bang=cac_bang,
                ket_qua_cau_hoi=ket_qua_ch,
                thong_ke_cot_loi=thong_ke,
                si_so_dong=len(df_sach),
                duong_dan_du_lieu=duong_dan_du_lieu,
            )
            return MA_THOAT_THANH_CONG
        except LoiDuLieuRong as exc:
            self.logger.error("Loi du lieu rong: %s", exc)
            return MA_THOAT_LOI_DU_LIEU
        except LoiPhanTich as exc:
            self.logger.error("Loi phan tich du lieu: %s", exc)
            return MA_THOAT_LOI_PHAN_TICH
        except Exception as exc:  # pragma: no cover
            self.logger.exception("Loi he thong khong mong muon: %s", exc)
            return MA_THOAT_LOI_HE_THONG


def xay_dung_parser() -> argparse.ArgumentParser:
    """Khoi tao bo phan tich tham so CLI cho chay.py."""
    parser = argparse.ArgumentParser(
        description="Dieu phoi pipeline phan tich chuoi cung ung DataCo."
    )
    parser.add_argument(
        "--du-lieu",
        "-d",
        type=str,
        default=None,
        help="Duong dan toi tep du lieu CSV dau vao (VD: tests/du_lieu_mau/mau_sach.csv).",
    )
    parser.add_argument(
        "--cau-hinh",
        "-c",
        type=str,
        default="cau_hinh.yaml",
        help="Duong dan toi tep cau hinh YAML (mac dinh: cau_hinh.yaml).",
    )
    parser.add_argument(
        "--thu-muc-ket-qua",
        "-o",
        type=str,
        default="ket_qua",
        help="Thu muc luu ket qua CSV, JSON va nhat_ky.log (mac dinh: ket_qua).",
    )
    parser.add_argument(
        "--ve-bieu-do",
        action="store_true",
        help="Kich hoat buoc ve bieu do neu mo-dun bieu_do kha dung.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Ham diem vao chinh cua chuong trinh."""
    parser = xay_dung_parser()
    args = parser.parse_args(argv)
    dieu_phoi = DieuPhoiPipeline(
        duong_dan_cau_hinh=args.cau_hinh,
        thu_muc_ket_qua=args.thu_muc_ket_qua,
        ve_bieu_do_flag=args.ve_bieu_do,
    )
    return dieu_phoi.chay(duong_dan_du_lieu=args.du_lieu)


if __name__ == "__main__":
    sys.exit(main())
