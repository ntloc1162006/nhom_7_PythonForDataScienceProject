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


class CotToanThieuError(LoiDuAn):
    """Một hoặc nhiều cột giữ lại hoặc cột bắt buộc chứa hoàn toàn giá trị thiếu."""

    def __init__(self, thong_tin: list[str] | str) -> None:
        """Tạo ngoại lệ kèm danh sách cột hoặc thông báo lỗi chi tiết.

        Tham so:
            thong_tin: danh sách tên cột toàn giá trị thiếu hoặc chuỗi thông báo.
        """
        if isinstance(thong_tin, list):
            self.cot_toan_thieu = list(thong_tin)
            super().__init__(f"Cột toàn giá trị thiếu: {self.cot_toan_thieu}")
        else:
            self.cot_toan_thieu = []
            super().__init__(str(thong_tin))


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