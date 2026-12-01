"""Kiểm thử các lớp nạp dữ liệu."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from ten_goi.lop_co_so import (  # noqa: E402
    BangRongError,
    LoiDuAn,
    NguonDuLieu,
    NguonLoiError,
)
from ten_goi.nap import (  # noqa: E402
    BoNapDuLieu,
    NapApiPhanTrang,
    NapCsv,
    NapJson,
)


def test_nguon_du_lieu_la_lop_truu_tuong():
    with pytest.raises(TypeError):
        NguonDuLieu()


def test_nap_csv_thanh_cong(tmp_path):
    tep = tmp_path / "a.csv"
    tep.write_text("a,b\n1,2\n3,4\n", encoding="utf-8")
    bang = NapCsv(tep).doc()
    assert list(bang.columns) == ["a", "b"]
    assert len(bang) == 2


def test_nap_csv_khong_co_tep(tmp_path):
    with pytest.raises(NguonLoiError):
        NapCsv(tmp_path / "khong_ton_tai.csv").doc()


def test_nap_csv_rong(tmp_path):
    tep = tmp_path / "rong.csv"
    tep.write_text("", encoding="utf-8")
    with pytest.raises(BangRongError):
        NapCsv(tep).doc()


def test_nap_csv_chi_co_tieu_de(tmp_path):
    tep = tmp_path / "tieu_de.csv"
    tep.write_text("a,b\n", encoding="utf-8")
    with pytest.raises(BangRongError):
        NapCsv(tep).doc()


def test_nap_json_thanh_cong(tmp_path):
    tep = tmp_path / "a.json"
    tep.write_text('[{"a": 1, "b": 2}, {"a": 3, "b": 4}]', encoding="utf-8")
    assert len(NapJson(tep).doc()) == 2


def test_nap_json_khong_co_tep(tmp_path):
    with pytest.raises(NguonLoiError):
        NapJson(tmp_path / "khong_ton_tai.json").doc()


def test_ngoai_le_con_ke_thua_loi_du_an():
    assert issubclass(BangRongError, LoiDuAn)
    assert issubclass(NguonLoiError, LoiDuAn)


def test_nap_api_phan_trang_va_bo_dem(tmp_path, monkeypatch):
    so_lan_goi = []

    def gia_lap_get(url, params=None, timeout=None):
        so_lan_goi.append(params["page"])

        class PhanHoi:
            def raise_for_status(self):
                pass

            def json(self):
                return [{"x": params["page"]}] if params["page"] <= 2 else []

        return PhanHoi()

    monkeypatch.setattr("ten_goi.nap.requests.get", gia_lap_get)
    nguon = NapApiPhanTrang("http://gia.lap/api", thu_muc_dem=tmp_path)

    bang = nguon.doc()
    assert len(bang) == 2
    assert nguon.tep_dem.is_file()

    so_lan_truoc = len(so_lan_goi)
    nguon.doc()  # lần hai phải đọc từ bộ đệm, không gọi API nữa
    assert len(so_lan_goi) == so_lan_truoc


def test_bo_nap_du_lieu_len_va_repr(tmp_path):
    bo = BoNapDuLieu([NapCsv("x.csv"), NapJson("y.json")])
    assert len(bo) == 2
    assert repr(bo) == "BoNapDuLieu([NapCsv, NapJson])"


def test_bo_nap_du_lieu_tu_choi_nguon_sai():
    with pytest.raises(TypeError):
        BoNapDuLieu().them("khong phai nguon")