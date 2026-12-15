"""Cac lop co so: he thong ngoai le cua du an va giao dien nguon du lieu."""

from abc import ABC, abstractmethod

import pandas as pd


class LoiDuAn(Exception):
    """Ngoại lệ gốc của toàn bộ dự án."""


class ThieuCotError(LoiDuAn):
    """Dữ liệu thiếu một hoặc nhiều cột bắt buộc."""

    def __init__(self, cot_thieu: list[str]) -> None:
        """Tạo ngoại lệ kèm danh sách cột bị thiếu.

        Tham so:
            cot_thieu: danh sách tên các cột bắt buộc không có trong bảng.
        """
        self.cot_thieu = list(cot_thieu)
        super().__init__(f"Thiếu cột bắt buộc: {self.cot_thieu}")


class BangRongError(LoiDuAn):
    """Bảng dữ liệu không có dòng nào."""


class NguonLoiError(LoiDuAn):
    """Nguồn dữ liệu không đọc được (không có tệp, API lỗi, sai định dạng)."""


class NguonDuLieu(ABC):
    """Giao diện chung cho mọi nguồn dữ liệu (CSV, JSON, API, ...)."""

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Đọc dữ liệu từ nguồn.

        Tra ve:
            Bảng dữ liệu đọc được từ nguồn.

        Ngoai le:
            NguonLoiError: khi nguồn không đọc được.
            BangRongError: khi nguồn không có dòng dữ liệu nào.
        """