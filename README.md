# Phan tich bien dong doanh thu, hieu qua van hanh chuoi cung ung va hanh vi truy cap web cua DataCo Global

Đồ án cuối kỳ học phần **MTH10605 — Python cho Khoa học Dữ liệu** (Nhóm 07).

## Cau hoi phan tich

> **Câu hỏi tổng quát:** Doanh thu, lợi nhuận và hiệu quả giao hàng của DataCo Global biến động như thế nào theo phân khúc khách hàng, danh mục sản phẩm, phương thức vận chuyển và thời gian; và hành vi truy cập web có mối liên hệ ra sao với doanh thu bán hàng?

Để trả lời bằng số liệu và biểu đồ, đồ án tập trung vào 5 nhóm câu hỏi nghiệp vụ:
1. **Tổng quan doanh thu, lợi nhuận & giao trễ:** Tổng doanh thu thực tế, tổng lợi nhuận dòng đơn, biên lợi nhuận tổng thể và tỷ lệ giao trễ toàn hệ thống hiện ở mức nào?
2. **Xu hướng theo thời gian (tháng):** Doanh thu và lợi nhuận biến động ra sao qua các tháng?
3. **Phân khúc khách hàng & phương thức thanh toán:** Phân khúc khách hàng (`Consumer`, `Corporate`, `Home Office`) đóng góp doanh thu chênh lệch như thế nào?
4. **Danh mục sản phẩm & vận chuyển:** Danh mục sản phẩm nào dẫn đầu doanh thu bán chạy và phương thức vận chuyển nào có độ trễ giao hàng cao nhất?
5. **Hành vi truy cập web & chuyển đổi:** Lượt xem web từ nhật ký truy cập tương quan với doanh thu ở mức nào ở cấp sản phẩm và cấp danh mục?

## Nguon du lieu

Bộ dữ liệu được lấy từ nguồn mở Kaggle phục vụ mục đích học tập:
- **Kho dữ liệu:** [DataCo Smart Supply Chain for Big Data Analysis](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis)

| Tên nguồn | Tệp đặt trong `data/raw/` | Kích thước | Số dòng × Số cột | Mã hoá | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Đơn hàng DataCo | `data/raw/DataCoSupplyChainDataset.csv` | ~91,47 MB | `180.519 × 53` | `cp1252` / `latin-1` | Dữ liệu đơn hàng, sản phẩm, phân khúc, doanh thu, lợi nhuận và giao hàng (`2015-01` đến `2018-01`). |
| Nhật ký truy cập | `data/raw/tokenized_access_logs.csv` | ~55,40 MB | `469.977 × 8` | `utf-8` | Nhật ký truy cập trang sản phẩm và thao tác giỏ hàng (`09/2017` đến `01/2018`). |

- Toàn bộ các cột định danh cá nhân (PII như `Customer Fname`, `Customer Lname`, `Customer Email`, `Customer Password`, `Customer Street`, `Customer Zipcode`, `Order Zipcode`, `Latitude`, `Longitude`, `ip`) đều được loại bỏ trong khâu làm sạch theo Mục 3.11.
- Ý nghĩa, đơn vị và miền giá trị của từng cột sau làm sạch được mô tả đầy đủ trong `tai_lieu/tu_dien_du_lieu.md`.

## Cach chay

### 1. Chuẩn bị dữ liệu thô
Tải 2 tệp `DataCoSupplyChainDataset.csv` và `tokenized_access_logs.csv` từ Kaggle và đặt vào thư mục `data/raw/` ở gốc kho mã (tuyệt đối không sửa đổi thủ công các tệp trong `data/raw/`).

### 2. Tạo môi trường ảo và cài đặt phụ thuộc

**Trên Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Trên Linux / macOS:**
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Chạy kiểm thử tự động (`pytest`)
```bash
pytest -q
```


### 4. Chạy toàn bộ chương trình
```bash
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Hoặc chạy riêng từng giai đoạn:
```bash
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

Kết quả đầu ra được sinh tự động vào thư mục `ket_qua/` gồm: `ket_qua/tom_tat.json`, `ket_qua/nhat_ky.log`, các bảng `.csv` trong `ket_qua/bang/` và 5 biểu đồ `.png` trong `ket_qua/hinh/`.

## Cau truc thu muc

```text
nhom_7_PythonForDataScienceProject/
|-- README.md
|-- PHAN_CONG.md
|-- requirements.txt
|-- cau_hinh.yaml
|-- chay.py
|-- .gitignore
|-- data/
|   |-- raw/                        # Du lieu goc, chi doc
|   |-- external/                   # Bang tra cuu ngoai (neu co)
|   |-- interim/                    # Du lieu trung gian sinh tu ma
|   `-- processed/                  # Du lieu sach dung cho phan tich
|-- src/
|   `-- chuoi_cung_ung/
|       |-- __init__.py             # Xuat dung 6 ham cong khai
|       |-- cau_hinh.py             # Doc cau_hinh.yaml, kiem tra gia tri
|       |-- lop_co_so.py            # Lop truu tuong va ngoai le du an
|       |-- nap.py                  # Cac lop va ham nap du lieu
|       |-- lam_sach.py             # Cac lop va ham lam sach, hop nhat
|       |-- phan_tich.py            # Cac lop va ham tong hop, tra loi cau hoi
|       `-- bieu_do.py              # Cac lop va ham ve bieu do
|-- tests/
|   |-- du_lieu_mau/                # Tep nho phuc vu kiem thu (< 100 KB)
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb
|-- ket_qua/
|   |-- hinh/                       # Bieu do PNG (>= 150 dpi)
|   |-- bang/                       # Bang ket qua CSV
|   |-- tom_tat.json                # Tong hop so lieu chinh (UTF-8)
|   `-- nhat_ky.log                 # Nhat ky lan chay gan nhat
`-- tai_lieu/
    |-- BAO_CAO.pdf
    |-- SLIDE.pdf
    `-- tu_dien_du_lieu.md
```

## Danh sach lop

| Tên lớp | Tệp chứa lớp | Trách nhiệm |
| :--- | :--- | :--- |
| `LoiCauHinh` | `src/chuoi_cung_ung/cau_hinh.py` | Báo lỗi khi đọc hoặc kiểm tra tính hợp lệ của tệp cấu hình YAML. |
| `CauHinh` | `src/chuoi_cung_ung/cau_hinh.py` | Đọc, lưu giữ và cung cấp các tham số, đường dẫn từ `cau_hinh.yaml`. |
| `LoiDuAn` | `src/chuoi_cung_ung/lop_co_so.py` | Lớp ngoại lệ cơ sở chung cho mọi lỗi chủ động phát ra trong dự án. |
| `ThieuCotError` | `src/chuoi_cung_ung/lop_co_so.py` | Báo lỗi khi bảng dữ liệu thiếu một hoặc nhiều cột bắt buộc. |
| `BangRongError` | `src/chuoi_cung_ung/lop_co_so.py` | Báo lỗi khi bảng dữ liệu đầu vào không có dòng nào. |
| `NguonLoiError` | `src/chuoi_cung_ung/lop_co_so.py` | Báo lỗi khi nguồn dữ liệu không tồn tại, sai định dạng hoặc không đọc được. |
| `NguonDuLieu` | `src/chuoi_cung_ung/lop_co_so.py` | Lớp trừu tượng (`abc.ABC`) quy định giao diện `doc()` chung cho mọi nguồn dữ liệu. |
| `NapCsv` | `src/chuoi_cung_ung/nap.py` | Đọc dữ liệu từ tệp CSV với cơ chế tự động thử lại bảng mã dự phòng (`utf-8` → `cp1252`). |
| `NapJson` | `src/chuoi_cung_ung/nap.py` | Đọc và làm phẳng dữ liệu từ tệp JSON thành bảng `DataFrame`. |
| `NapApiPhanTrang` | `src/chuoi_cung_ung/nap.py` | Thu thập dữ liệu từ REST API có phân trang và lưu bộ đệm vào `data/raw/`. |
| `BoNapDuLieu` | `src/chuoi_cung_ung/nap.py` | Quản lý danh sách các nguồn `NguonDuLieu` theo quan hệ chứa và nạp tuần tự. |
| `CotToanThieuError` | `src/chuoi_cung_ung/lam_sach.py` | Báo lỗi khi một cột giữ lại chứa 100% giá trị thiếu (`bieu_do.py` cũng định nghĩa lớp tương thích cùng tên). |
| `LoaiBanGhiTrung` | `src/chuoi_cung_ung/lam_sach.py` | Loại bỏ bản ghi trùng lặp theo tập cột cấu hình và đếm số dòng bị loại. |
| `ChuanHoaKieu` | `src/chuoi_cung_ung/lam_sach.py` | Ép kiểu cột ngày giờ và cột số về đúng định dạng đích theo cấu hình. |
| `ChuanHoaDanhMuc` | `src/chuoi_cung_ung/lam_sach.py` | Chuẩn hoá khoảng trắng, ánh xạ giá trị danh mục, phục hồi dữ liệu trượt cột và gắn hậu tố bộ phận cho tên danh mục ứng với nhiều mã khác nhau. |
| `XuLyGiaTriThieu` | `src/chuoi_cung_ung/lam_sach.py` | Kiểm tra cột toàn thiếu và xử lý thiếu theo 3 nhóm vai trò cột (loại dòng, điền mặc định, giữ thiếu). |
| `HopNhatNguon` | `src/chuoi_cung_ung/lam_sach.py` | Tổng hợp nhật ký truy cập theo khoá sản phẩm, ghép trái vào đơn hàng theo quan hệ many-to-one và thống kê khoá khớp, không khớp giữa hai nguồn. |
| `BoLamSach` | `src/chuoi_cung_ung/lam_sach.py` | Điều phối quy trình làm sạch đơn hàng, nhật ký và hợp nhất hai nguồn từ `cau_hinh.yaml`. |
| `BoTongHop` | `src/chuoi_cung_ung/phan_tich.py` | Thực hiện tổng hợp dữ liệu bảng bằng `groupby`, bảng chéo và cửa sổ trượt theo tháng. |
| `ChiSoThongKe` | `src/chuoi_cung_ung/phan_tich.py` | Tính toán các chỉ số thống kê mô tả (tổng, trung bình, tỷ lệ, biên lợi nhuận, tương quan) bằng NumPy. |
| `TraLoiCauHoi` | `src/chuoi_cung_ung/phan_tich.py` | Tổng hợp các bảng chi tiết và gom bộ chỉ số trả lời câu hỏi vào từ điển `ket_qua`. |
| `LoiCauHinhBieuDoError` | `src/chuoi_cung_ung/bieu_do.py` | Báo lỗi khi tham số cấu hình vẽ biểu đồ không hợp lệ (như `dpi < 150`). |
| `BieuDoCoSo` | `src/chuoi_cung_ung/bieu_do.py` | Lớp trừu tượng (`abc.ABC`) định nghĩa giao diện `ve()`, kiểm tra dữ liệu và xuất ảnh PNG chuẩn. |
| `BieuDoSoSanhNhom` | `src/chuoi_cung_ung/bieu_do.py` | Vẽ biểu đồ cột đứng hoặc cột ngang so sánh chỉ số tổng hợp giữa các nhóm. |
| `BieuDoPhanBo` | `src/chuoi_cung_ung/bieu_do.py` | Vẽ biểu đồ hộp (`boxplot`) theo nhóm hoặc biểu đồ tần suất (`histogram`) kèm trung bình và trung vị. |
| `BieuDoChuoiThoiGian` | `src/chuoi_cung_ung/bieu_do.py` | Vẽ biểu đồ đường theo kỳ thời gian kèm đường trung bình trượt. |
| `BieuDoTuongQuan` | `src/chuoi_cung_ung/bieu_do.py` | Vẽ biểu đồ phân tán thể hiện tương quan giữa lượt xem web và doanh thu kèm đường xu hướng. |
| `BoVeBieuDo` | `src/chuoi_cung_ung/bieu_do.py` | Điều phối tập hợp 5 đối tượng `BieuDoCoSo` theo quan hệ chứa để xuất đồng bộ bộ biểu đồ kết quả. |
| `DinhDangGonGang` | `chay.py` | Định dạng dòng nhật ký chuẩn thời gian, cấp độ và nội dung ghi vào `ket_qua/nhat_ky.log`. |
| `GhiTomTat` | `chay.py` | Lưu các bảng tổng hợp CSV và tệp `ket_qua/tom_tat.json` mã hoá UTF-8. |
| `DieuPhoi4GiaiDoan` | `chay.py` | Điều phối thực thi tuần tự 4 giai đoạn `nap`, `lam-sach`, `phan-tich`, `bieu-do` qua tham số dòng lệnh. |

## Quyet dinh lam sach du lieu

Thứ tự xử lý cố định do nhóm thiết kế là `LoaiBanGhiTrung → ChuanHoaKieu → ChuanHoaDanhMuc → XuLyGiaTriThieu`. Cách sắp xếp này giúp loại bỏ bản ghi trùng trước khi thống kê các khuyết tật khác, giữ đủ `ip` trước khi khử trùng bảng nhật ký, chuyển cột ngày sang kiểu `datetime` trước khi chuẩn hoá chuỗi và xử lý giá trị thiếu theo đúng vai trò từng cột ở bước cuối.

- **Thống kê đo thực tế trên bảng Đơn hàng (`180.519` dòng thô → `180.519 × 35` cột sạch):** `gia_tri_thieu = 336.209` ô, `ban_ghi_trung = 0` dòng, `kieu_sai = 361.038` ô, `danh_muc_chuan_hoa = 136.335` ô.
- **Thống kê đo thực tế trên bảng Nhật ký truy cập (`469.977` dòng thô → `466.728 × 7` cột sạch):** `gia_tri_thieu = 0` ô, `ban_ghi_trung = 3.249` dòng, `kieu_sai = 466.728` ô, `danh_muc_chuan_hoa = 480.100` ô.
- *Diễn giải khóa `kieu_sai`:* Trong thống kê công khai 4 khoá, `kieu_sai` ghi nhận số ô được chuẩn hoá kiểu dữ liệu từ chuỗi CSV sang kiểu đích (`datetime64` / số), bao gồm cả các giá trị hợp lệ nhưng lưu dưới dạng chuỗi trong CSV; trên dữ liệu hiện tại có **`0` ô ngày lỗi định dạng phải chuyển thành `NaT`**.

| Khuyết tật | Cách xử lý | Lý do và hệ quả của cách làm khác |
| :--- | :--- | :--- |
| **Giá trị thiếu (`336.209` ô ở bảng Đơn hàng; `0` ô trên 35 cột giữ lại)** | Loại cột rỗng 100% (`Product Description`) và 3 cột PII có ô thiếu (`Order Zipcode`, `Customer Lname`, `Customer Zipcode`). Trên 35 cột giữ lại: bỏ dòng thiếu cột bắt buộc, điền `"Khong xac dinh"` cho cột mô tả, giữ `NA`/`NaT` ở cột không bắt buộc và báo `CotToanThieuError` nếu cột giữ lại trống 100%. | Dùng `dropna()` toàn bảng sẽ mất 100% đơn hàng do `Product Description` trống hoàn toàn; điền trung vị sẽ làm sai lệch số liệu tài chính. |
| **Bản ghi trùng (`0` dòng Đơn hàng; `3.249` dòng Nhật ký)** | Khử `3.249` dòng trùng toàn phần trên đủ 8 cột của Nhật ký trước khi xóa `ip` (`469.977 → 466.728` dòng). Bảng Đơn hàng chỉ khử trùng toàn phần (`0` dòng), không khử theo `(Order Id, Product Card Id)`. | Xóa `ip` trước khi loại bỏ bản ghi trùng sẽ loại nhầm `28.593` lượt xem hợp lệ khác IP; khử theo `(Order Id, Product Card Id)` sẽ mất nhầm `20.756` dòng đơn hàng. |
| **Kiểu dữ liệu sai (`361.038` ô ngày Đơn hàng; `466.728` ô ngày Nhật ký được chuẩn hoá kiểu)** | Ép `ngay_dat_hang`, `ngay_giao_hang` và `thoi_diem_truy_cap` sang `datetime` theo đúng định dạng `%m/%d/%Y %H:%M` trong `cau_hinh.yaml` (`0` lỗi `NaT`); chuẩn hoá cột số về `int64`/`Int64` và `float64`. | Giữ dữ liệu dạng chuỗi sẽ làm sắp xếp thời gian sai thứ tự chữ cái và không tách được tháng/năm; ép thành định dạng đúng. |
| **Danh mục chưa chuẩn hoá (`136.335` ô Đơn hàng; `480.100` ô Nhật ký)** | Cắt và gộp khoảng trắng thừa ở 2 bảng; đổi `'EE. UU.' → 'Estados Unidos'`; sửa 3 dòng trượt mã bưu chính về `'CA'`; khôi phục 8 địa danh dấu `?` qua `cau_hinh.yaml`; gắn hậu tố bộ phận phân biệt `'Electronics (Footwear)'` và `'Electronics (Outdoors)'`. | Không chuẩn hoá chuỗi và `'EE. UU.'` sẽ tách rời các nhóm cùng tên và làm giảm tỷ lệ khớp khoá; không gắn hậu tố bộ phận sẽ gộp nhầm hai danh mục `'Electronics'` khác nhau. |
| **Thông tin cá nhân PII & cột dư thừa (`18` cột Đơn hàng; bỏ `ip` ở Nhật ký; `duong_dan` chỉ giữ tạm để trích hành vi)** | Loại 9 cột PII/tọa độ, 3 cột rác và 6 cột bản sao 100% ở Đơn hàng; loại `ip` ở Nhật ký sau khử trùng và chỉ dùng `duong_dan` để trích lượt xem / `/add_to_cart` trước khi bỏ. | Giữ PII vi phạm Mục 3.11; giữ các cột trùng giá trị 100% (như `Sales per customer`) dễ gây nhầm lẫn khi phân tích. |
| **Hợp nhất hai nguồn & khoá không khớp (`180.519 × 39` cột cuối)** | Gom Nhật ký theo tên sản phẩm chuẩn hoá về `76` dòng duy nhất, ghép `left merge` (`many_to_one`) vào Đơn hàng, tạo cờ `co_du_lieu_nhat_ky` và điền `0` cho `12.532` dòng không khớp (`93,06%` khớp). | `merge` trực tiếp không gom nhóm sẽ nhân bản hàng trăm triệu dòng; ghép theo `(Product, Thang)` chỉ khớp `2,90%` do nhật ký chỉ phủ 5 tháng cuối (`09/2017–01/2018`). |

## Ket qua chinh

Các con số dưới đây được sinh trực tiếp từ `python chay.py --giai-doan tat-ca` và trùng khớp với `ket_qua/tom_tat.json`:

| Chỉ số (`ket_qua/tom_tat.json`) | Giá trị | Ý nghĩa |
| :--- | :--- | :--- |
| `so_dong_phan_tich` | `180.519` | Tổng số dòng mặt hàng đơn hàng sau làm sạch và hợp nhất |
| `so_don_hang_duy_nhat` | `65.752` | Tổng số đơn hàng duy nhất (`ma_don_hang`) |
| `so_khach_hang_duy_nhat` | `20.652` | Tổng số khách hàng duy nhất (`ma_khach_hang`) |
| `tong_doanh_thu_thuc` | `33.054.402,38` USD | Tổng doanh thu thực tế sau chiết khấu |
| `tong_loi_nhuan_dong_don` | `3.966.902,97` USD | Tổng lợi nhuận dòng đơn hàng |
| `bien_loi_nhuan_pct` | `12,0` % | Biên lợi nhuận tổng thể trên doanh thu thực |
| `ty_le_giao_tre_pct` | `54,83` % | Tỷ lệ dòng đơn hàng có nguy cơ giao trễ |
| `so_ngay_giao_thuc_te_tb` | `3,5` ngày | Số ngày giao hàng thực tế trung bình |
| `so_ngay_giao_du_kien_tb` | `2,93` ngày | Số ngày giao hàng dự kiến trung bình |
| `so_san_pham_duy_nhat` | `118` | Số sản phẩm duy nhất trong tập dữ liệu |
| `tong_luot_xem_cac_sp` | `307.791` | Tổng lượt xem web trên các sản phẩm duy nhất |
| `tong_luot_them_gio_cac_sp` | `122.129` | Tổng lượt thêm vào giỏ hàng trên các sản phẩm duy nhất |
| `tuong_quan_xem_doanh_thu_sp` | `0,6935` | Hệ số tương quan Pearson giữa lượt xem và doanh thu ở cấp sản phẩm (ở cấp danh mục là `0,53`) |
| `danh_muc_doanh_thu_cao_nhat` | `Fishing` | Danh mục sản phẩm đạt doanh thu thực cao nhất |
| `hinh_thuc_giao_tre_nhat` | `First Class` | Phương thức vận chuyển có tỷ lệ giao trễ cao nhất |

**Các tệp kết quả xuất ra trong `ket_qua/`:**
- Bảng CSV (`ket_qua/bang/`): `tong_hop_danh_muc.csv`, `tong_hop_hinh_thuc_giao.csv`, `tong_hop_san_pham_web.csv`.
- Biểu đồ PNG (`ket_qua/hinh/`): `h1_doanh_thu_theo_phan_khuc.png`, `h2_top_danh_muc_ban_chay.png`, `h3_phan_bo_do_tre_giao_hang.png`, `h4_bien_dong_doanh_thu_theo_thoi_gian.png`, `h5_tuong_quan_truy_cap_doanh_thu.png`.

## Moi truong

- **Hệ điều hành đã chạy thử:** Windows 11 
- **Phiên bản Python:** `3.13.9`
- **Giá trị `seed` cố định:** `20262`
- **Thư viện phụ thuộc (`requirements.txt`):** `numpy==2.5.5`, `pandas==3.1.2`, `PyYAML==6.0.4`, `requests==2.34.2`, `pytest==9.2.0`, `matplotlib==3.11.2`.
