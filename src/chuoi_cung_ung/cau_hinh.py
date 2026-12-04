"""Đọc và truy cập cấu hình của dự án từ tệp YAML."""

from pathlib import Path

import yaml

from chuoi_cung_ung.lop_co_so import LoiDuAn


class LoiCauHinh(LoiDuAn):
    """Lỗi khi đọc hoặc kiểm tra tệp cấu hình."""


class CauHinh:
    """Bao bọc dữ liệu cấu hình đọc từ tệp YAML."""

    def __init__(self, du_lieu: dict) -> None:
        if not isinstance(du_lieu, dict):
            raise LoiCauHinh("Cấu hình phải là một từ điển (dict).")
        self._du_lieu = du_lieu

    @classmethod
    def tu_tep_yaml(cls, duong_dan) -> "CauHinh":
        """Tạo đối tượng CauHinh từ một tệp YAML."""
        duong_dan = Path(duong_dan)
        if not duong_dan.is_file():
            raise LoiCauHinh(f"Không tìm thấy tệp cấu hình: {duong_dan}")
        try:
            with open(duong_dan, "r", encoding="utf-8") as f:
                du_lieu = yaml.safe_load(f)
        except yaml.YAMLError as loi:
            raise LoiCauHinh(f"Tệp YAML không hợp lệ: {loi}") from loi
        if du_lieu is None:
            raise LoiCauHinh(f"Tệp cấu hình rỗng: {duong_dan}")
        return cls(du_lieu)

    def _lay_muc(self, ten: str) -> dict:
        muc = self._du_lieu.get("nguon_du_lieu", {}).get(ten)
        if muc is None:
            raise LoiCauHinh(f"Thiếu mục nguon_du_lieu.{ten} trong cấu hình.")
        return muc

    @property
    def thu_muc_du_lieu_tho(self) -> Path:
        return Path(self._du_lieu.get("thu_muc_du_lieu_tho", "data/raw"))

    @property
    def thu_muc_du_lieu_xu_ly(self) -> Path:
        return Path(self._du_lieu.get("thu_muc_du_lieu_xu_ly", "data/processed"))

    @property
    def csv(self) -> dict:
        return self._lay_muc("csv")

    @property
    def json(self) -> dict:
        return self._lay_muc("json")

    @property
    def api(self) -> dict:
        return self._lay_muc("api")