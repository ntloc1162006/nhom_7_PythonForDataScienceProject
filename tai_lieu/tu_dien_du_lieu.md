# Từ điển Dữ liệu — Đồ án Nhóm 07 (MTH10605)

Tài liệu mô tả đầy đủ lược đồ, kiểu dữ liệu, đơn vị đo, miền giá trị thực tế và quy tắc làm sạch của bảng dữ liệu sạch đầu ra (`data/processed/`) phục vụ đề tài: **"Phân tích về biến động doanh thu và hiệu quả vận hành của chuỗi cung ứng của công ty DataCo Global"**.

> Mọi con số, kiểu dữ liệu (`dtype`) và miền giá trị dưới đây được đo trực tiếp bằng mã Python trên `data/raw/` trong môi trường `Python 3.12.10` và `pandas 3.1.2`.

---

## 1. Tổng quan nguồn dữ liệu và bảng đầu ra

| Hạng mục | Nguồn 1: Đơn hàng (`Orders`) | Nguồn 2: Nhật ký truy cập (`Logs`) | Bảng sạch sau hợp nhất (`data/processed/`) |
| :--- | :--- | :--- | :--- |
| **Tên tệp** | `data/raw/DataCoSupplyChainDataset.csv` | `data/raw/tokenized_access_logs.csv` | Sinh tự động từ mã (`chay.py --giai-doan lam-sach`) |
| **Đường dẫn nguồn (Kaggle)** | [DataCoSupplyChainDataset.csv](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis?select=DataCoSupplyChainDataset.csv) | [tokenized_access_logs.csv](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis?select=tokenized_access_logs.csv) | Hợp nhất từ 2 nguồn Kaggle đã đăng ký & duyệt Tuần 11 |
| **Dung lượng** | `95,91 MB` (`91,47 MiB`) | `95,45 MB` (`91,02 MiB`) | Tổng 2 tệp gốc = `191,36 MB` (`< 200 MB`) |
| **Bảng mã (encoding)** | `cp1252` | `utf-8` | `utf-8` |
| **Số dòng × Số cột** | `180.519 × 53` | `469.977 × 8` | **`180.519 × 39`** (`35` cột `Orders` + `4` cột `Logs`) |
| **Đơn vị mỗi dòng** | 1 mặt hàng trong 1 đơn hàng (`Order Item Id`) | 1 bản ghi sự kiện clickstream | 1 mặt hàng trong 1 đơn hàng (`ma_dong_don_hang`) |
| **Khoảng thời gian** | `2015-01-01 00:00:00` → `2018-01-31 23:38:00` (37 tháng lịch, `1.127/1.127` ngày liên tục, `0` ngày trống) | `2017-09-01 06:00:00` → `2018-01-31 23:58:00` (5 tháng cuối) | Đơn hàng: 37 tháng; đặc trưng web: kỳ mẫu 5 tháng cuối |
| **Giấy phép (Kaggle)** | `CC0: Public Domain` ([creativecommons.org/publicdomain/zero/1.0/](https://creativecommons.org/publicdomain/zero/1.0/)) *(hiển thị tại trang Kaggle lúc truy cập)* | `CC0: Public Domain` ([creativecommons.org/publicdomain/zero/1.0/](https://creativecommons.org/publicdomain/zero/1.0/)) *(hiển thị tại trang Kaggle lúc truy cập)* | Đạt Điều kiện 5, Mục 3.11 (dùng cho mục đích học tập) |

- **Nguồn sử dụng và trích dẫn gốc:** Nhóm sử dụng trực tiếp 2 tệp tải từ nguồn Kaggle đã đăng ký và được duyệt ở Tuần 11 (`CC0: Public Domain`). Trích dẫn công bố gốc để ghi công tác giả: Constante, F., Silva, F., & Pereira, A. (2019), *DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS*, Mendeley Data, Version 5, DOI: `10.17632/8gx2fvg2k6.5` (giấy phép gốc: `CC BY 4.0`).
- **Đối chiếu số dòng khai báo lúc đăng ký:** Bản đăng ký Tuần 11 ghi `181.501` dòng; đo trực tiếp trên tệp CSV thật là **`180.519` dòng** (`65.752` đơn hàng duy nhất, `20.652` khách hàng duy nhất). Toàn bộ tài liệu và mã nguồn sử dụng con số thực tế **`180.519`**.
- **Quy ước đặt tên cột:** `snake_case` tiếng Việt không dấu, thống nhất với toàn bộ mã nguồn của gói `chuoi_cung_ung` (tuân thủ Mục 5.6).

---

## 2. Từ điển 35 cột sạch từ bảng Đơn hàng (`Orders`)

Tất cả 35 cột dưới đây có **`0` giá trị thiếu (`NaN = 0`)** và **`0` chuỗi rỗng / giá trị thiếu ẩn** sau khi làm sạch trên bộ DataCo gốc. Với dữ liệu mới cùng lược đồ, `XuLyGiaTriThieu` áp dụng 3 nhóm quy tắc từ `cau_hinh.yaml` (`loai_dong` cho cột bắt buộc, `dien_mac_dinh` điền `"Khong xac dinh"` cho cột mô tả, `giu_thieu` giữ nguyên `NA`/`NaT` cho ô thiếu lẻ tẻ ở cột không bắt buộc) và luôn phát sinh `CotToanThieuError` nếu bất kỳ cột giữ lại nào thiếu 100%.

| # | Tên cột sạch | Tên cột gốc | `dtype` (`pandas 3.1.2`) | Đơn vị | Miền giá trị thực tế đo được | Ý nghĩa & xử lý làm sạch |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `ma_dong_don_hang` | `Order Item Id` | `int64` | Mã định danh | `1 .. 180.519` (`180.519` giá trị duy nhất) | Khóa chính duy nhất của từng dòng mặt hàng trong đơn |
| 2 | `ma_don_hang` | `Order Id` | `int64` | Mã định danh | `1 .. 77.204` (`65.752` đơn duy nhất) | Mã đơn hàng; một đơn hàng có thể gồm nhiều dòng mặt hàng |
| 3 | `ma_khach_hang` | `Customer Id` | `int64` | Mã định danh | `1 .. 20.757` (`20.652` khách duy nhất) | Mã định danh nội bộ của khách hàng, không trực tiếp tiết lộ họ tên hay thông tin liên hệ trong bảng dữ liệu |
| 4 | `ngay_dat_hang` | `order date (DateOrders)` | `datetime64[us]` | Thời điểm (`YYYY-MM-DD HH:MM:SS`) | `2015-01-01 00:00:00` .. `2018-01-31 23:38:00` (`65.752` mốc) | Thời điểm đặt hàng; ép từ chuỗi (`str`) theo định dạng tường minh `%m/%d/%Y %H:%M` (`cau_hinh.yaml`) sang `datetime64[us]`, `0` lỗi `NaT` |
| 5 | `ngay_giao_hang` | `shipping date (DateOrders)` | `datetime64[us]` | Thời điểm (`YYYY-MM-DD HH:MM:SS`) | `2015-01-03 00:00:00` .. `2018-02-06 22:14:00` (`63.701` mốc) | Thời điểm giao hàng; ép từ chuỗi (`str`) theo định dạng tường minh `%m/%d/%Y %H:%M` (`cau_hinh.yaml`) sang `datetime64[us]`, `0` lỗi `NaT`, `0` dòng nhỏ hơn `ngay_dat_hang` |
| 6 | `phan_khuc_khach_hang` | `Customer Segment` | `str` | Danh mục | `Consumer`, `Corporate`, `Home Office` (3 giá trị) | Phân khúc khách hàng (trục chính trả lời vế 1 câu hỏi) |
| 7 | `thi_truong` | `Market` | `str` | Danh mục | `Africa`, `Europe`, `LATAM`, `Pacific Asia`, `USCA` (5 giá trị) | Thị trường bán hàng cấp châu lục/khu vực lớn |
| 8 | `khu_vuc_dat_hang` | `Order Region` | `str` | Danh mục | `23` khu vực (giá trị đại diện: `Central America`, `Western Europe`, `South America`) | Khu vực nhận hàng; đã cắt khoảng trắng thừa (`17.925` dòng) & gộp khoảng trắng liên tiếp (`4.045` dòng) |
| 9 | `quoc_gia_dat_hang` | `Order Country` | `str` | Danh mục | `164` quốc gia (giá trị đại diện: `Estados Unidos`, `Francia`, `México`) | Quốc gia nhận hàng (giữ tên tiếng Tây Ban Nha từ hệ thống nguồn) |
| 10 | `tinh_bang_dat_hang` | `Order State` | `str` | Danh mục | `1.089` tỉnh/bang (giá trị đại diện: `Inglaterra`, `California`, `Isla de Francia`) | Tỉnh/bang nhận hàng; đã khôi phục `6` địa danh lỗi dấu `?` (`293` dòng — xem Bảng truy vết Mục 4.2) qua `cau_hinh.yaml` |
| 11 | `thanh_pho_dat_hang` | `Order City` | `str` | Danh mục | `3.597` thành phố (giá trị đại diện: `Santo Domingo`, `New York City`, `Los Angeles`) | Thành phố nhận hàng; đã khôi phục `6` địa danh lỗi dấu `?` (`130` dòng — xem Bảng truy vết Mục 4.2) qua `cau_hinh.yaml` |
| 12 | `quoc_gia_khach_hang` | `Customer Country` | `str` | Danh mục | `Estados Unidos`, `Puerto Rico` (2 giá trị) | Quốc gia của khách hàng; đã chuẩn hóa `'EE. UU.'` → `'Estados Unidos'` (`111.146` dòng) để đồng bộ với `quoc_gia_dat_hang` |
| 13 | `tinh_bang_khach_hang` | `Customer State` | `str` | Mã bang (2 chữ) | `44` mã bang (giá trị đại diện: `PR`, `CA`, `NY`) | Mã bang của khách hàng; đã sửa `3` dòng bị trượt mã bưu chính (`95758`, `91732`) về đúng `'CA'` |
| 14 | `thanh_pho_khach_hang` | `Customer City` | `str` | Danh mục | `563` giá trị duy nhất (giá trị đại diện: `Caguas`, `Chicago`, `Los Angeles`, `Khong xac dinh`) | Thành phố của khách hàng; `3` dòng bị trượt mã bang `'CA'` được điền `'Khong xac dinh'` |
| 15 | `ma_bo_phan` | `Department Id` | `int64` | Mã định danh | `2 .. 12` (`11` giá trị) | Mã bộ phận hàng hóa (quan hệ 1–1 với `ten_bo_phan`) |
| 16 | `ten_bo_phan` | `Department Name` | `str` | Danh mục | `Apparel`, `Book Shop`, `Discs Shop`, `Fan Shop`, `Fitness`, `Footwear`, `Golf`, `Health and Beauty`, `Outdoors`, `Pet Shop`, `Technology` (11 giá trị) | Tên bộ phận hàng hóa; đã cắt khoảng trắng thừa (`362` dòng) |
| 17 | `ma_danh_muc` | `Category Id` | `int64` | Mã định danh | `2 .. 76` (`51` giá trị) | Mã phân mục sản phẩm (quan hệ 1–1 với `ten_danh_muc` sau bước tách hậu tố) |
| 18 | `ten_danh_muc` | `Category Name` | `str` | Danh mục | `51` phân mục (giá trị đại diện: `Cleats`, `Men's Footwear`, `Women's Apparel`, `Electronics (Footwear)`, `Electronics (Outdoors)`) | Tên phân mục sản phẩm; đã chuẩn hóa khoảng trắng (`1.475` dòng) và tách tự động các tên trùng nhiều mã bằng hậu tố `(ten_bo_phan)` (`3.156` dòng) |
| 19 | `ma_san_pham` | `Product Card Id` | `int64` | Mã định danh | `19 .. 1.363` (`118` giá trị) | Mã sản phẩm (đã kiểm chứng song ánh 1–1 tuyệt đối với `ten_san_pham`) |
| 20 | `ten_san_pham` | `Product Name` | `str` | Danh mục / Khóa ghép | `118` sản phẩm (giá trị đại diện: `Perfect Fitness Perfect Rip Deck`, `Nike Men's CJ Elite 2 TD Football Cleat`) | Tên sản phẩm; đã cắt khoảng trắng thừa (`1.774` dòng), dùng dạng chữ thường làm khóa ghép với `Logs` |
| 21 | `phuong_thuc_thanh_toan` | `Type` | `str` | Danh mục | `CASH`, `DEBIT`, `PAYMENT`, `TRANSFER` (4 giá trị) | Phương thức thanh toán của đơn hàng |
| 22 | `don_gia_san_pham` | `Product Price` | `float64` | USD / sản phẩm | `9,9900 .. 1.999,9900` (`75` mức giá) | Đơn giá niêm yết của 1 đơn vị sản phẩm |
| 23 | `so_luong_dat` | `Order Item Quantity` | `int64` | Sản phẩm (chiếc/đơn vị) | `1 .. 5` (`5` giá trị) | Số lượng sản phẩm đặt mua trên dòng đơn hàng |
| 24 | `doanh_thu_gop` | `Sales` | `float64` | USD | `9,9900 .. 1.999,9900` (`193` mức) | Doanh thu gộp trước chiết khấu (`= don_gia_san_pham × so_luong_dat`, sai số làm tròn `≤ 2,3e-5`) |
| 25 | `tien_chiet_khau` | `Order Item Discount` | `float64` | USD | `0,0000 .. 500,0000` (`1.017` mức) | Số tiền chiết khấu trên dòng đơn hàng |
| 26 | `ty_le_chiet_khau` | `Order Item Discount Rate` | `float64` | Tỷ lệ (`0 .. 1`) | `0,0000 .. 0,2500` (`18` mức) | Tỷ lệ chiết khấu (`0%` đến `25%`) |
| 27 | `doanh_thu_thuc` | `Order Item Total` | `float64` | USD | `7,4900 .. 1.939,9900` (`2.927` mức) | Doanh thu thực thu sau chiết khấu (`= doanh_thu_gop − tien_chiet_khau`, sai số làm tròn `≤ 0,01`) |
| 28 | `loi_nhuan_dong_don` | `Order Profit Per Order` | `float64` | USD | `-4.274,9800 .. 911,8000` (`21.998` mức) | Lợi nhuận **riêng của từng dòng mặt hàng** (dù tên gốc ghi `Per Order`, đã kiểm chứng trực tiếp trên `45.902` đơn hàng có từ 2 dòng mặt hàng trở lên: `0 / 45.902` đơn (`0,00%`) lặp cùng giá trị; sai lệch tuyệt đối so với `doanh_thu_thuc × ty_suat_loi_nhuan` có trung bình `0,22` USD, trung vị `0,004` USD, lớn nhất `9,30` USD, `63,78%` dòng `≤ 0,01` USD và `0` dòng vượt biên làm tròn 2 chữ số thập phân của `ty_suat_loi_nhuan` → cộng `.sum()` an toàn) |
| 29 | `ty_suat_loi_nhuan` | `Order Item Profit Ratio` | `float64` | Tỷ lệ | `-2,7500 .. 0,5000` (`162` mức) | Tỷ suất lợi nhuận trên doanh thu dòng đơn hàng |
| 30 | `trang_thai_don_hang` | `Order Status` | `str` | Danh mục | `CANCELED`, `CLOSED`, `COMPLETE`, `ON_HOLD`, `PAYMENT_REVIEW`, `PENDING`, `PENDING_PAYMENT`, `PROCESSING`, `SUSPECTED_FRAUD` (9 giá trị) | Trạng thái xử lý đơn hàng; giữ nguyên đầy đủ để khâu Phân tích tự định nghĩa quy tắc lọc đơn hợp lệ |
| 31 | `hinh_thuc_giao_hang` | `Shipping Mode` | `str` | Danh mục | `First Class`, `Same Day`, `Second Class`, `Standard Class` (4 giá trị) | Gói dịch vụ vận chuyển |
| 32 | `so_ngay_giao_thuc_te` | `Days for shipping (real)` | `int64` | Ngày | `0 .. 6` (`7` giá trị) | Số ngày giao hàng thực tế; nhất quán với `(ngay_giao_hang − ngay_dat_hang)` (`0` dòng lệch `> 1` ngày) |
| 33 | `so_ngay_giao_du_kien` | `Days for shipment (scheduled)` | `int64` | Ngày | `0 .. 4` (`4` giá trị) | Số ngày giao hàng dự kiến theo cam kết vận chuyển |
| 34 | `trang_thai_giao_hang` | `Delivery Status` | `str` | Danh mục | `Advance shipping`, `Late delivery`, `Shipping canceled`, `Shipping on time` (4 giá trị) | Kết quả giao hàng; `Shipping canceled` (`7.754` dòng) khớp 100% với `CANCELED + SUSPECTED_FRAUD` |
| 35 | `nguy_co_giao_tre` | `Late_delivery_risk` | `int64` | Nhị phân (`0` / `1`) | `0 .. 1` (`1`: `98.977` dòng; `0`: `81.542` dòng) | Cờ giao trễ (`1` khớp 100% với `Delivery Status == 'Late delivery'`, `0` cho đúng hẹn/giao sớm/hủy) |

---

## 3. Từ điển 4 cột ghép từ Nhật ký truy cập (`tokenized_access_logs.csv`)

Bốn cột dưới đây được tổng hợp ở **cấp sản phẩm** sau khi loại `3.249` bản ghi trùng hoàn toàn theo đủ 8 trường (trước khi xóa `ip`, còn `466.728` bản ghi trong giai đoạn `2017-09-01` → `2018-01-31`) và ghép vào bảng `Orders` bằng `left merge` (`validate="many_to_one"`).

| # | Tên cột sạch | Nguồn gốc trích xuất | `dtype` (`pandas 3.1.2`) | Đơn vị | Miền giá trị thực tế đo được | Ý nghĩa & quy ước không khớp |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- |
| 36 | `tong_luot_xem_sp` | `url` (chứa `/product/` và không kết thúc `/add_to_cart`) | `int64` | Bản ghi sự kiện | `0 .. 20.059` (trên 76 SP trong `Logs`: `535 .. 20.059`; không khớp = `0`) | Tổng số bản ghi sự kiện xem trang sản phẩm trong kỳ mẫu 5 tháng; tách rời 100% với `tong_luot_them_gio_sp` |
| 37 | `tong_luot_them_gio_sp` | `url` (kết thúc `/add_to_cart`) | `int64` | Bản ghi sự kiện | `0 .. 7.604` (trên 76 SP trong `Logs`: `221 .. 7.604`; không khớp = `0`) | Tổng số bản ghi sự kiện thêm sản phẩm vào giỏ hàng trong kỳ mẫu 5 tháng; tách rời 100% với `tong_luot_xem_sp` |
| 38 | `so_ngay_truy_cap_sp` | `Date` (đếm số ngày `dt.date` duy nhất) | `int64` | Ngày | `0 .. 153` (trên 76 SP trong `Logs`: `134 .. 153`; không khớp = `0`) | Số ngày khác nhau sản phẩm có ghi nhận truy cập trong kỳ 153 ngày (`01/09/2017` – `31/01/2018`) |
| 39 | `co_du_lieu_log` | Cờ `_merge == "both"` | `bool` | Luận lý (`True` / `False`) | `True` (`167.987` dòng / `72` SP), `False` (`12.532` dòng / `46` SP) | Đánh dấu **sản phẩm** có dữ liệu trong tệp `Logs` hay không (tránh nhầm thiếu log với giá trị `0` thực) |

---

## 4. Các cột đã loại bỏ, xác minh điều kiện PII và bảng truy vết sửa giá trị

| Nguồn | Nhóm cột loại bỏ | Số cột | Danh sách cột gốc | Lý do loại bỏ |
| :--- | :--- | :-: | :--- | :--- |
| `Orders` | **PII & tọa độ cá nhân (Mục 3.11)** | `9` | `Customer Fname`, `Customer Lname` (thiếu 8), `Customer Email`, `Customer Password`, `Customer Street`, `Customer Zipcode` (thiếu 3), `Order Zipcode` (thiếu `155.679` = `86,24%`), `Latitude`, `Longitude` | Tuân thủ quy định không dùng thông tin định danh cá nhân (Mục 3.11) và không phục vụ câu hỏi phân tích |
| `Orders` | **Toàn thiếu / hằng số / URL ảnh** | `3` | `Product Description` (thiếu `180.519` = `100%`), `Product Status` (hằng số `0`), `Product Image` (URL ảnh) | Không chứa thông tin phân tích; tránh mang cột toàn thiếu sang khâu phân tích |
| `Orders` | **Trùng lặp 100% giá trị (`max_diff = 0.0`)** | `6` | `Benefit per order` (= `Order Profit Per Order`), `Sales per customer` (= `Order Item Total`), `Order Customer Id` (= `Customer Id`), `Order Item Cardprod Id` (= `Product Card Id`), `Product Category Id` (= `Category Id`), `Order Item Product Price` (= `Product Price`) | Loại bỏ dư thừa tuyệt đối đã kiểm chứng trên toàn bộ `180.519` dòng; bỏ tên `Sales per customer` tránh hiểu nhầm thành tổng doanh số cả đời khách hàng |
| `Logs` | **PII & chuỗi URL sau trích xuất** | `2` | `ip` (địa chỉ IP), `url` (đường dẫn dài sau khi đã trích hành vi xem vs `/add_to_cart` ở `HopNhatNguon`) | Tuân thủ Mục 3.11 (loại `ip` sau bước khử trùng 8 cột) và tinh gọn bảng sạch 39 cột |

### 4.1. Lưu ý về điều kiện dữ liệu cá nhân (Mục 3.11) trên tệp nguồn thô
- Hai tệp `DataCoSupplyChainDataset.csv` và `tokenized_access_logs.csv` thuộc bộ dữ liệu học thuật công khai DataCo Global (tải từ Kaggle với giấy phép `CC0: Public Domain`; nguồn gốc Mendeley Data v5 giấy phép `CC BY 4.0`) và **đã được giảng viên hướng dẫn duyệt đề tài ở Tuần 11**.
- Kiểm tra trực tiếp trên tệp `raw` ghi nhận các dấu hiệu phù hợp với khả năng các trường khách hàng đã được biến đổi hoặc sinh giả lập:
  - `Customer Email` và `Customer Password` bị che sẵn **100% là `'XXXXXXXXX'`**.
  - Một số tên và địa chỉ lặp bất thường (riêng `'Mary'` xuất hiện ở **`65.150` dòng = `36,1%`** toàn bảng; các địa chỉ như `'9126 Wishing Expressway'`, `'4388 Burning Goose Ridge'`, `'4720 Noble Hills Wynd'` lặp trên hơn 100 đơn hàng).
- **Giới hạn xác minh:** Trang công bố gốc (Mendeley Data v5) không có tuyên bố chính thức khẳng định toàn bộ họ tên, địa chỉ và địa chỉ `ip` trong tệp `raw` không liên kết với cá nhân thật; do đó nhóm không tự kết luận tuyệt đối ở mức dữ liệu thô, lưu giữ xác nhận duyệt đề tài của giảng viên, đồng thời **loại bỏ triệt để toàn bộ 9 cột khách hàng/tọa độ ở `Orders` và cột `ip` ở `Logs`** ngay trong khâu làm sạch trước khi lưu xuống `data/processed/`.

### 4.2. Bảng truy vết chi tiết các giá trị đã sửa đổi (cấu hình trong `cau_hinh.yaml`)

> **Làm rõ con số địa danh dấu `?`:** Có `6` địa danh lỗi ở `tinh_bang_dat_hang` (`293` dòng) và `6` địa danh lỗi ở `thanh_pho_dat_hang` (`130` dòng), trong đó **`4` địa danh xuất hiện ở cả hai cột** (`Kahramanmara?`, `Bra?ov`, `Gy?r`, `Klaip?da`). Do đó theo phép hợp tập hợp có đúng `6 + 6 - 4 = 8` địa danh duy nhất (tổng `423` ô).

| Cột sạch | Giá trị gốc | Giá trị sau sửa | Số dòng | Căn cứ xử lý |
| :--- | :--- | :--- | ---: | :--- |
| `quoc_gia_khach_hang` | `EE. UU.` | `Estados Unidos` | `111.146` | Viết tắt tiếng Tây Ban Nha chuẩn; đồng bộ với `quoc_gia_dat_hang` |
| `tinh_bang_khach_hang` | `95758` (2), `91732` (1) | `CA` | `3` | Sửa 3 dòng trượt cột (`Customer City='CA'`, `Customer Zipcode=NaN`) |
| `thanh_pho_khach_hang` | `CA` *(ở 3 dòng trượt cột)* | `Khong xac dinh` | `3` | Giá trị gốc bị trượt sang cột bang; không suy đoán tên thành phố |
| `ten_danh_muc` | `Electronics` *(mã `13`)* | `Electronics (Footwear)` | `1.127` | Tách tự động bằng hậu tố `ten_bo_phan` để đạt 1–1 (`51 ↔ 51`), không bịa tên mới |
| `ten_danh_muc` | `Electronics` *(mã `37`)* | `Electronics (Outdoors)` | `2.029` | Tách tự động bằng hậu tố `ten_bo_phan` để đạt 1–1 (`51 ↔ 51`), không bịa tên mới |
| `tinh_bang_dat_hang` | `Th? Dô Hà N?i` | `Thủ Đô Hà Nội` | `148` | Khôi phục ký tự mất do xuất `cp1252` từ nguồn gốc (Việt Nam) |
| `tinh_bang_dat_hang` | `T?nh C?n Th?` | `Tỉnh Cần Thơ` | `31` | Khôi phục ký tự mất do xuất `cp1252` từ nguồn gốc (Việt Nam) |
| `tinh_bang_dat_hang` & `thanh_pho_dat_hang` | `Kahramanmara?` | `Kahramanmaraş` | `39` + `39` | Địa danh Thổ Nhĩ Kỳ bị mất ký tự `ş` trong `cp1252` |
| `tinh_bang_dat_hang` & `thanh_pho_dat_hang` | `Bra?ov` | `Brașov` | `39` + `39` | Địa danh Romania bị mất ký tự `ș` trong `cp1252` |
| `tinh_bang_dat_hang` & `thanh_pho_dat_hang` | `Gy?r` | `Győr` | `25` + `25` | Địa danh Hungary bị mất ký tự `ő` trong `cp1252` |
| `tinh_bang_dat_hang` & `thanh_pho_dat_hang` | `Klaip?da` | `Klaipėda` | `11` + `11` | Địa danh Litva bị mất ký tự `ė` trong `cp1252` |
| `thanh_pho_dat_hang` | `Aew?l-li` | `Aewol-li` | `9` | Địa danh Hàn Quốc bị mất ký tự trong `cp1252` |
| `thanh_pho_dat_hang` | `Cox’s B?z?r` | `Cox’s Bazar` | `7` | Địa danh Bangladesh bị mất ký tự trong `cp1252` |

---

## 5. Quy tắc hợp nhất (`HopNhatNguon`) và đối chiếu khóa 2 chiều

1. **Khóa ghép:** Chuỗi tên sản phẩm đã chuẩn hóa (`strip` + gộp khoảng trắng liên tiếp + chữ thường) giữa `Orders.ten_san_pham` và `Logs.ten_san_pham` (cột gốc `Product`).
2. **Kiểm chứng tính an toàn của khóa:**
   - Không có giá trị thiếu hoặc chuỗi rỗng ở cột khóa của cả 2 bảng (`na = 0`, `empty = 0`).
   - Không có va chạm gom nhầm tên sau chuẩn hóa (`Orders`: `118 → 118`; `Logs`: `76 → 76`).
   - Song ánh 1–1 tuyệt đối giữa `ten_san_pham` chuẩn hóa và `ma_san_pham` (`Product Card Id`): `0` trường hợp 1 tên ứng nhiều mã hoặc ngược lại.
   - Bảng `Logs` được `groupby` về `76` khóa duy nhất (`is_unique == True`) trước khi gọi `merge(..., how="left", validate="many_to_one", indicator=True)`.
3. **Thống kê đối chiếu 2 chiều:**
   - **Cấp dòng `Orders`:** `180.519` dòng vào → `180.519` dòng ra (`0` dòng mất, `0` dòng nhân bản); trong đó **`167.987` dòng khớp (`93,06%`)** và **`12.532` dòng không khớp (`6,94%`)**.
   - **Cấp sản phẩm phân biệt:** **`72` sản phẩm khớp** (`Orders ∩ Logs`: `61,02%` số SP `Orders`, `94,74%` số SP `Logs`); **`46` sản phẩm chỉ có trong `Orders`** (`Orders − Logs`); **`4` sản phẩm chỉ có trong `Logs`** (`Logs − Orders`, ví dụ lệch đời năm `2017` vs `2014`).

---

## 6. Kiểm toán 6 chiều Chất lượng dữ liệu & Lưu ý sử dụng cho Khâu Phân tích

### 6.1. Tóm tắt 6 chiều Chất lượng dữ liệu của bảng đầu ra (39 cột)
1. **Tính đầy đủ (*Completeness*):** `0` ô `NaN`, `0` chuỗi rỗng hoặc chuỗi thiếu ẩn trên cả 39 cột.
2. **Tính duy nhất (*Uniqueness*):** `ma_dong_don_hang` duy nhất `180.519/180.519`; `0` dòng trùng toàn phần trên `Orders`; đã loại `3.249` bản ghi trùng toàn phần theo 8 trường trên `Logs` trước khi bỏ `ip`.
3. **Tính hợp lệ (*Validity*):** Mọi cột số & ngày hợp lệ (`so_luong_dat ∈ [1, 5]`, giá & doanh thu `> 0`, `ty_le_chiet_khau ∈ [0, 0.25]`, `so_ngay_giao >= 0`, `0` dòng `ngay_giao_hang < ngay_dat_hang`, `0` lỗi `NaT` khi ép theo `%m/%d/%Y %H:%M`; khoá thống kê `kieu_sai` đếm tổng số ô ngày được chuẩn hoá từ chuỗi CSV sang `datetime64`: `361.038` ở `Orders` và `466.728` ở `Logs`); đã sửa `3` dòng trượt cột ở `tinh_bang_khach_hang` / `thanh_pho_khach_hang`.
4. **Tính nhất quán (*Consistency*):** `11/11` bộ phận, `51/51` danh mục (sau tách hậu tố `'Electronics (Footwear)'` & `'Electronics (Outdoors)'`), `118/118` sản phẩm đạt quan hệ 1–1; đã chuẩn hóa `'EE. UU.'` → `'Estados Unidos'` (`111.146` dòng); tổng `136.335` ô chuỗi trên `Orders` (không đếm trùng giữa các quy tắc) và `480.100` ô chuỗi trên `Logs` được chuẩn hóa.
5. **Tính chính xác (*Accuracy*):** Đã khôi phục `8` địa danh bị lỗi dấu `?` (`293` dòng `tinh_bang_dat_hang`, `130` dòng `thanh_pho_dat_hang`) bằng bảng ánh xạ trong `cau_hinh.yaml`; ghi nhận rõ nhãn gốc `'Electronics'` từ hệ thống DataCo chứa sản phẩm thực tế là dép (`Footwear`, mã `13`) và bóng Golf (`Outdoors`, mã `37`).
6. **Tính kịp thời (*Timeliness*):** `Orders` phủ đủ ngày trong 37 tháng (`01/2015 – 01/2018`); `Logs` chỉ phủ 5 tháng cuối (`09/2017 – 01/2018`).

### 6.2. Sáu lưu ý bắt buộc khi Khâu Phân tích khai thác dữ liệu
1. **Chống cộng lặp (*double-counting*) cho 3 cột số từ `Logs`:** `tong_luot_xem_sp`, `tong_luot_them_gio_sp` và `so_ngay_truy_cap_sp` là **thuộc tính cấp sản phẩm** (tương tự `don_gia_san_pham`), lặp lại trên các dòng bán cùng sản phẩm. Không `.sum()` trực tiếp trên `180.519` dòng — phải gộp mỗi `ma_san_pham` đúng 1 dòng (`drop_duplicates(subset=["ma_san_pham"])`) rồi mới tổng hợp theo phân mục hoặc bộ phận.
2. **Tách rời xem & thêm giỏ; đúng thuật ngữ sự kiện:** `tong_luot_xem_sp` và `tong_luot_them_gio_sp` loại trừ nhau hoàn toàn (cần tổng bản ghi truy cập thì cộng 2 cột). Diễn giải đúng là **số bản ghi sự kiện truy cập**, không gọi là số người xem duy nhất; chỉ kết luận tương quan mô tả, không suy luận nhân quả.
3. **Điều kiện lọc cùng kỳ thời gian:** `co_du_lieu_log == True` chỉ có nghĩa **sản phẩm** có dữ liệu trong tệp `Logs` (`2017-09-01 06:00:00` → `2018-01-31 23:58:00`), không có nghĩa đơn hàng đặt trong 5 tháng này.
   - Khi đối chiếu **cùng kỳ 5 tháng (`09/2017 – 01/2018`)**, dùng điều kiện nửa mở:
     ```python
     mask = df["ngay_dat_hang"].ge("2017-09-01") & df["ngay_dat_hang"].lt("2018-02-01")
     ```
   - Lưu ý có **`40` dòng đơn hàng** nằm trong khung `2017-09-01 00:00:00` → `05:59:59` (trước mốc `06:00` bắt đầu ghi nhận log). Nếu cần đối chiếu **chính xác đến thời điểm log bắt đầu**, thay mốc đầu thành `"2017-09-01 06:00:00"`.
   - Bốn cột log là số tổng hợp cả 5 tháng, không dùng để suy diễn xu hướng lượt xem theo từng tháng.
4. **Ranh giới Clean / Analysis:** Bảng sạch giữ đủ `180.519` dòng (chưa lọc `CANCELED`, `SUSPECTED_FRAUD`) và không tạo sẵn các cột dẫn xuất (`chenh_lech_ngay_giao`, `nam_dat_hang`, `nam_thang_dat`, `don_hop_le`) để khâu Phân tích toàn quyền định nghĩa quy tắc nghiệp vụ.
5. **Giới hạn khử trùng trên `Logs`:** Do cột `Date` chỉ chi tiết đến phút và không có `event_id`, việc loại `3.249` bản ghi trùng toàn phần theo 8 trường không phân biệt tuyệt đối được bản ghi trùng hệ thống với truy cập lặp trong cùng 1 phút. Kết quả đối chiếu trước và sau khi loại trùng cho thấy mức chênh lệch tương đối nhỏ (`0,10%–1,31%`/sản phẩm, hệ số tương quan `corr = 0,999999`), nhưng **có làm dịch chuyển `1–2` bậc thứ hạng ở một số sản phẩm sát nút** (`7/76` SP theo tổng truy cập với Top 10 giữ nguyên; `6/76` SP theo lượt xem với biến động nhẹ trong Top 10; `2/76` SP theo thêm giỏ với Top 10 giữ nguyên). Giới hạn này cần được nêu trung thực trong báo cáo.
6. **Giải thích quy tắc tách nhãn `'Electronics'`:** Hai mã `13` (`Footwear`, 4 mẫu dép) và `37` (`Outdoors`, 7 mẫu bóng Golf) cùng mang tên `'Electronics'` ở cả `Orders` và `Logs` (`20.845` dòng). Khâu Clean không tự đặt tên mới vì thiếu Master Data gốc, mà tách bằng hậu tố `(ten_bo_phan)` theo quy tắc tổng quát để đạt quan hệ 1–1 (`51 ↔ 51`) và tránh trộn nhầm khi `groupby("ten_danh_muc")`.
