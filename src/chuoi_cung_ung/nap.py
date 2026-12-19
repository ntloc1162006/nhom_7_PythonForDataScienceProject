"""Cac lop nap du lieu tu nhieu nguon khac nhau."""

import hashlib
import json
import logging
from pathlib import Path

import pandas as pd
import requests

from chuoi_cung_ung.lop_co_so import BangRongError, NguonDuLieu, NguonLoiError

nhat_ky = logging.getLogger(__name__)


class NapCsv(NguonDuLieu):
    """Nạp dữ liệu từ một tệp CSV, tự đọc lại bằng bảng mã dự phòng khi cần."""

    def __init__(
        self,
        duong_dan: str | Path,
        dau_phan_cach: str = ",",
        ma_hoa: str = "utf-8",
        ma_hoa_du_phong: str = "cp1252",
    ) -> None:
        """Tạo nguồn CSV.

        Tham so:
            duong_dan: đường dẫn tệp CSV.
            dau_phan_cach: ký tự phân cách cột.
            ma_hoa: bảng mã thử đầu tiên.
            ma_hoa_du_phong: bảng mã đọc lại khi bảng mã đầu bị lỗi giải mã.
        """
        self.duong_dan = Path(duong_dan)
        self.dau_phan_cach = dau_phan_cach
        self.ma_hoa = ma_hoa
        self.ma_hoa_du_phong = ma_hoa_du_phong

    def _doc_bang(self, ma_hoa: str) -> pd.DataFrame:
        """Đọc tệp CSV bằng một bảng mã cụ thể."""
        return pd.read_csv(self.duong_dan, sep=self.dau_phan_cach, encoding=ma_hoa)

    def doc(self) -> pd.DataFrame:
        """Đọc tệp CSV, thử bảng mã chính rồi bảng mã dự phòng.

        Tra ve:
            Bảng dữ liệu của tệp.

        Ngoai le:
            NguonLoiError: khi không có tệp, sai định dạng hoặc cả hai bảng mã đều lỗi.
            BangRongError: khi tệp không có dòng dữ liệu.
        """
        if not self.duong_dan.is_file():
            raise NguonLoiError(f"Không tìm thấy tệp CSV: {self.duong_dan}")
        try:
            try:
                bang = self._doc_bang(self.ma_hoa)
            except UnicodeDecodeError:
                nhat_ky.warning(
                    "Tep %s khong doc duoc bang %s, doc lai bang %s",
                    self.duong_dan, self.ma_hoa, self.ma_hoa_du_phong,
                )
                bang = self._doc_bang(self.ma_hoa_du_phong)
        except pd.errors.EmptyDataError as loi:
            raise BangRongError(f"Tệp CSV rỗng: {self.duong_dan}") from loi
        except (pd.errors.ParserError, UnicodeDecodeError) as loi:
            raise NguonLoiError(f"Không đọc được CSV {self.duong_dan}: {loi}") from loi
        if bang.empty:
            raise BangRongError(f"Tệp CSV không có dòng dữ liệu: {self.duong_dan}")
        nhat_ky.info("Nap CSV %s: %d dong vao, %d dong ra", self.duong_dan, len(bang), len(bang))
        return bang


class NapJson(NguonDuLieu):
    """Nạp dữ liệu từ một tệp JSON."""

    def __init__(self, duong_dan: str | Path, ma_hoa: str = "utf-8") -> None:
        """Tạo nguồn JSON.

        Tham so:
            duong_dan: đường dẫn tệp JSON.
            ma_hoa: bảng mã của tệp.
        """
        self.duong_dan = Path(duong_dan)
        self.ma_hoa = ma_hoa

    def doc(self) -> pd.DataFrame:
        """Đọc tệp JSON.

        Tra ve:
            Bảng dữ liệu của tệp.

        Ngoai le:
            NguonLoiError: khi không có tệp hoặc tệp sai định dạng.
            BangRongError: khi tệp không có dòng dữ liệu.
        """
        if not self.duong_dan.is_file():
            raise NguonLoiError(f"Không tìm thấy tệp JSON: {self.duong_dan}")
        try:
            bang = pd.read_json(self.duong_dan, encoding=self.ma_hoa)
        except ValueError as loi:
            raise NguonLoiError(f"Không đọc được JSON {self.duong_dan}: {loi}") from loi
        if bang.empty:
            raise BangRongError(f"Tệp JSON không có dòng dữ liệu: {self.duong_dan}")
        nhat_ky.info("Nap JSON %s: %d dong vao, %d dong ra", self.duong_dan, len(bang), len(bang))
        return bang


class NapApiPhanTrang(NguonDuLieu):
    """Nạp dữ liệu từ API có phân trang, lưu bộ đệm trong data/raw/."""

    def __init__(
        self,
        url: str,
        thu_muc_dem: str | Path,
        kich_thuoc_trang: int = 100,
        so_trang_toi_da: int = 50,
        thoi_gian_cho: int = 30,
    ) -> None:
        """Tạo nguồn API phân trang.

        Tham so:
            url: địa chỉ API.
            thu_muc_dem: thư mục lưu bộ đệm (lấy từ cau_hinh.yaml).
            kich_thuoc_trang: số bản ghi mỗi trang.
            so_trang_toi_da: số trang tối đa được gọi.
            thoi_gian_cho: số giây chờ mỗi lần gọi.
        """
        self.url = url
        self.kich_thuoc_trang = kich_thuoc_trang
        self.so_trang_toi_da = so_trang_toi_da
        self.thoi_gian_cho = thoi_gian_cho
        self.thu_muc_dem = Path(thu_muc_dem)

    @property
    def tep_dem(self) -> Path:
        """Đường dẫn tệp bộ đệm ứng với url này.

        Tra ve:
            Đối tượng Path tới tệp JSON bộ đệm trong `thu_muc_dem`.
        """
        ma = hashlib.md5(self.url.encode("utf-8")).hexdigest()[:10]
        return self.thu_muc_dem / f"dem_api_{ma}.json"

    def _lay_trang(self, so_trang: int) -> list:
        """Gọi API lấy một trang.

        Ngoai le:
            NguonLoiError: khi gọi API lỗi hoặc phản hồi không phải JSON.
        """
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
        """Đọc dữ liệu từ bộ đệm, hoặc gọi API nếu chưa có bộ đệm.

        Tra ve:
            Bảng dữ liệu gộp mọi trang.

        Ngoai le:
            NguonLoiError: khi gọi API lỗi.
            BangRongError: khi API không trả về bản ghi nào.
        """
        if self.tep_dem.is_file():
            nhat_ky.info("Doc bo dem API: %s", self.tep_dem)
            with open(self.tep_dem, "r", encoding="utf-8") as tep:
                ban_ghi = json.load(tep)
        else:
            ban_ghi = []
            for so_trang in range(1, self.so_trang_toi_da + 1):
                trang = self._lay_trang(so_trang)
                if not trang:
                    break
                ban_ghi.extend(trang)
            self.thu_muc_dem.mkdir(parents=True, exist_ok=True)
            with open(self.tep_dem, "w", encoding="utf-8") as tep:
                json.dump(ban_ghi, tep, ensure_ascii=False)
        if not ban_ghi:
            raise BangRongError(f"API không trả về dữ liệu: {self.url}")
        nhat_ky.info("Nap API %s: %d dong", self.url, len(ban_ghi))
        return pd.DataFrame(ban_ghi)


class BoNapDuLieu:
    """Chứa nhiều nguồn dữ liệu và nạp tất cả cùng lúc."""

    def __init__(self, cac_nguon: list[NguonDuLieu] | None = None) -> None:
        """Tạo bộ nạp.

        Tham so:
            cac_nguon: danh sách nguồn ban đầu (có thể bỏ trống).
        """
        self._cac_nguon: list[NguonDuLieu] = []
        for nguon in cac_nguon or []:
            self.them(nguon)

    def them(self, nguon: NguonDuLieu) -> None:
        """Thêm một nguồn vào bộ nạp.

        Tham so:
            nguon: đối tượng kế thừa NguonDuLieu.

        Ngoai le:
            NguonLoiError: khi nguon không kế thừa NguonDuLieu.
        """
        if not isinstance(nguon, NguonDuLieu):
            raise NguonLoiError("Nguồn phải kế thừa NguonDuLieu.")
        self._cac_nguon.append(nguon)

    def nap_tat_ca(self) -> list[pd.DataFrame]:
        """Nạp mọi nguồn đã thêm.

        Tra ve:
            Danh sách bảng, mỗi nguồn một bảng, theo thứ tự đã thêm.
        """
        return [nguon.doc() for nguon in self._cac_nguon]

    def __len__(self) -> int:
        """Số nguồn dữ liệu đang chứa."""
        return len(self._cac_nguon)

    def __repr__(self) -> str:
        """Chuỗi mô tả, liệt kê tên lớp của các nguồn."""
        ten = ", ".join(type(nguon).__name__ for nguon in self._cac_nguon)
        return f"BoNapDuLieu([{ten}])"


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nạp một tệp dữ liệu, chọn lớp nạp theo phần mở rộng.

    Tham so:
        duong_dan: đường dẫn tệp .csv hoặc .json.

    Tra ve:
        Bảng dữ liệu của tệp.

    Ngoai le:
        NguonLoiError: khi phần mở rộng không được hỗ trợ hoặc tệp không đọc được.
        BangRongError: khi tệp không có dòng dữ liệu.
    """
    duong_dan = Path(duong_dan)
    cac_lop = {".csv": NapCsv, ".json": NapJson}
    lop = cac_lop.get(duong_dan.suffix.lower())
    if lop is None:
        raise NguonLoiError(f"Không hỗ trợ định dạng tệp: {duong_dan}")
    return lop(duong_dan).doc()