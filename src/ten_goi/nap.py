"""Các lớp nạp dữ liệu từ nhiều nguồn khác nhau."""

import hashlib
import json
from pathlib import Path

import pandas as pd
import requests

from ten_goi.lop_co_so import BangRongError, NguonDuLieu, NguonLoiError

class NapCsv(NguonDuLieu):
    """Nạp dữ liệu từ tệp CSV."""

    def __init__(self, duong_dan, dau_phan_cach=",", ma_hoa="utf-8"):
        self.duong_dan = Path(duong_dan)
        self.dau_phan_cach = dau_phan_cach
        self.ma_hoa = ma_hoa

    def doc(self) -> pd.DataFrame:
        if not self.duong_dan.is_file():
            raise NguonLoiError(f"Không tìm thấy tệp CSV: {self.duong_dan}")
        try:
            bang = pd.read_csv(
                self.duong_dan, sep=self.dau_phan_cach, encoding=self.ma_hoa
            )
        except pd.errors.EmptyDataError as loi:
            raise BangRongError(f"Tệp CSV rỗng: {self.duong_dan}") from loi
        except (pd.errors.ParserError, UnicodeDecodeError) as loi:
            raise NguonLoiError(f"Không đọc được CSV: {loi}") from loi
        if bang.empty:
            raise BangRongError(f"Tệp CSV không có dòng dữ liệu: {self.duong_dan}")
        return bang


class NapJson(NguonDuLieu):
    """Nạp dữ liệu từ tệp JSON."""

    def __init__(self, duong_dan, ma_hoa="utf-8"):
        self.duong_dan = Path(duong_dan)
        self.ma_hoa = ma_hoa

    def doc(self) -> pd.DataFrame:
        if not self.duong_dan.is_file():
            raise NguonLoiError(f"Không tìm thấy tệp JSON: {self.duong_dan}")
        try:
            bang = pd.read_json(self.duong_dan, encoding=self.ma_hoa)
        except ValueError as loi:
            raise NguonLoiError(f"Không đọc được JSON: {loi}") from loi
        if bang.empty:
            raise BangRongError(f"Tệp JSON không có dòng dữ liệu: {self.duong_dan}")
        return bang
class NapApiPhanTrang(NguonDuLieu):
    """Nạp dữ liệu từ API có phân trang, có bộ đệm trong data/raw/."""

    def __init__(
        self,
        url,
        kich_thuoc_trang=100,
        so_trang_toi_da=50,
        thoi_gian_cho=30,
        thu_muc_dem="data/raw",
    ):
        self.url = url
        self.kich_thuoc_trang = kich_thuoc_trang
        self.so_trang_toi_da = so_trang_toi_da
        self.thoi_gian_cho = thoi_gian_cho
        self.thu_muc_dem = Path(thu_muc_dem)

    @property
    def tep_dem(self) -> Path:
        ma = hashlib.md5(self.url.encode("utf-8")).hexdigest()[:10]
        return self.thu_muc_dem / f"dem_api_{ma}.json"

    def _lay_trang(self, so_trang):
        try:
            phan_hoi = requests.get(
                self.url,
                params={"page": so_trang, "per_page": self.kich_thuoc_trang},
                timeout=self.thoi_gian_cho,
            )
            phan_hoi.raise_for_status()
            return phan_hoi.json()
        except (requests.RequestException, ValueError) as loi:
            raise NguonLoiError(f"Lỗi gọi API trang {so_trang}: {loi}") from loi

    def doc(self) -> pd.DataFrame:
        if self.tep_dem.is_file():
            with open(self.tep_dem, "r", encoding="utf-8") as f:
                ban_ghi = json.load(f)
        else:
            ban_ghi = []
            for so_trang in range(1, self.so_trang_toi_da + 1):
                trang = self._lay_trang(so_trang)
                if not trang:
                    break
                ban_ghi.extend(trang)
            self.thu_muc_dem.mkdir(parents=True, exist_ok=True)
            with open(self.tep_dem, "w", encoding="utf-8") as f:
                json.dump(ban_ghi, f, ensure_ascii=False)
        if not ban_ghi:
            raise BangRongError(f"API không trả về dữ liệu: {self.url}")
        return pd.DataFrame(ban_ghi)


class BoNapDuLieu:
    """Chứa nhiều nguồn dữ liệu và nạp tất cả cùng lúc."""

    def __init__(self, cac_nguon=None):
        self._cac_nguon = list(cac_nguon) if cac_nguon else []

    def them(self, nguon: NguonDuLieu) -> None:
        if not isinstance(nguon, NguonDuLieu):
            raise TypeError("Nguồn phải kế thừa NguonDuLieu.")
        self._cac_nguon.append(nguon)

    def nap_tat_ca(self) -> list:
        return [nguon.doc() for nguon in self._cac_nguon]

    def __len__(self) -> int:
        return len(self._cac_nguon)

    def __repr__(self) -> str:
        ten = ", ".join(type(n).__name__ for n in self._cac_nguon)
        return f"BoNapDuLieu([{ten}])"

def nap_du_lieu(duong_dan_cau_hinh="cau_hinh.yaml") -> list:
    """Đọc cấu hình, dựng các nguồn dữ liệu và nạp tất cả."""
    from ten_goi.cau_hinh import CauHinh

    cau_hinh = CauHinh.tu_tep_yaml(duong_dan_cau_hinh)
    bo_nap = BoNapDuLieu()
    bo_nap.them(NapCsv(**cau_hinh.csv))
    bo_nap.them(NapJson(**cau_hinh.json))
    api = cau_hinh.api
    bo_nap.them(
        NapApiPhanTrang(
            url=api["url"],
            kich_thuoc_trang=api.get("kich_thuoc_trang", 100),
            so_trang_toi_da=api.get("so_trang_toi_da", 50),
            thoi_gian_cho=api.get("thoi_gian_cho", 30),
            thu_muc_dem=cau_hinh.thu_muc_du_lieu_tho,
        )
    )
    return bo_nap.nap_tat_ca()