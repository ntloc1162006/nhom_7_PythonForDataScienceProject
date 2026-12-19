"""Cac lop va ham lam sach, chuan hoa va hop nhat du lieu DataCo Global."""

import copy
import logging
import re
from pathlib import Path

import pandas as pd

from chuoi_cung_ung.cau_hinh import CauHinh, LoiCauHinh
from chuoi_cung_ung.lop_co_so import BangRongError, LoiDuAn, ThieuCotError

nhat_ky = logging.getLogger(__name__)


class CotToanThieuError(LoiDuAn):
    """Một hoặc nhiều cột giữ lại chứa hoàn toàn giá trị thiếu."""

    def __init__(self, cot_toan_thieu: list[str]) -> None:
        """Tạo ngoại lệ kèm danh sách cột toàn giá trị thiếu.

        Tham so:
            cot_toan_thieu: danh sách tên các cột có 100% giá trị thiếu.
        """
        self.cot_toan_thieu = list(cot_toan_thieu)
        super().__init__(f"Cột toàn giá trị thiếu: {self.cot_toan_thieu}")


def _la_cot_chuoi(cot: pd.Series) -> bool:
    """Kiểm tra một cột có đang ở kiểu chuỗi hoặc đối tượng văn bản không."""
    return (
        pd.api.types.is_string_dtype(cot.dtype)
        or pd.api.types.is_object_dtype(cot.dtype)
    )


class LoaiBanGhiTrung:
    """Loại bỏ bản ghi trùng lặp theo tập cột cấu hình và đếm dòng bị loại."""

    def __init__(self, cot_xet_trung: list[str] | None = None) -> None:
        """Khởi tạo bộ loại bản ghi trùng.

        Tham so:
            cot_xet_trung: danh sách cột dùng để xét trùng; None nghĩa là xét mọi cột.

        Ngoai le:
            LoiCauHinh: khi cot_xet_trung là danh sách rỗng.
        """
        if cot_xet_trung is not None and len(cot_xet_trung) == 0:
            raise LoiCauHinh(
                "cot_xet_trung không được là danh sách rỗng; "
                "dùng None (null) để xét trùng toàn bộ cột."
            )
        self.cot_xet_trung = (
            list(cot_xet_trung) if cot_xet_trung is not None else None
        )
        self._so_dong_trung = 0

    @property
    def so_dong_trung(self) -> int:
        """Số dòng trùng đã loại ở lần xử lý gần nhất.

        Tra ve:
            Số nguyên số dòng trùng lặp đã loại bỏ.
        """
        return self._so_dong_trung

    def xu_ly(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Loại bỏ các dòng trùng lặp khỏi bảng dữ liệu.

        Tham so:
            bang: bảng dữ liệu đầu vào.

        Tra ve:
            Bảng mới đã loại bỏ toàn bộ bản ghi trùng lặp.

        Ngoai le:
            ThieuCotError: khi một cột trong cot_xet_trung không có trong bảng.
        """
        if self.cot_xet_trung is not None:
            cot_thieu = [c for c in self.cot_xet_trung if c not in bang.columns]
            if cot_thieu:
                raise ThieuCotError(cot_thieu)

        so_dong_vao = len(bang)
        ket_qua = bang.drop_duplicates(
            subset=self.cot_xet_trung, keep="first"
        ).copy()
        so_dong_loai = so_dong_vao - len(ket_qua)
        self._so_dong_trung = so_dong_loai
        nhat_ky.info(
            "LoaiBanGhiTrung: %d dong vao, %d dong ra, "
            "loai %d dong (ly do: ban ghi trung).",
            so_dong_vao,
            len(ket_qua),
            so_dong_loai,
        )
        return ket_qua


class ChuanHoaKieu:
    """Ép kiểu cột ngày giờ và cột số về đúng định dạng đích theo cấu hình."""

    def __init__(
        self,
        cot_ngay: list[str] | None = None,
        cot_so_nguyen: list[str] | None = None,
        cot_so_thuc: list[str] | None = None,
        dinh_dang_ngay: str | None = None,
    ) -> None:
        """Khởi tạo bộ chuẩn hoá kiểu dữ liệu.

        Tham so:
            cot_ngay: danh sách tên cột cần ép sang datetime64.
            cot_so_nguyen: danh sách tên cột cần ép sang số nguyên.
            cot_so_thuc: danh sách tên cột cần ép sang số thực float64.
            dinh_dang_ngay: chuỗi định dạng ngày tường minh (vd '%m/%d/%Y %H:%M').
        """
        self.cot_ngay = list(cot_ngay) if cot_ngay is not None else []
        self.cot_so_nguyen = list(cot_so_nguyen) if cot_so_nguyen is not None else []
        self.cot_so_thuc = list(cot_so_thuc) if cot_so_thuc is not None else []
        self.dinh_dang_ngay = dinh_dang_ngay
        self._so_o_kieu_sai = 0

    @property
    def so_o_kieu_sai(self) -> int:
        """Số ô đã chuyển đổi kiểu ở lần xử lý gần nhất.

        Tra ve:
            Số nguyên số ô đã được ép kiểu dữ liệu.
        """
        return self._so_o_kieu_sai

    def _ep_cot_ngay(self, ket_qua: pd.DataFrame) -> int:
        """Ép các cột ngày sang datetime64 và cảnh báo nếu có ô lỗi định dạng."""
        so_o_chuyen = 0
        for cot in self.cot_ngay:
            if cot not in ket_qua.columns:
                continue
            if pd.api.types.is_datetime64_any_dtype(ket_qua[cot].dtype):
                continue
            so_na_truoc = int(ket_qua[cot].isna().sum())
            so_o_chuyen += int(ket_qua[cot].notna().sum())
            gia_tri = (
                ket_qua[cot].str.strip()
                if _la_cot_chuoi(ket_qua[cot])
                else ket_qua[cot]
            )
            ket_qua[cot] = pd.to_datetime(
                gia_tri, format=self.dinh_dang_ngay, errors="coerce"
            )
            so_nat_moi = int(ket_qua[cot].isna().sum()) - so_na_truoc
            if so_nat_moi > 0:
                nhat_ky.warning(
                    "ChuanHoaKieu: %d o sai dinh dang ngay o cot '%s' "
                    "da chuyen thanh NaT.",
                    so_nat_moi,
                    cot,
                )
        return so_o_chuyen

    def _chuyen_cot_so(
        self, ket_qua: pd.DataFrame, cot: str, *, la_so_nguyen: bool
    ) -> int:
        """Ép một cột số về int64/Int64 hoặc float64 và cảnh báo nếu có ô lỗi."""
        kieu_hien_tai = str(ket_qua[cot].dtype)
        da_dung_kieu = (
            kieu_hien_tai in ("int64", "Int64")
            if la_so_nguyen
            else kieu_hien_tai == "float64"
        )
        if da_dung_kieu:
            return 0

        la_so_san = pd.api.types.is_numeric_dtype(ket_qua[cot].dtype)
        so_na_truoc = int(ket_qua[cot].isna().sum())
        so_chuyen = 0 if la_so_san else int(ket_qua[cot].notna().sum())

        so = pd.to_numeric(ket_qua[cot], errors="coerce")
        if la_so_nguyen:
            khong_nguyen = so.notna() & ((so % 1) != 0)
            if khong_nguyen.any():
                so = so.mask(khong_nguyen)

        so_na_moi = int(so.isna().sum()) - so_na_truoc
        if so_na_moi > 0:
            if la_so_san:
                so_chuyen += so_na_moi
            nhan = "so nguyen" if la_so_nguyen else "so thuc"
            nhat_ky.warning(
                "ChuanHoaKieu: %d o sai dinh dang %s o cot '%s' "
                "da chuyen thanh NA.",
                so_na_moi,
                nhan,
                cot,
            )

        if la_so_nguyen:
            kieu_dich = "Int64" if so.isna().any() else "int64"
            ket_qua[cot] = so.astype(kieu_dich)
        else:
            ket_qua[cot] = so.astype("float64")
        return so_chuyen

    def _ep_cot_so(self, ket_qua: pd.DataFrame) -> int:
        """Ép toàn bộ cột số nguyên và số thực theo danh sách cấu hình."""
        so_o_chuyen = 0
        for cot in self.cot_so_nguyen:
            if cot in ket_qua.columns:
                so_o_chuyen += self._chuyen_cot_so(
                    ket_qua, cot, la_so_nguyen=True
                )
        for cot in self.cot_so_thuc:
            if cot in ket_qua.columns:
                so_o_chuyen += self._chuyen_cot_so(
                    ket_qua, cot, la_so_nguyen=False
                )
        return so_o_chuyen

    def xu_ly(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Chuyển đổi kiểu cho các cột ngày, số nguyên và số thực.

        Tham so:
            bang: bảng dữ liệu đã đổi sang tên cột chuẩn.

        Tra ve:
            Bảng mới đã ép kiểu đúng theo cấu hình.
        """
        ket_qua = bang.copy()
        so_o_chuyen = self._ep_cot_ngay(ket_qua) + self._ep_cot_so(ket_qua)
        self._so_o_kieu_sai = so_o_chuyen
        nhat_ky.info(
            "ChuanHoaKieu: %d dong vao, %d dong ra, da chuyen doi %d o.",
            len(bang),
            len(ket_qua),
            so_o_chuyen,
        )
        return ket_qua


class ChuanHoaDanhMuc:
    """Chuẩn hoá chuỗi văn bản và áp dụng các quy tắc danh mục từ cấu hình."""

    def __init__(
        self,
        anh_xa_gia_tri: dict[str, dict[str, str]] | None = None,
        sua_truot_cot: dict[str, str] | None = None,
        tach_ten_trung_ma: dict[str, str] | None = None,
    ) -> None:
        """Khởi tạo bộ chuẩn hoá danh mục.

        Tham so:
            anh_xa_gia_tri: từ điển {tên_cột: {giá_trị_cũ: giá_trị_mới}}.
            sua_truot_cot: quy tắc sửa dòng trượt mã bưu chính sang cột bang.
            tach_ten_trung_ma: quy tắc gắn hậu tố bộ phận cho tên danh mục trùng mã.
        """
        self.anh_xa_gia_tri = (
            copy.deepcopy(anh_xa_gia_tri) if anh_xa_gia_tri is not None else {}
        )
        self.sua_truot_cot = (
            dict(sua_truot_cot) if sua_truot_cot is not None else None
        )
        self.tach_ten_trung_ma = (
            dict(tach_ten_trung_ma) if tach_ten_trung_ma is not None else None
        )
        self._so_o_chuan_hoa = 0

    @property
    def so_o_chuan_hoa(self) -> int:
        """Số ô văn bản thay đổi giá trị (không đếm trùng) ở lần xử lý gần nhất.

        Tra ve:
            Số nguyên số ô danh mục đã chuẩn hóa.
        """
        return self._so_o_chuan_hoa

    @staticmethod
    def chuan_hoa_chuoi(chuoi: str) -> str:
        """Cắt khoảng trắng đầu/cuối và gộp nhiều khoảng trắng liên tiếp thành một.

        Tham so:
            chuoi: chuỗi văn bản thô cần chuẩn hoá.

        Tra ve:
            Chuỗi đã chuẩn hoá khoảng trắng.
        """
        return re.sub(r"\s+", " ", chuoi.strip())

    def _chuan_hoa_khoang_trang(self, cot: pd.Series) -> pd.Series:
        """Chuẩn hoá khoảng trắng từng giá trị duy nhất trong một cột chuỗi."""
        gia_tri_duy_nhat = cot.dropna().unique()
        ban_do = {}
        co_thay_doi = False
        for gt in gia_tri_duy_nhat:
            chuoi_moi = self.chuan_hoa_chuoi(str(gt))
            gt_dich = pd.NA if chuoi_moi == "" else chuoi_moi
            ban_do[gt] = gt_dich
            if gt_dich is pd.NA or gt_dich != gt:
                co_thay_doi = True
        if not co_thay_doi:
            return cot
        return cot.map(ban_do)

    def _ap_sua_truot_cot(self, ket_qua: pd.DataFrame) -> None:
        """Khôi phục các dòng bị trượt mã bưu chính sang cột bang."""
        if not self.sua_truot_cot:
            return
        cot_bang = self.sua_truot_cot["cot_bang"]
        cot_tp = self.sua_truot_cot["cot_thanh_pho"]
        if cot_bang not in ket_qua.columns or cot_tp not in ket_qua.columns:
            return
        mau_sai = self.sua_truot_cot["mau_bang_sai"]
        mau_bang = self.sua_truot_cot["mau_ma_bang"]
        gia_tri_tp = self.sua_truot_cot["gia_tri_thanh_pho_thay_the"]
        for cot in (cot_bang, cot_tp):
            if not _la_cot_chuoi(ket_qua[cot]):
                ket_qua[cot] = ket_qua[cot].astype("string")
        mat_na = ket_qua[cot_bang].str.match(mau_sai, na=False) & (
            ket_qua[cot_tp].str.match(mau_bang, na=False)
        )
        if mat_na.any():
            ket_qua.loc[mat_na, cot_bang] = ket_qua.loc[mat_na, cot_tp]
            ket_qua.loc[mat_na, cot_tp] = gia_tri_tp

    def _ap_tach_ten_trung_ma(self, ket_qua: pd.DataFrame) -> None:
        """Tự động gắn hậu tố bộ phận cho tên danh mục ứng với nhiều mã khác nhau."""
        if not self.tach_ten_trung_ma:
            return
        cot_ten = self.tach_ten_trung_ma["cot_ten"]
        cot_ma = self.tach_ten_trung_ma["cot_ma"]
        cot_hau_to = self.tach_ten_trung_ma["cot_hau_to"]
        if not {cot_ten, cot_ma, cot_hau_to}.issubset(ket_qua.columns):
            return
        hop_le = ket_qua[[cot_ten, cot_ma, cot_hau_to]].dropna()
        if hop_le.empty:
            return
        so_ma_theo_ten = hop_le.groupby(cot_ten)[cot_ma].nunique()
        ten_trung = so_ma_theo_ten[so_ma_theo_ten > 1].index.tolist()
        if not ten_trung:
            return
        mat_na = ket_qua[cot_ten].isin(ten_trung) & ket_qua[cot_hau_to].notna()
        ket_qua.loc[mat_na, cot_ten] = (
            ket_qua.loc[mat_na, cot_ten]
            + " ("
            + ket_qua.loc[mat_na, cot_hau_to]
            + ")"
        )

    def xu_ly(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Thực hiện toàn bộ bước chuẩn hoá chuỗi và danh mục.

        Tham so:
            bang: bảng dữ liệu sau bước chuẩn hoá kiểu.

        Tra ve:
            Bảng mới đã chuẩn hoá văn bản và danh mục.
        """
        ket_qua = bang.copy()
        cot_chuoi = [c for c in ket_qua.columns if _la_cot_chuoi(ket_qua[c])]
        truoc_chuoi = ket_qua[cot_chuoi].copy()

        for cot in cot_chuoi:
            ket_qua[cot] = self._chuan_hoa_khoang_trang(ket_qua[cot])

        for cot, ban_do in self.anh_xa_gia_tri.items():
            if cot in ket_qua.columns and ban_do:
                ket_qua[cot] = ket_qua[cot].replace(ban_do)

        self._ap_sua_truot_cot(ket_qua)
        self._ap_tach_ten_trung_ma(ket_qua)

        so_o_doi = 0
        for cot in ket_qua.columns:
            if not _la_cot_chuoi(ket_qua[cot]):
                continue
            s_truoc = (
                truoc_chuoi[cot]
                if cot in truoc_chuoi.columns
                else bang[cot].astype("string")
            )
            s_sau = ket_qua[cot]
            khac = s_truoc.notna() & s_sau.notna() & (s_truoc != s_sau)
            so_o_doi += int(khac.sum())

        self._so_o_chuan_hoa = so_o_doi
        nhat_ky.info(
            "ChuanHoaDanhMuc: %d dong vao, %d dong ra, chuan hoa %d o chuoi.",
            len(bang),
            len(ket_qua),
            so_o_doi,
        )
        return ket_qua


class XuLyGiaTriThieu:
    """Kiểm tra cột toàn thiếu và xử lý giá trị thiếu theo vai trò từng cột."""

    def __init__(
        self,
        cot_loai_dong: list[str] | None = None,
        cot_dien_mac_dinh: list[str] | None = None,
        cot_giu_thieu: list[str] | None = None,
        gia_tri_dien_chuoi: str = "Khong xac dinh",
    ) -> None:
        """Khởi tạo bộ xử lý giá trị thiếu.

        Tham so:
            cot_loai_dong: danh sách cột bắt buộc (thiếu sẽ loại dòng).
            cot_dien_mac_dinh: danh sách cột danh mục mô tả (thiếu sẽ điền mặc định).
            cot_giu_thieu: danh sách cột số/ngày không bắt buộc (giữ nguyên NA/NaT).
            gia_tri_dien_chuoi: chuỗi dùng để điền cho nhóm cot_dien_mac_dinh.
        """
        self.cot_loai_dong = list(cot_loai_dong) if cot_loai_dong is not None else []
        self.cot_dien_mac_dinh = (
            list(cot_dien_mac_dinh) if cot_dien_mac_dinh is not None else []
        )
        self.cot_giu_thieu = list(cot_giu_thieu) if cot_giu_thieu is not None else []
        self.gia_tri_dien_chuoi = gia_tri_dien_chuoi
        self._so_o_thieu = 0

    @property
    def so_o_thieu(self) -> int:
        """Số ô thiếu đã được xử lý ở lần chạy gần nhất.

        Tra ve:
            Số nguyên số ô giá trị thiếu đã được xử lý.
        """
        return self._so_o_thieu

    def xu_ly(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Kiểm tra cột toàn thiếu rồi xử lý thiếu theo 3 nhóm quy tắc.

        Tham so:
            bang: bảng dữ liệu cần xử lý giá trị thiếu.

        Tra ve:
            Bảng mới sau khi xử lý giá trị thiếu.

        Ngoai le:
            CotToanThieuError: khi có ít nhất một cột chứa 100% giá trị thiếu.
        """
        cot_toan_thieu = [c for c in bang.columns if bang[c].isna().all()]
        if cot_toan_thieu:
            raise CotToanThieuError(cot_toan_thieu)

        ket_qua = bang.copy()
        so_dong_vao = len(ket_qua)
        so_na_truoc = int(ket_qua.isna().sum().sum())

        cot_bat_buoc = [c for c in self.cot_loai_dong if c in ket_qua.columns]
        if cot_bat_buoc:
            hop_le = ket_qua[cot_bat_buoc].notna().all(axis=1)
            so_loai = int((~hop_le).sum())
            if so_loai > 0:
                ket_qua = ket_qua.loc[hop_le].copy()
                nhat_ky.info(
                    "XuLyGiaTriThieu: loai %d dong "
                    "(ly do: thieu gia tri cot bat buoc).",
                    so_loai,
                )

        for cot in self.cot_dien_mac_dinh:
            if cot not in ket_qua.columns:
                continue
            mat_na = ket_qua[cot].isna()
            if mat_na.any():
                if not _la_cot_chuoi(ket_qua[cot]):
                    ket_qua[cot] = ket_qua[cot].astype("string")
                ket_qua.loc[mat_na, cot] = self.gia_tri_dien_chuoi

        for cot in self.cot_giu_thieu:
            if cot not in ket_qua.columns:
                continue
            so_thieu = int(ket_qua[cot].isna().sum())
            if so_thieu > 0:
                nhat_ky.warning(
                    "XuLyGiaTriThieu: giu nguyen %d o thieu o cot khong bat buoc '%s'.",
                    so_thieu,
                    cot,
                )

        so_na_sau = int(ket_qua.isna().sum().sum())
        so_o_xu_ly = max(0, so_na_truoc - so_na_sau)
        self._so_o_thieu = so_o_xu_ly
        nhat_ky.info(
            "XuLyGiaTriThieu: %d dong vao, %d dong ra, xu ly %d o thieu.",
            so_dong_vao,
            len(ket_qua),
            so_o_xu_ly,
        )
        return ket_qua


class HopNhatNguon:
    """Tổng hợp nhật ký truy cập theo khoá sản phẩm và ghép trái vào đơn hàng."""

    def __init__(self, cau_hinh_hop_nhat: dict[str, str]) -> None:
        """Khởi tạo bộ hợp nhất hai nguồn dữ liệu.

        Tham so:
            cau_hinh_hop_nhat: mục cấu hình lam_sach.hop_nhat từ cau_hinh.yaml.

        Ngoai le:
            LoiCauHinh: khi cấu hình không phải từ điển hoặc thiếu khoá bắt buộc.
        """
        if not isinstance(cau_hinh_hop_nhat, dict):
            raise LoiCauHinh("Cấu hình hop_nhat phải là một từ điển (dict).")
        khoa_bat_buoc = (
            "cot_khoa_don_hang",
            "cot_khoa_nhat_ky",
            "cot_ma_san_pham",
            "cot_duong_dan",
            "cot_thoi_diem",
            "doan_trang_san_pham",
            "hau_to_them_gio",
            "cot_tong_xem",
            "cot_tong_them_gio",
            "cot_so_ngay_truy_cap",
            "cot_co_du_lieu_nhat_ky",
        )
        khoa_thieu = [k for k in khoa_bat_buoc if k not in cau_hinh_hop_nhat]
        if khoa_thieu:
            raise LoiCauHinh(f"Thiếu khoá cấu hình hop_nhat: {khoa_thieu}")
        self.cau_hinh = dict(cau_hinh_hop_nhat)
        self._thong_ke: dict[str, int] = {}

    @property
    def thong_ke_hop_nhat(self) -> dict[str, int]:
        """Bản sao thống kê đối chiếu khớp hai chiều ở lần hợp nhất gần nhất.

        Tra ve:
            Từ điển thống kê số dòng khớp và không khớp khi hợp nhất.
        """
        return dict(self._thong_ke)

    @staticmethod
    def _tao_khoa_thuong(cot: pd.Series) -> pd.Series:
        """Chuẩn hoá chuỗi khoá về chữ thường, giữ nguyên NA thay vì thành 'nan'."""
        ban_do = {
            gt: ChuanHoaDanhMuc.chuan_hoa_chuoi(str(gt)).lower()
            for gt in cot.dropna().unique()
        }
        return cot.map(ban_do)

    def _kiem_tra_dau_vao(
        self, don_hang: pd.DataFrame, nhat_ky_truy_cap: pd.DataFrame
    ) -> None:
        """Kiểm tra bảng không rỗng và có đủ các cột cần thiết để hợp nhất."""
        if don_hang.empty or nhat_ky_truy_cap.empty:
            raise BangRongError("Không thể hợp nhất khi có bảng đầu vào rỗng.")

        cot_dh = (
            self.cau_hinh["cot_khoa_don_hang"],
            self.cau_hinh["cot_ma_san_pham"],
        )
        thieu_dh = [c for c in cot_dh if c not in don_hang.columns]
        if thieu_dh:
            raise ThieuCotError(thieu_dh)

        cot_nk = (
            self.cau_hinh["cot_khoa_nhat_ky"],
            self.cau_hinh["cot_duong_dan"],
            self.cau_hinh["cot_thoi_diem"],
        )
        thieu_nk = [c for c in cot_nk if c not in nhat_ky_truy_cap.columns]
        if thieu_nk:
            raise ThieuCotError(thieu_nk)

        cot_ra = (
            self.cau_hinh["cot_tong_xem"],
            self.cau_hinh["cot_tong_them_gio"],
            self.cau_hinh["cot_so_ngay_truy_cap"],
            self.cau_hinh["cot_co_du_lieu_nhat_ky"],
        )
        cot_trung_ra = [c for c in cot_ra if c in don_hang.columns]
        if cot_trung_ra:
            raise LoiDuAn(
                f"Bảng đơn hàng đã tồn tại cột kết quả hợp nhất: {cot_trung_ra}"
            )

    def _gom_nhat_ky(self, nhat_ky_truy_cap: pd.DataFrame) -> pd.DataFrame:
        """Tách hành vi xem/thêm giỏ từ URL và gom nhật ký về 1 dòng mỗi sản phẩm."""
        nk = nhat_ky_truy_cap.copy()
        nk["_khoa_sp"] = self._tao_khoa_thuong(
            nk[self.cau_hinh["cot_khoa_nhat_ky"]]
        )
        duong_dan = (
            nk[self.cau_hinh["cot_duong_dan"]]
            .fillna("")
            .str.strip()
            .str.rstrip("/")
            .str.lower()
        )
        hau_to = self.cau_hinh["hau_to_them_gio"].lower()
        doan_sp = self.cau_hinh["doan_trang_san_pham"].lower()
        nk["_la_them_gio"] = duong_dan.str.endswith(hau_to, na=False)
        nk["_la_xem"] = duong_dan.str.contains(
            doan_sp, regex=False, na=False
        ) & (~nk["_la_them_gio"])
        cot_tg = nk[self.cau_hinh["cot_thoi_diem"]]
        if not pd.api.types.is_datetime64_any_dtype(cot_tg.dtype):
            cot_tg = pd.to_datetime(cot_tg, errors="coerce")
        nk["_ngay"] = cot_tg.dt.date

        bang_gom = (
            nk.dropna(subset=["_khoa_sp"])
            .groupby("_khoa_sp", as_index=False)
            .agg(
                **{
                    self.cau_hinh["cot_tong_xem"]: ("_la_xem", "sum"),
                    self.cau_hinh["cot_tong_them_gio"]: ("_la_them_gio", "sum"),
                    self.cau_hinh["cot_so_ngay_truy_cap"]: ("_ngay", "nunique"),
                }
            )
        )
        return bang_gom

    def _ghi_nhan_thong_ke(
        self,
        dh: pd.DataFrame,
        bang_gom: pd.DataFrame,
        ket_qua: pd.DataFrame,
        so_dong_phai_goc: int,
    ) -> None:
        """Lưu và ghi nhật ký thống kê đối chiếu khoá 2 chiều sau hợp nhất."""
        c_co_nhat_ky = self.cau_hinh["cot_co_du_lieu_nhat_ky"]
        tap_dh = set(dh["_khoa_sp"].dropna().unique())
        tap_nk = set(bang_gom["_khoa_sp"].dropna().unique())
        so_dong_khop = int(ket_qua[c_co_nhat_ky].sum())
        self._thong_ke = {
            "so_dong_trai": len(dh),
            "so_dong_phai_truoc_gom": so_dong_phai_goc,
            "so_khoa_phai": len(bang_gom),
            "so_dong_ket_qua": len(ket_qua),
            "so_dong_khop": so_dong_khop,
            "so_dong_khong_khop": len(ket_qua) - so_dong_khop,
            "so_sp_khop": len(tap_dh & tap_nk),
            "so_sp_chi_don_hang": len(tap_dh - tap_nk),
            "so_sp_chi_nhat_ky": len(tap_nk - tap_dh),
        }
        nhat_ky.info(
            "HopNhatNguon: trai=%d, phai_gom=%d, ket_qua=%d | "
            "dong khop=%d, khong khop=%d | SP khop=%d, chi_don_hang=%d, chi_nhat_ky=%d.",
            len(dh),
            len(bang_gom),
            len(ket_qua),
            so_dong_khop,
            self._thong_ke["so_dong_khong_khop"],
            self._thong_ke["so_sp_khop"],
            self._thong_ke["so_sp_chi_don_hang"],
            self._thong_ke["so_sp_chi_nhat_ky"],
        )

    def hop_nhat(
        self, don_hang: pd.DataFrame, nhat_ky_truy_cap: pd.DataFrame
    ) -> pd.DataFrame:
        """Gom bảng nhật ký theo sản phẩm rồi ghép trái (many-to-one) vào đơn hàng.

        Tham so:
            don_hang: bảng đơn hàng đã làm sạch (35 cột chuẩn).
            nhat_ky_truy_cap: bảng nhật ký truy cập đã làm sạch (7 cột chuẩn).

        Tra ve:
            Bảng hợp nhất gồm đủ số dòng đơn hàng và 4 cột tổng hợp từ nhật ký.

        Ngoai le:
            BangRongError: khi một trong hai bảng đầu vào rỗng.
            ThieuCotError: khi thiếu cột khoá hoặc cột trích xuất bắt buộc.
            LoiDuAn: khi bảng đơn hàng đã chứa sẵn cột kết quả hợp nhất.
        """
        self._kiem_tra_dau_vao(don_hang, nhat_ky_truy_cap)

        dh = don_hang.copy()
        dh["_khoa_sp"] = self._tao_khoa_thuong(
            dh[self.cau_hinh["cot_khoa_don_hang"]]
        )
        ma_theo_ten = (
            dh.dropna(subset=["_khoa_sp"])
            .groupby("_khoa_sp")[self.cau_hinh["cot_ma_san_pham"]]
            .nunique()
        )
        so_ten_trung_ma = int((ma_theo_ten > 1).sum())
        if so_ten_trung_ma > 0:
            nhat_ky.warning(
                "HopNhatNguon: phat hien %d ten san pham ung voi nhieu ma san pham.",
                so_ten_trung_ma,
            )

        bang_gom = self._gom_nhat_ky(nhat_ky_truy_cap)
        ket_qua = dh.merge(
            bang_gom,
            on="_khoa_sp",
            how="left",
            validate="many_to_one",
            indicator=True,
        )

        c_co_nhat_ky = self.cau_hinh["cot_co_du_lieu_nhat_ky"]
        cot_so_nhat_ky = (
            self.cau_hinh["cot_tong_xem"],
            self.cau_hinh["cot_tong_them_gio"],
            self.cau_hinh["cot_so_ngay_truy_cap"],
        )
        ket_qua[c_co_nhat_ky] = ket_qua["_merge"] == "both"
        for cot_so in cot_so_nhat_ky:
            ket_qua[cot_so] = ket_qua[cot_so].fillna(0).astype("int64")

        self._ghi_nhan_thong_ke(dh, bang_gom, ket_qua, len(nhat_ky_truy_cap))
        return ket_qua.drop(columns=["_khoa_sp", "_merge"])


class BoLamSach:
    """Điều phối các lớp làm sạch và hợp nhất theo thứ tự cố định từ cấu hình."""

    def __init__(
        self,
        cau_hinh_lam_sach: dict,
        *,
        bo_don_hang: dict | None = None,
        bo_nhat_ky: dict | None = None,
        hop_nhat_nguon: HopNhatNguon | None = None,
    ) -> None:
        """Khởi tạo bộ làm sạch chứa các thành phần xử lý chuyên biệt.

        Tham so:
            cau_hinh_lam_sach: từ điển mục `lam_sach` lấy từ CauHinh.
            bo_don_hang: tập 4 đối tượng xử lý cho nguồn đơn hàng (tuỳ chọn).
            bo_nhat_ky: tập 4 đối tượng xử lý cho nguồn nhật ký (tuỳ chọn).
            hop_nhat_nguon: đối tượng HopNhatNguon (tuỳ chọn).

        Ngoai le:
            LoiCauHinh: khi cấu hình hoặc bộ xử lý truyền vào thiếu khoá bắt buộc.
        """
        if not isinstance(cau_hinh_lam_sach, dict):
            raise LoiCauHinh("Cấu hình lam_sach phải là một từ điển (dict).")
        khoa_muc = ("don_hang", "nhat_ky", "hop_nhat")
        muc_thieu = [k for k in khoa_muc if k not in cau_hinh_lam_sach]
        if muc_thieu:
            raise LoiCauHinh(f"Thiếu mục cấu hình lam_sach: {muc_thieu}")

        khoa_buoc = (
            "loai_trung",
            "chuan_hoa_kieu",
            "chuan_hoa_danh_muc",
            "xu_ly_thieu",
        )
        for ten, bo in (("bo_don_hang", bo_don_hang), ("bo_nhat_ky", bo_nhat_ky)):
            if bo is not None:
                thieu_buoc = [k for k in khoa_buoc if k not in bo]
                if thieu_buoc:
                    raise LoiCauHinh(f"Thiếu bước xử lý trong {ten}: {thieu_buoc}")

        self.cau_hinh = copy.deepcopy(cau_hinh_lam_sach)
        self.bo_don_hang = (
            dict(bo_don_hang)
            if bo_don_hang is not None
            else self._tao_bo_xu_ly(self.cau_hinh["don_hang"])
        )
        self.bo_nhat_ky = (
            dict(bo_nhat_ky)
            if bo_nhat_ky is not None
            else self._tao_bo_xu_ly(self.cau_hinh["nhat_ky"])
        )
        self.hop_nhat_nguon = (
            hop_nhat_nguon
            if hop_nhat_nguon is not None
            else HopNhatNguon(self.cau_hinh["hop_nhat"])
        )
        self._thong_ke_gan_nhat: dict[str, int] = {}
        self._thong_ke_theo_nguon: dict[str, dict[str, int]] = {}

    @staticmethod
    def _tao_bo_xu_ly(cau_hinh_nguon: dict) -> dict:
        """Khởi tạo 4 đối tượng xử lý độc lập cho một nguồn dữ liệu."""
        xu_ly_thieu = cau_hinh_nguon.get("xu_ly_thieu", {})
        return {
            "loai_trung": LoaiBanGhiTrung(cau_hinh_nguon.get("cot_xet_trung")),
            "chuan_hoa_kieu": ChuanHoaKieu(
                cot_ngay=cau_hinh_nguon.get("cot_ngay"),
                cot_so_nguyen=cau_hinh_nguon.get("cot_so_nguyen"),
                cot_so_thuc=cau_hinh_nguon.get("cot_so_thuc"),
                dinh_dang_ngay=cau_hinh_nguon.get("dinh_dang_ngay"),
            ),
            "chuan_hoa_danh_muc": ChuanHoaDanhMuc(
                anh_xa_gia_tri=cau_hinh_nguon.get("anh_xa_gia_tri"),
                sua_truot_cot=cau_hinh_nguon.get("sua_truot_cot"),
                tach_ten_trung_ma=cau_hinh_nguon.get("tach_ten_trung_ma"),
            ),
            "xu_ly_thieu": XuLyGiaTriThieu(
                cot_loai_dong=xu_ly_thieu.get("loai_dong"),
                cot_dien_mac_dinh=xu_ly_thieu.get("dien_mac_dinh"),
                cot_giu_thieu=xu_ly_thieu.get("giu_thieu"),
                gia_tri_dien_chuoi=xu_ly_thieu.get(
                    "gia_tri_dien_chuoi", "Khong xac dinh"
                ),
            ),
        }

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh) -> "BoLamSach":
        """Tạo BoLamSach từ đối tượng CauHinh đã nạp từ cau_hinh.yaml.

        Tham so:
            cau_hinh: đối tượng CauHinh của dự án.

        Tra ve:
            Đối tượng BoLamSach sẵn sàng xử lý và hợp nhất dữ liệu.
        """
        return cls(cau_hinh.lay("lam_sach"))

    @property
    def thong_ke_gan_nhat(self) -> dict[str, int]:
        """Bản sao thống kê 4 nhóm khuyết tật của lần chạy lam_sach gần nhất.

        Tra ve:
            Từ điển chứa 4 khoá thống kê làm sạch chuẩn.
        """
        return dict(self._thong_ke_gan_nhat)

    @property
    def thong_ke_theo_nguon(self) -> dict[str, dict[str, int]]:
        """Bản sao thống kê tách riêng từng nguồn ('don_hang', 'nhat_ky').

        Tra ve:
            Từ điển lồng nhau chứa thống kê làm sạch của từng nguồn.
        """
        return copy.deepcopy(self._thong_ke_theo_nguon)

    def _nhan_dien_nguon(self, bang: pd.DataFrame) -> str:
        """Xác định bảng thuộc nguồn đơn hàng hay nhật ký và kiểm tra đủ cột gốc."""
        if bang.empty:
            raise BangRongError("Bảng dữ liệu truyền vào rỗng.")

        cot_hien_co = set(bang.columns)
        cot_dh = list(self.cau_hinh["don_hang"]["doi_ten_cot"].keys())
        # Nhat ky can du ca cot_bo (ip) de khu trung 8 cot truoc khi xoa ip
        cot_nk = (
            list(self.cau_hinh["nhat_ky"]["doi_ten_cot"].keys())
            + list(self.cau_hinh["nhat_ky"].get("cot_bo", []))
        )
        if set(cot_dh).issubset(cot_hien_co):
            return "don_hang"
        if set(cot_nk).issubset(cot_hien_co):
            return "nhat_ky"

        so_khop_dh = len(set(cot_dh) & cot_hien_co)
        so_khop_nk = len(set(cot_nk) & cot_hien_co)
        if so_khop_nk > so_khop_dh:
            thieu = [c for c in cot_nk if c not in cot_hien_co]
            raise ThieuCotError(thieu)

        thieu = [c for c in cot_dh if c not in cot_hien_co]
        raise ThieuCotError(thieu)

    def _lay_nhom_xu_ly(self, loai: str) -> tuple[dict, dict]:
        """Trả về cặp (cấu hình nguồn, từ điển 4 đối tượng xử lý)."""
        if loai == "nhat_ky":
            return self.cau_hinh["nhat_ky"], self.bo_nhat_ky
        return self.cau_hinh["don_hang"], self.bo_don_hang

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Làm sạch một bảng đơn hàng hoặc bảng nhật ký theo thứ tự cố định.

        Tham so:
            df: bảng dữ liệu thô đầu vào (không bị sửa đổi).

        Tra ve:
            Bảng mới đã làm sạch, đổi tên cột snake_case và đặt lại chỉ số dòng.

        Ngoai le:
            BangRongError: khi bảng truyền vào rỗng.
            ThieuCotError: khi bảng thiếu một hoặc nhiều cột bắt buộc.
            CotToanThieuError: khi có cột giữ lại toàn giá trị thiếu.
        """
        loai = self._nhan_dien_nguon(df)
        cau_hinh_nguon, bo_xu_ly = self._lay_nhom_xu_ly(loai)
        bang = df.copy(deep=True)
        nhat_ky.info(
            "Khoi chay %r cho nguon '%s' (%d dong).", self, loai, len(bang)
        )

        # 1. Loai ban ghi trung (tren du cot goc truoc khi bo PII)
        bang = bo_xu_ly["loai_trung"].xu_ly(bang)

        # Bo cot PII / thua (dem so o thieu trong cac cot bi loai) va doi ten cot chuan
        cot_bo = [
            c for c in cau_hinh_nguon.get("cot_bo", []) if c in bang.columns
        ]
        so_na_cot_bo = int(bang[cot_bo].isna().sum().sum()) if cot_bo else 0
        bang = bang.drop(columns=cot_bo)
        bang = bang.rename(columns=cau_hinh_nguon["doi_ten_cot"])
        cot_dich = list(cau_hinh_nguon["doi_ten_cot"].values())
        bang = bang[cot_dich].copy()

        # 2 -> 3 -> 4: ChuanHoaKieu -> ChuanHoaDanhMuc -> XuLyGiaTriThieu
        bang = bo_xu_ly["chuan_hoa_kieu"].xu_ly(bang)
        bang = bo_xu_ly["chuan_hoa_danh_muc"].xu_ly(bang)
        bang = bo_xu_ly["xu_ly_thieu"].xu_ly(bang)

        thong_ke = {
            "gia_tri_thieu": int(
                so_na_cot_bo + bo_xu_ly["xu_ly_thieu"].so_o_thieu
            ),
            "ban_ghi_trung": int(bo_xu_ly["loai_trung"].so_dong_trung),
            "kieu_sai": int(bo_xu_ly["chuan_hoa_kieu"].so_o_kieu_sai),
            "danh_muc_chuan_hoa": int(
                bo_xu_ly["chuan_hoa_danh_muc"].so_o_chuan_hoa
            ),
        }
        self._thong_ke_gan_nhat = thong_ke
        self._thong_ke_theo_nguon[loai] = dict(thong_ke)

        bang = bang.reset_index(drop=True)
        nhat_ky.info(
            "BoLamSach: hoan tat nguon '%s' (%d dong vao -> %d dong ra).",
            loai,
            len(df),
            len(bang),
        )
        return bang

    def thong_ke(
        self, truoc: pd.DataFrame, sau: pd.DataFrame
    ) -> dict[str, int]:
        """Tính thống kê 4 loại khuyết tật đã xử lý giữa bảng trước và sau.

        Tham so:
            truoc: bảng dữ liệu thô trước khi làm sạch.
            sau: bảng dữ liệu sau khi làm sạch.

        Tra ve:
            Từ điển có đúng 4 khoá int: gia_tri_thieu, ban_ghi_trung,
            kieu_sai, danh_muc_chuan_hoa.

        Ngoai le:
            BangRongError: khi bảng truoc hoặc sau rỗng.
            ThieuCotError: khi bảng truoc hoặc sau thiếu cột tương ứng.
            LoiDuAn: khi nội dung bảng sau không khớp với kết quả làm sạch truoc.
        """
        self._nhan_dien_nguon(truoc)
        if sau.empty:
            raise BangRongError("Bảng dữ liệu 'sau' rỗng.")
        if truoc.equals(sau):
            return {
                "gia_tri_thieu": 0,
                "ban_ghi_trung": 0,
                "kieu_sai": 0,
                "danh_muc_chuan_hoa": 0,
            }

        bo_tam = BoLamSach(self.cau_hinh)
        muc_nhat_ky_cu = nhat_ky.level
        try:
            nhat_ky.setLevel(logging.CRITICAL + 1)
            ket_qua = bo_tam.lam_sach(truoc)
        finally:
            nhat_ky.setLevel(muc_nhat_ky_cu)

        cot_thieu_sau = [c for c in ket_qua.columns if c not in sau.columns]
        if cot_thieu_sau:
            raise ThieuCotError(cot_thieu_sau)
        sau_doi_chieu = sau[list(ket_qua.columns)].reset_index(drop=True)
        if not ket_qua.equals(sau_doi_chieu):
            raise LoiDuAn(
                "Bảng 'sau' không khớp với kết quả làm sạch bảng 'truoc'."
            )
        return bo_tam.thong_ke_gan_nhat

    def xu_ly_va_hop_nhat(
        self, df_don_hang: pd.DataFrame, df_nhat_ky: pd.DataFrame
    ) -> pd.DataFrame:
        """Làm sạch độc lập hai nguồn rồi hợp nhất thành bảng sạch 39 cột.

        Tham so:
            df_don_hang: bảng đơn hàng thô.
            df_nhat_ky: bảng nhật ký truy cập thô.

        Tra ve:
            Bảng sạch sau hợp nhất gồm 39 cột và giữ nguyên số dòng đơn hàng.

        Ngoai le:
            BangRongError: khi một trong hai bảng đầu vào rỗng.
            ThieuCotError: khi thiếu cột bắt buộc ở một trong hai nguồn.
            CotToanThieuError: khi có cột giữ lại chứa 100% giá trị thiếu.
            LoiDuAn: khi bảng đơn hàng đã chứa sẵn cột kết quả hợp nhất.
        """
        don_hang_sach = self.lam_sach(df_don_hang)
        nhat_ky_sach = self.lam_sach(df_nhat_ky)
        return self.hop_nhat_nguon.hop_nhat(don_hang_sach, nhat_ky_sach)

    def __repr__(self) -> str:
        """Chuỗi mô tả tên các lớp thành phần của hai nguồn và hợp nhất."""
        buoc_dh = [type(buoc).__name__ for buoc in self.bo_don_hang.values()]
        buoc_nk = [type(buoc).__name__ for buoc in self.bo_nhat_ky.values()]
        return (
            f"BoLamSach(don_hang={buoc_dh}, nhat_ky={buoc_nk}, "
            f"hop_nhat={type(self.hop_nhat_nguon).__name__})"
        )

    def __eq__(self, khac: object) -> bool:
        """So sánh hai đối tượng BoLamSach theo cấu hình làm sạch."""
        if not isinstance(khac, BoLamSach):
            return NotImplemented
        return self.cau_hinh == khac.cau_hinh


def _duong_dan_cau_hinh_mac_dinh() -> Path:
    """Xác định đường dẫn tương đối tới tệp cau_hinh.yaml ở gốc kho mã."""
    tep_hien_tai = Path("cau_hinh.yaml")
    if tep_hien_tai.is_file():
        return tep_hien_tai
    return Path(__file__).resolve().parents[2] / "cau_hinh.yaml"


def _bo_lam_sach_mac_dinh() -> BoLamSach:
    """Dựng BoLamSach từ tệp cau_hinh.yaml mặc định của dự án."""
    cau_hinh = CauHinh.tu_tep_yaml(_duong_dan_cau_hinh_mac_dinh())
    return BoLamSach.tu_cau_hinh(cau_hinh)


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Làm sạch bảng dữ liệu đầu vào theo quy tắc trong cau_hinh.yaml.

    Tham so:
        df: bảng dữ liệu thô đầu vào (đơn hàng hoặc nhật ký truy cập).

    Tra ve:
        Bảng dữ liệu mới đã làm sạch, không sửa đổi df truyền vào.

    Ngoai le:
        BangRongError: khi df rỗng.
        ThieuCotError: khi df thiếu cột bắt buộc.
        CotToanThieuError: khi có cột giữ lại chứa 100% giá trị thiếu.
    """
    return _bo_lam_sach_mac_dinh().lam_sach(df)


def thong_ke_lam_sach(
    truoc: pd.DataFrame, sau: pd.DataFrame
) -> dict[str, int]:
    """Thống kê số lượng 4 nhóm khuyết tật đã được xử lý giữa bảng trước và sau.

    Tham so:
        truoc: bảng dữ liệu thô trước khi làm sạch.
        sau: bảng dữ liệu sau khi làm sạch.

    Tra ve:
        Từ điển có đúng bốn khoá nguyên: "gia_tri_thieu", "ban_ghi_trung",
        "kieu_sai" và "danh_muc_chuan_hoa".

    Ngoai le:
        BangRongError: khi bảng truoc hoặc sau rỗng.
        ThieuCotError: khi bảng truoc hoặc sau thiếu cột tương ứng.
        LoiDuAn: khi nội dung bảng sau không khớp với kết quả làm sạch truoc.
    """
    return _bo_lam_sach_mac_dinh().thong_ke(truoc, sau)
