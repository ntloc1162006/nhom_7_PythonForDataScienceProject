"""Các lớp cơ sở: hệ thống ngoại lệ của dự án và giao diện nguồn dữ liệu."""

from abc import ABC, abstractmethod

import pandas as pd


class LoiDuAn(Exception):
    """Ngoại lệ gốc của toàn bộ dự án."""


class ThieuCotError(LoiDuAn):
    """Dữ liệu thiếu một hoặc nhiều cột bắt buộc."""

    def __init__(self, cot_thieu):
        self.cot_thieu = list(cot_thieu)
        super().__init__(f"Thiếu cột bắt buộc: {self.cot_thieu}")


class BangRongError(LoiDuAn):
    """Bảng dữ liệu không có dòng nào."""


class NguonLoiError(LoiDuAn):
    """Nguồn dữ liệu không đọc được (không có tệp, API lỗi, ...)."""


class NguonDuLieu(ABC):
    """Giao diện chung cho mọi nguồn dữ liệu (CSV, JSON, API, ...)."""

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Đọc dữ liệu và trả về DataFrame."""
        raise NotImplementedError