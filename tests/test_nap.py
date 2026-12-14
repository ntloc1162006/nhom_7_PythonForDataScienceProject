"""Kiem thu khau nap du lieu."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from chuoi_cung_ung.cau_hinh import CauHinh, LoiCauHinh  # noqa: E402

from chuoi_cung_ung.lop_co_so import (  # noqa: E402
    BangRongError,
    LoiDuAn,
    NguonDuLieu,
    NguonLoiError,
)
from chuoi_cung_ung.nap import (  # noqa: E402
    BoNapDuLieu,
    NapApiPhanTrang,
    NapCsv,
    NapJson,
    nap_du_lieu,
)


def test_nap_du_lieu_csv_thuong(tmp_path):
    tep = tmp_path / "a.csv"
    tep.write_text("a,b\n1,2\n3,4\n", encoding="utf-8")
    bang = nap_du_lieu(tep)
    assert list(bang.columns) == ["a", "b"]
    assert len(bang) == 2


def test_nap_du_lieu_json_thuong(tmp_path):
    tep = tmp_path / "a.json"
    tep.write_text('[{"a": 1, "b": 2}, {"a": 3, "b": 4}]', encoding="utf-8")
    assert len(nap_du_lieu(str(tep))) == 2


def test_nap_du_lieu_bang_rong(tmp_path):
    tep = tmp_path / "rong.csv"
    tep.write_text("", encoding="utf-8")
    with pytest.raises(BangRongError):
        nap_du_lieu(tep)


def test_nap_du_lieu_chi_co_tieu_de(tmp_path):
    tep = tmp_path / "tieu_de.csv"
    tep.write_text("a,b\n", encoding="utf-8")
    with pytest.raises(BangRongError):
        nap_du_lieu(tep)


def test_nap_du_lieu_khong_co_tep(tmp_path):
    with pytest.raises(NguonLoiError):
        nap_du_lieu(tmp_path / "khong_ton_tai.csv")


def test_nap_du_lieu_dinh_dang_la(tmp_path):
    tep = tmp_path / "a.xyz"
    tep.write_text("x", encoding="utf-8")
    with pytest.raises(NguonLoiError):
        nap_du_lieu(tep)


def test_nap_csv_doc_dau_phan_cach_khac(tmp_path):
    tep = tmp_path / "a.csv"
    tep.write_text("a;b\n1;2\n", encoding="utf-8")
    bang = NapCsv(tep, dau_phan_cach=";").doc()
    assert list(bang.columns) == ["a", "b"]


def test_nap_json_khong_co_tep(tmp_path):
    with pytest.raises(NguonLoiError):
        NapJson(tmp_path / "khong_ton_tai.json").doc()


def test_nguon_du_lieu_khong_khoi_tao_duoc():
    with pytest.raises(TypeError):
        NguonDuLieu()


def test_ngoai_le_con_ke_thua_loi_du_an():
    assert issubclass(BangRongError, LoiDuAn)
    assert issubclass(NguonLoiError, LoiDuAn)


def test_nap_api_phan_trang_dung_bo_dem(tmp_path, monkeypatch):
    so_lan_goi = []

    def gia_lap_get(url, params=None, timeout=None):
        so_lan_goi.append(params["page"])

        class PhanHoi:
            def raise_for_status(self):
                pass

            def json(self):
                return [{"x": params["page"]}] if params["page"] <= 2 else []

        return PhanHoi()

    monkeypatch.setattr("chuoi_cung_ung.nap.requests.get", gia_lap_get)
    nguon = NapApiPhanTrang("http://gia.lap/api", thu_muc_dem=tmp_path)

    assert len(nguon.doc()) == 2
    assert nguon.tep_dem.is_file()

    so_lan_truoc = len(so_lan_goi)
    nguon.doc()
    assert len(so_lan_goi) == so_lan_truoc


def test_bo_nap_du_lieu_len_va_repr():
    bo = BoNapDuLieu([NapCsv("x.csv"), NapJson("y.json")])
    assert len(bo) == 2
    assert repr(bo) == "BoNapDuLieu([NapCsv, NapJson])"


def test_bo_nap_du_lieu_tu_choi_nguon_sai():
    with pytest.raises(NguonLoiError):
        BoNapDuLieu().them("khong phai nguon")

def test_nap_csv_doc_dung_ma_hoa_du_phong(tmp_path):
    tep = tmp_path / "cp1252.csv"
    tep.write_bytes("ten,gia\ncafé,5\n".encode("cp1252"))
    bang = NapCsv(tep).doc()
    assert bang["ten"][0] == "café"


def test_nap_csv_doc_loi_ma_hoa(tmp_path):
    tep = tmp_path / "hong.csv"
    tep.write_bytes(b"a,b\n\x81,1\n")
    with pytest.raises(NguonLoiError):
        NapCsv(tep).doc()


def test_cau_hinh_lay_khoa_long():
    cau_hinh = CauHinh({"seed": 7, "nguon_du_lieu": {"csv": {"duong_dan": "a.csv"}}})
    assert cau_hinh.lay("seed") == 7
    assert cau_hinh.lay("nguon_du_lieu.csv.duong_dan") == "a.csv"


def test_cau_hinh_lay_thieu_khoa():
    with pytest.raises(LoiCauHinh):
        CauHinh({"seed": 7}).lay("khong_co")

def test_cau_hinh_cac_nguon_thuong():
    cau_hinh = CauHinh({"nguon_du_lieu": [{"ten": "a", "loai": "csv", "duong_dan": "a.csv"}]})
    assert cau_hinh.cac_nguon[0]["duong_dan"] == "a.csv"


def test_cau_hinh_cac_nguon_thieu_khoa():
    with pytest.raises(LoiCauHinh):
        CauHinh({"nguon_du_lieu": [{"ten": "a"}]}).cac_nguon