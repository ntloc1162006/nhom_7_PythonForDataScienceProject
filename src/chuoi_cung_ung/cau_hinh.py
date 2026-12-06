"""Doc va truy cap cau hinh cua du an tu tep YAML."""

from pathlib import Path

import yaml

from chuoi_cung_ung.lop_co_so import LoiDuAn

from typing import Any

class LoiCauHinh(LoiDuAn):
    """Lỗi khi đọc hoặc kiểm tra tệp cấu hình."""


class CauHinh:
    """Bao bọc dữ liệu cấu hình đọc từ tệp YAML."""

    def __init__(self, du_lieu: dict) -> None:
        """Tạo đối tượng cấu hình từ một từ điển.

        Tham so:
            du_lieu: nội dung cấu hình đã đọc từ YAML.

        Ngoai le:
            LoiCauHinh: khi du_lieu không phải từ điển.
        """
        if not isinstance(du_lieu, dict):
            raise LoiCauHinh("Cấu hình phải là một từ điển (dict).")
        self._du_lieu = du_lieu

    @classmethod
    def tu_tep_yaml(cls, duong_dan: str | Path) -> "CauHinh":
        """Tạo đối tượng CauHinh từ một tệp YAML.

        Tham so:
            duong_dan: đường dẫn tệp YAML.

        Tra ve:
            Đối tượng CauHinh chứa nội dung tệp.

        Ngoai le:
            LoiCauHinh: khi tệp không tồn tại, sai cú pháp YAML hoặc rỗng.
        """
        duong_dan = Path(duong_dan)
        if not duong_dan.is_file():
            raise LoiCauHinh(f"Không tìm thấy tệp cấu hình: {duong_dan}")
        try:
            with open(duong_dan, "r", encoding="utf-8") as tep:
                du_lieu = yaml.safe_load(tep)
        except yaml.YAMLError as loi:
            raise LoiCauHinh(f"Tệp YAML không hợp lệ: {loi}") from loi
        if du_lieu is None:
            raise LoiCauHinh(f"Tệp cấu hình rỗng: {duong_dan}")
        return cls(du_lieu)
    
    def lay(self, khoa: str) -> Any:
        """Lấy một giá trị trong cấu hình theo khoá.

        Khoá lồng nhau viết cách nhau bằng dấu chấm, ví dụ "seed" hoặc
        "nguon_du_lieu.csv.duong_dan".

        Tham so:
            khoa: tên khoá cần lấy.

        Tra ve:
            Giá trị tương ứng trong cau_hinh.yaml.

        Ngoai le:
            LoiCauHinh: khi khoá không có trong cấu hình.
        """
        gia_tri = self._du_lieu
        for phan in khoa.split("."):
            if not isinstance(gia_tri, dict) or phan not in gia_tri:
                raise LoiCauHinh(f"Thiếu khoá {khoa} trong cấu hình.")
            gia_tri = gia_tri[phan]
        return gia_tri

    def _lay_muc(self, ten: str) -> dict:
        """Lấy một mục trong nguon_du_lieu, báo lỗi nếu thiếu."""
        muc = self._du_lieu.get("nguon_du_lieu", {}).get(ten)
        if muc is None:
            raise LoiCauHinh(f"Thiếu mục nguon_du_lieu.{ten} trong cấu hình.")
        return muc

    def _lay_thu_muc(self, khoa: str) -> Path:
        """Lấy một đường dẫn thư mục theo khoá, báo lỗi nếu thiếu."""
        if khoa not in self._du_lieu:
            raise LoiCauHinh(f"Thiếu khoá {khoa} trong cấu hình.")
        return Path(self._du_lieu[khoa])

    @property
    def thu_muc_du_lieu_tho(self) -> Path:
        """Thư mục chứa dữ liệu thô (khoá thu_muc_du_lieu_tho)."""
        return self._lay_thu_muc("thu_muc_du_lieu_tho")

    @property
    def thu_muc_du_lieu_xu_ly(self) -> Path:
        """Thư mục chứa dữ liệu đã xử lý (khoá thu_muc_du_lieu_xu_ly)."""
        return self._lay_thu_muc("thu_muc_du_lieu_xu_ly")

    @property
    def csv(self) -> dict:
        """Tham số nguồn CSV (mục nguon_du_lieu.csv)."""
        return self._lay_muc("csv")

    @property
    def json(self) -> dict:
        """Tham số nguồn JSON (mục nguon_du_lieu.json)."""
        return self._lay_muc("json")

    @property
    def api(self) -> dict:
        """Tham số nguồn API phân trang (mục nguon_du_lieu.api)."""
        return self._lay_muc("api")