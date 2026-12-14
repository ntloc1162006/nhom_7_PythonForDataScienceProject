"""Cac ham cong khai cua goi chuoi_cung_ung."""
from __future__ import annotations

from typing import Any


def _chua_cai_dat(ten_ham: str):
    """Tao ham giu cho neu mot ham cong khai chua duoc dinh nghia o mo-dun nguon."""

    def _ham(*args: Any, **kwargs: Any) -> Any:
        raise NotImplementedError(f"Ham cong khai '{ten_ham}' chua duoc cai dat.")

    _ham.__name__ = ten_ham
    return _ham


try:
    from chuoi_cung_ung.nap_du_lieu import nap_du_lieu
except ImportError:
    try:
        from chuoi_cung_ung.nap import nap_du_lieu  # type: ignore[no-redef]
    except ImportError:
        nap_du_lieu = _chua_cai_dat("nap_du_lieu")

try:
    from chuoi_cung_ung.lam_sach import lam_sach, thong_ke_lam_sach
except ImportError:
    lam_sach = _chua_cai_dat("lam_sach")
    thong_ke_lam_sach = _chua_cai_dat("thong_ke_lam_sach")

try:
    from chuoi_cung_ung.phan_tich import tong_hop, tra_loi_cau_hoi
except ImportError:
    tong_hop = _chua_cai_dat("tong_hop")
    tra_loi_cau_hoi = _chua_cai_dat("tra_loi_cau_hoi")

try:
    from chuoi_cung_ung.ve_bieu_do import ve_bieu_do
except ImportError:
    try:
        from chuoi_cung_ung.bieu_do import ve_bieu_do  # type: ignore[no-redef]
    except ImportError:
        ve_bieu_do = _chua_cai_dat("ve_bieu_do")

__all__ = [
    "nap_du_lieu",
    "lam_sach",
    "thong_ke_lam_sach",
    "tong_hop",
    "tra_loi_cau_hoi",
    "ve_bieu_do",
]