"""Doc va truy cap cau hinh cua du an tu tep YAML."""

from pathlib import Path
from typing import Any

import yaml

from chuoi_cung_ung.lop_co_so import LoiDuAn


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
        "thu_muc_du_lieu_tho". Không đi qua được danh sách.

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

    def _lay_thu_muc(self, khoa: str) -> Path:
        """Lấy một đường dẫn thư mục theo khoá, báo lỗi nếu thiếu."""
        return Path(self.lay(khoa))

    @property
    def thu_muc_du_lieu_tho(self) -> Path:
        """Thư mục chứa dữ liệu thô (khoá thu_muc_du_lieu_tho).

        Tra ve:
            Đối tượng Path trỏ tới thư mục dữ liệu thô.

        Ngoai le:
            LoiCauHinh: khi thiếu khoá `thu_muc_du_lieu_tho` trong cấu hình.
        """
        return self._lay_thu_muc("thu_muc_du_lieu_tho")

    @property
    def thu_muc_du_lieu_xu_ly(self) -> Path:
        """Thư mục chứa dữ liệu đã xử lý (khoá thu_muc_du_lieu_xu_ly).

        Tra ve:
            Đối tượng Path trỏ tới thư mục dữ liệu đã xử lý.

        Ngoai le:
            LoiCauHinh: khi thiếu khoá `thu_muc_du_lieu_xu_ly` trong cấu hình.
        """
        return self._lay_thu_muc("thu_muc_du_lieu_xu_ly")

    @property
    def cac_nguon(self) -> list[dict]:
        """Danh sách nguồn dữ liệu khai báo trong cau_hinh.yaml.

        Mỗi nguồn là một từ điển có ba khoá bắt buộc ten, loai, duong_dan;
        các khoá còn lại (dau_phan_cach, ma_hoa) là tham số đọc tệp.

        Tra ve:
            Danh sách các từ điển, theo thứ tự khai báo.

        Ngoai le:
            LoiCauHinh: khi thiếu mục, không phải danh sách hoặc thiếu khoá bắt buộc.
        """
        cac_nguon = self._du_lieu.get("nguon_du_lieu")
        if not isinstance(cac_nguon, list) or not cac_nguon:
            raise LoiCauHinh("nguon_du_lieu phải là một danh sách không rỗng.")
        for nguon in cac_nguon:
            if not isinstance(nguon, dict):
                raise LoiCauHinh("Mỗi nguồn dữ liệu phải là một từ điển.")
            thieu = [khoa for khoa in ("ten", "loai", "duong_dan") if khoa not in nguon]
            if thieu:
                raise LoiCauHinh(f"Nguồn {nguon.get('ten', '?')} thiếu khoá: {thieu}")
        return cac_nguon