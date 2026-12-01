"""Các lớp nạp dữ liệu từ nhiều nguồn khác nhau."""

from pathlib import Path

import pandas as pd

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