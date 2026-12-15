# Từ điển Dữ liệu — Đồ án Nhóm 07 (MTH10605)

Tài liệu mô tả lược đồ, kiểu dữ liệu, đơn vị đo, miền giá trị thực tế và quy ước sử dụng của bảng dữ liệu sạch đầu ra (`data/processed/`, `180.519 × 39` cột) cho đề tài: **"Phân tích về biến động doanh thu và hiệu quả vận hành của chuỗi cung ứng của công ty DataCo Global"**.

> Mọi con số, kiểu dữ liệu (`dtype`) và miền giá trị dưới đây được đo trực tiếp bằng mã Python trên `data/raw/` với `pandas 3.1.2`.

---

## 1. Tổng quan nguồn dữ liệu và bảng đầu ra

| Hạng mục | Nguồn 1: Đơn hàng | Nguồn 2: Nhật ký truy cập | Bảng sạch sau hợp nhất (`data/processed/`) |
| :--- | :--- | :--- | :--- |
| **Tên tệp** | `data/raw/DataCoSupplyChainDataset.csv` | `data/raw/tokenized_access_logs.csv` | Sinh tự động từ `chay.py --giai-doan lam-sach` |
| **Nguồn (Kaggle)** | [DataCoSupplyChainDataset.csv](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis?select=DataCoSupplyChainDataset.csv) | [tokenized_access_logs.csv](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis?select=tokenized_access_logs.csv) | Hợp nhất từ 2 tệp nguồn Kaggle bên trái |
| **Dung lượng** | `95,91 MB` (`91,47 MiB`) | `95,45 MB` (`91,02 MiB`) | Tổng 2 tệp gốc = `191,36 MB` (`< 200 MB`) |
| **Bảng mã** | `cp1252` | `utf-8` | `utf-8` |
| **Kích thước** | `180.519 × 53` (`65.752` đơn hàng, `20.652` khách hàng) | `469.977 × 8` (`466.728 × 7` sau khử trùng & bỏ `ip`) | **`180.519 × 39`** (`35` cột Đơn hàng + `4` cột Nhật ký) |
| **Đơn vị dòng** | 1 mặt hàng trong 1 đơn (`Order Item Id`) | 1 bản ghi sự kiện truy cập web | 1 mặt hàng trong 1 đơn (`ma_dong_don_hang`) |
| **Thời gian** | `2015-01-01 00:00` → `2018-01-31 23:38` (37 tháng, `1.127/1.127` ngày) | `2017-09-01 06:00` → `2018-01-31 23:58` (5 tháng cuối, `153` ngày) | Đơn hàng: 37 tháng; 4 cột nhật ký truy cập: 5 tháng cuối |
| **Giấy phép** | `CC0: Public Domain` (Kaggle); công bố gốc Mendeley Data v5 (`CC BY 4.0`, DOI `10.17632/8gx2fvg2k6.5`) | `CC0: Public Domain` (Kaggle); công bố gốc Mendeley Data v5 (`CC BY 4.0`, DOI `10.17632/8gx2fvg2k6.5`) | Cho phép sử dụng công khai cho mục đích học tập và nghiên cứu |

- **Quy ước đặt tên cột:** `snake_case` tiếng Việt không dấu, thống nhất trong gói mã nguồn `chuoi_cung_ung`.

---

## 2. Từ điển 35 cột từ bảng Đơn hàng

Cả 35 cột đều có **`0` giá trị thiếu (`NaN = 0`)** và **`0` chuỗi rỗng** sau khi làm sạch trên bộ DataCo gốc.

| # | Tên cột sạch | Tên cột gốc | `dtype` | Đơn vị | Miền giá trị thực tế đo được | Ý nghĩa & xử lý làm sạch |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `ma_dong_don_hang` | `Order Item Id` | `int64` | Mã định danh | `1 .. 180.519` (`180.519` giá trị duy nhất) | Khóa chính duy nhất của từng dòng mặt hàng trong đơn |
| 2 | `ma_don_hang` | `Order Id` | `int64` | Mã định danh | `1 .. 77.204` (`65.752` đơn duy nhất) | Mã đơn hàng; một đơn có thể gồm nhiều dòng mặt hàng |
| 3 | `ma_khach_hang` | `Customer Id` | `int64` | Mã định danh | `1 .. 20.757` (`20.652` khách duy nhất) | Mã định danh nội bộ của khách hàng (không kèm họ tên/liên hệ) |
| 4 | `ngay_dat_hang` | `order date (DateOrders)` | `datetime64[us]` | Thời điểm (`YYYY-MM-DD HH:MM:SS`) | `2015-01-01 00:00:00` .. `2018-01-31 23:38:00` | Thời điểm đặt hàng; ép từ chuỗi theo `%m/%d/%Y %H:%M`, `0` lỗi `NaT` |
| 5 | `ngay_giao_hang` | `shipping date (DateOrders)` | `datetime64[us]` | Thời điểm (`YYYY-MM-DD HH:MM:SS`) | `2015-01-03 00:00:00` .. `2018-02-06 22:14:00` | Thời điểm giao hàng; ép theo `%m/%d/%Y %H:%M`, `0` lỗi `NaT`, `0` dòng `< ngay_dat_hang` |
| 6 | `phan_khuc_khach_hang` | `Customer Segment` | `str` | Danh mục | `Consumer`, `Corporate`, `Home Office` (3 giá trị) | Phân khúc khách hàng (trục chính vế 1 câu hỏi) |
| 7 | `thi_truong` | `Market` | `str` | Danh mục | `Africa`, `Europe`, `LATAM`, `Pacific Asia`, `USCA` (5 giá trị) | Thị trường bán hàng cấp khu vực lớn |
| 8 | `khu_vuc_dat_hang` | `Order Region` | `str` | Danh mục | `23` khu vực (vd: `Central America`, `Western Europe`) | Khu vực nhận hàng; chuẩn hóa khoảng trắng `17.925` dòng (trong đó `4.045` dòng đồng thời có khoảng trắng liên tiếp) |
| 9 | `quoc_gia_dat_hang` | `Order Country` | `str` | Danh mục | `164` quốc gia (vd: `Estados Unidos`, `Francia`, `México`) | Quốc gia nhận hàng (giữ tên tiếng Tây Ban Nha từ nguồn) |
| 10 | `tinh_bang_dat_hang` | `Order State` | `str` | Danh mục | `1.089` tỉnh/bang (vd: `Inglaterra`, `California`) | Tỉnh/bang nhận hàng; khôi phục `6` địa danh dấu `?` (`293` dòng — xem Mục 4.2) |
| 11 | `thanh_pho_dat_hang` | `Order City` | `str` | Danh mục | `3.597` thành phố (vd: `Santo Domingo`, `New York City`) | Thành phố nhận hàng; khôi phục `6` địa danh dấu `?` (`130` dòng — xem Mục 4.2) |
| 12 | `quoc_gia_khach_hang` | `Customer Country` | `str` | Danh mục | `Estados Unidos`, `Puerto Rico` (2 giá trị) | Quốc gia khách hàng; chuẩn hóa `'EE. UU.'` → `'Estados Unidos'` (`111.146` dòng) |
| 13 | `tinh_bang_khach_hang` | `Customer State` | `str` | Mã bang (2 chữ) | `44` mã bang (vd: `PR`, `CA`, `NY`) | Mã bang khách hàng; sửa `3` dòng trượt mã bưu chính (`95758`, `91732`) về `'CA'` |
| 14 | `thanh_pho_khach_hang` | `Customer City` | `str` | Danh mục | `563` giá trị (vd: `Caguas`, `Chicago`, `Khong xac dinh`) | Thành phố khách hàng; `3` dòng trượt mã bang `'CA'` được điền `'Khong xac dinh'` |
| 15 | `ma_bo_phan` | `Department Id` | `int64` | Mã định danh | `2 .. 12` (`11` giá trị) | Mã bộ phận hàng hóa (1–1 với `ten_bo_phan`) |
| 16 | `ten_bo_phan` | `Department Name` | `str` | Danh mục | `11` bộ phận (`Apparel`, `Fan Shop`, `Footwear`, `Golf`...) | Tên bộ phận hàng hóa; cắt khoảng trắng thừa (`362` dòng) |
| 17 | `ma_danh_muc` | `Category Id` | `int64` | Mã định danh | `2 .. 76` (`51` giá trị) | Mã phân mục sản phẩm (1–1 với `ten_danh_muc` sau tách hậu tố) |
| 18 | `ten_danh_muc` | `Category Name` | `str` | Danh mục | `51` phân mục (`Cleats`, `Men's Footwear`, `Electronics (Footwear)`, `Electronics (Outdoors)`...) | Tên phân mục; chuẩn hóa khoảng trắng `1.543` dòng (`1.475` đầu/cuối + `68` khoảng trắng kép) và tách hậu tố `(ten_bo_phan)` cho tên trùng mã (`3.156` dòng) |
| 19 | `ma_san_pham` | `Product Card Id` | `int64` | Mã định danh | `19 .. 1.363` (`118` giá trị) | Mã sản phẩm (song ánh 1–1 tuyệt đối với `ten_san_pham`) |
| 20 | `ten_san_pham` | `Product Name` | `str` | Danh mục / Khóa ghép | `118` sản phẩm | Tên sản phẩm; cắt khoảng trắng thừa (`1.774` dòng), dùng dạng chữ thường để ghép với bảng Nhật ký |
| 21 | `phuong_thuc_thanh_toan` | `Type` | `str` | Danh mục | `CASH`, `DEBIT`, `PAYMENT`, `TRANSFER` (4 giá trị) | Phương thức thanh toán |
| 22 | `don_gia_san_pham` | `Product Price` | `float64` | USD / sản phẩm | `9,99 .. 1.999,99` (`75` mức giá) | Đơn giá niêm yết của 1 đơn vị sản phẩm |
| 23 | `so_luong_dat` | `Order Item Quantity` | `int64` | Sản phẩm (đơn vị) | `1 .. 5` (`5` giá trị) | Số lượng đặt mua trên dòng mặt hàng |
| 24 | `doanh_thu_gop` | `Sales` | `float64` | USD | `9,99 .. 1.999,99` | Doanh thu gộp trước chiết khấu (`= don_gia_san_pham × so_luong_dat`) |
| 25 | `tien_chiet_khau` | `Order Item Discount` | `float64` | USD | `0,00 .. 500,00` | Số tiền chiết khấu trên dòng mặt hàng |
| 26 | `ty_le_chiet_khau` | `Order Item Discount Rate` | `float64` | Tỷ lệ (`0 .. 1`) | `0,00 .. 0,25` (`0%` – `25%`) | Tỷ lệ chiết khấu trên dòng mặt hàng |
| 27 | `doanh_thu_thuc` | `Order Item Total` | `float64` | USD | `7,49 .. 1.939,99` | Doanh thu thực thu sau chiết khấu (`= doanh_thu_gop − tien_chiet_khau`) |
| 28 | `loi_nhuan_dong_don` | `Order Profit Per Order` | `float64` | USD | `-4.274,98 .. 911,80` | Lợi nhuận **riêng của từng dòng mặt hàng** (đã kiểm chứng không lặp theo đơn dù tên gốc ghi `Per Order`, cộng `.sum()` an toàn) |
| 29 | `ty_suat_loi_nhuan` | `Order Item Profit Ratio` | `float64` | Tỷ lệ | `-2,75 .. 0,50` | Tỷ suất lợi nhuận trên doanh thu dòng mặt hàng |
| 30 | `trang_thai_don_hang` | `Order Status` | `str` | Danh mục | `CANCELED`, `CLOSED`, `COMPLETE`, `ON_HOLD`, `PAYMENT_REVIEW`, `PENDING`, `PENDING_PAYMENT`, `PROCESSING`, `SUSPECTED_FRAUD` (9 giá trị) | Trạng thái xử lý đơn hàng |
| 31 | `hinh_thuc_giao_hang` | `Shipping Mode` | `str` | Danh mục | `First Class`, `Same Day`, `Second Class`, `Standard Class` (4 giá trị) | Gói dịch vụ vận chuyển |
| 32 | `so_ngay_giao_thuc_te` | `Days for shipping (real)` | `int64` | Ngày | `0 .. 6` (`7` giá trị) | Số ngày giao thực tế; nhất quán với `ngay_giao_hang − ngay_dat_hang` (`0` dòng lệch `> 1` ngày) |
| 33 | `so_ngay_giao_du_kien` | `Days for shipment (scheduled)` | `int64` | Ngày | `0 .. 4` (`4` giá trị) | Số ngày giao dự kiến theo cam kết vận chuyển |
| 34 | `trang_thai_giao_hang` | `Delivery Status` | `str` | Danh mục | `Advance shipping`, `Late delivery`, `Shipping canceled`, `Shipping on time` (4 giá trị) | Kết quả giao hàng (`Shipping canceled` = `7.754` dòng, khớp 100% `CANCELED + SUSPECTED_FRAUD`) |
| 35 | `nguy_co_giao_tre` | `Late_delivery_risk` | `int64` | Nhị phân (`0` / `1`) | `0` (`81.542` dòng), `1` (`98.977` dòng) | Cờ giao trễ (`1` khớp 100% với `Delivery Status == 'Late delivery'`) |

---

## 3. Từ điển 4 cột ghép từ bảng Nhật ký truy cập

Tổng hợp từ `466.728` bản ghi sạch (sau khi loại `3.249` dòng trùng đủ 8 trường trước khi bỏ `ip`, giai đoạn `09/2017–01/2018`) về **`76` khóa sản phẩm duy nhất** rồi `left merge` (`validate="many_to_one"`) vào bảng Đơn hàng theo tên sản phẩm chuẩn hóa chữ thường:
- **Khớp ở cấp dòng Đơn hàng:** `167.987` dòng khớp (`93,06%`), `12.532` dòng không khớp (`6,94%`), bảo toàn `180.519` dòng.
- **Khớp ở cấp sản phẩm:** `72` SP khớp, `46` SP chỉ có ở Đơn hàng, `4` SP chỉ có ở Nhật ký.

| # | Tên cột sạch | Nguồn trích xuất | `dtype` | Đơn vị | Miền giá trị thực tế đo được | Ý nghĩa & quy ước không khớp |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- |
| 36 | `tong_luot_xem_sp` | `url` (chứa `/product/` và không kết thúc `/add_to_cart`) | `int64` | Bản ghi sự kiện | `0 .. 20.059` (76 SP có nhật ký: `535 .. 20.059`; không khớp = `0`) | Tổng bản ghi sự kiện xem trang sản phẩm trong kỳ 5 tháng; tách rời 100% với cột 37 |
| 37 | `tong_luot_them_gio_sp` | `url` (kết thúc `/add_to_cart`) | `int64` | Bản ghi sự kiện | `0 .. 7.604` (76 SP có nhật ký: `221 .. 7.604`; không khớp = `0`) | Tổng bản ghi sự kiện thêm vào giỏ trong kỳ 5 tháng; tách rời 100% với cột 36 |
| 38 | `so_ngay_truy_cap_sp` | `Date` (số ngày `dt.date` duy nhất) | `int64` | Ngày | `0 .. 153` (76 SP có nhật ký: `134 .. 153`; không khớp = `0`) | Số ngày khác nhau sản phẩm có ghi nhận truy cập trong kỳ 153 ngày |
| 39 | `co_du_lieu_nhat_ky` | Cờ `_merge == "both"` | `bool` | Luận lý (`True` / `False`) | `True` (`167.987` dòng / `72` SP), `False` (`12.532` dòng / `46` SP) | Đánh dấu sản phẩm có xuất hiện trong kỳ Nhật ký (tránh nhầm thiếu nhật ký với giá trị `0` thực) |

---

## 4. Các cột đã loại bỏ và bảng truy vết chuẩn hóa giá trị

### 4.1. Danh sách cột đã loại bỏ (`18` cột Đơn hàng, `2` cột Nhật ký)

| Nguồn | Nhóm cột loại bỏ | Số cột | Danh sách cột gốc | Lý do loại bỏ |
| :--- | :--- | :-: | :--- | :--- |
| Đơn hàng | **Thông tin cá nhân (PII) & tọa độ** | `9` | `Customer Fname`, `Customer Lname` (thiếu `8`), `Customer Email`, `Customer Password`, `Customer Street`, `Customer Zipcode` (thiếu `3`), `Order Zipcode` (thiếu `155.679`), `Latitude`, `Longitude` | Loại bỏ thông tin định danh cá nhân để bảo vệ quyền riêng tư và không phục vụ phân tích |
| Đơn hàng | **Toàn thiếu / hằng số / URL ảnh** | `3` | `Product Description` (thiếu `180.519` = `100%`), `Product Status` (hằng số `0`), `Product Image` | Không mang thông tin phân tích; tránh giữ cột toàn thiếu |
| Đơn hàng | **Trùng lặp 100% giá trị** | `6` | `Benefit per order` (= `Order Profit Per Order`), `Sales per customer` (= `Order Item Total`), `Order Customer Id`, `Order Item Cardprod Id`, `Product Category Id`, `Order Item Product Price` | Bản sao giống hệt nhau 100% (độ lệch tối đa = `0`); bỏ tên `Sales per customer` để tránh hiểu nhầm thành doanh số tích lũy của khách hàng |
| Nhật ký | **Địa chỉ IP & URL trung gian** | `2` | `ip` (loại sau khi khử trùng 8 trường), `url` (loại sau khi trích hành vi xem/thêm giỏ ở `HopNhatNguon`) | Bảo vệ quyền riêng tư (loại `ip`) và tinh gọn bảng sạch 39 cột |

### 4.2. Bảng truy vết các giá trị đã chuẩn hóa (cấu hình trong `cau_hinh.yaml`)

Tổng `136.335` ô chuỗi thay đổi ở Đơn hàng gồm `21.604` ô chuẩn hóa khoảng trắng (`17.925 + 362 + 1.543 + 1.774`) và `114.731` ô ánh xạ / phục hồi chi tiết dưới đây (trong đó `8` địa danh dấu `?` xuất hiện `6` ở `tinh_bang_dat_hang` và `6` ở `thanh_pho_dat_hang`, trùng `4` địa danh chung = `423` ô):

| Cột sạch | Giá trị gốc | Giá trị sau sửa | Số ô | Căn cứ xử lý |
| :--- | :--- | :--- | ---: | :--- |
| `quoc_gia_khach_hang` | `EE. UU.` | `Estados Unidos` | `111.146` | Đồng bộ viết tắt tiếng Tây Ban Nha với `quoc_gia_dat_hang` |
| `tinh_bang_khach_hang` | `95758` (`2`), `91732` (`1`) | `CA` | `3` | Phục hồi 3 dòng trượt mã bưu chính sang cột bang |
| `thanh_pho_khach_hang` | `CA` *(ở 3 dòng trượt cột)* | `Khong xac dinh` | `3` | Không suy đoán tên thành phố bị mất |
| `ten_danh_muc` | `Electronics` *(mã `13` / `37`)* | `Electronics (Footwear)` (`1.127`) / `Electronics (Outdoors)` (`2.029`) | `3.156` | Gắn hậu tố bộ phận để đạt 1–1 (`51 ↔ 51`), không bịa nhãn mới |
| `tinh_bang_dat_hang` | `Th? Dô Hà N?i` / `T?nh C?n Th?` | `Thủ Đô Hà Nội` (`148`) / `Tỉnh Cần Thơ` (`31`) | `179` | Khôi phục ký tự mất khi xuất `cp1252` (Việt Nam) |
| `tinh_bang_dat_hang` & `thanh_pho_dat_hang` | `Kahramanmara?`, `Bra?ov`, `Gy?r`, `Klaip?da` | `Kahramanmaraş` (`39×2`), `Brașov` (`39×2`), `Győr` (`25×2`), `Klaipėda` (`11×2`) | `228` | Khôi phục ký tự mất ở cả 2 cột (`114` ô tỉnh + `114` ô thành phố) |
| `thanh_pho_dat_hang` | `Aew?l-li` / `Cox’s B?z?r` | `Aewol-li` (`9`) / `Cox’s Bazar` (`7`) | `16` | Khôi phục ký tự mất khi xuất `cp1252` |

---

## 5. Lưu ý bắt buộc khi sử dụng bảng dữ liệu sạch

1. **Đơn vị bản ghi & cách đếm đơn:** Mỗi dòng là một mặt hàng (`ma_dong_don_hang`). Khi đếm số đơn phải dùng `ma_don_hang.nunique()`; các cột `doanh_thu_gop`, `doanh_thu_thuc`, `loi_nhuan_dong_don`, `so_luong_dat` đều ở cấp dòng mặt hàng nên cộng `.sum()` trực tiếp được.
2. **Chống cộng lặp cho 3 cột số từ Nhật ký:** `tong_luot_xem_sp`, `tong_luot_them_gio_sp`, `so_ngay_truy_cap_sp` là **thuộc tính cấp sản phẩm**, lặp lại trên mọi dòng bán cùng `ma_san_pham`. Không `.sum()` trực tiếp trên `180.519` dòng — phải đưa về 1 dòng mỗi `ma_san_pham` trước khi tổng hợp theo danh mục hoặc bộ phận.
3. **Phạm vi thời gian & ngữ nghĩa 4 cột Nhật ký:** Bốn cột nhật ký chỉ phản ánh kỳ **5 tháng cuối (`09/2017–01/2018`)** và là số tổng hợp cả 5 tháng (`co_du_lieu_nhat_ky == True` chỉ nghĩa là sản phẩm có xuất hiện trong tệp Nhật ký, không nghĩa đơn hàng đặt trong 5 tháng này). Khi đối chiếu bán hàng với truy cập web cần lọc `ngay_dat_hang` cùng kỳ `09/2017–01/2018`. Hai cột xem và thêm giỏ tách rời nhau và biểu thị **số bản ghi sự kiện**, không phải số người xem duy nhất.
4. **Chính sách giá trị thiếu trên dữ liệu mới & giới hạn khử trùng Nhật ký:** Trên dữ liệu mới cùng lược đồ, `XuLyGiaTriThieu` loại dòng thiếu cột bắt buộc, điền `"Khong xac dinh"` cho cột mô tả, giữ `NA`/`NaT` cho ô thiếu lẻ tẻ ở cột không bắt buộc, nhưng vẫn báo `CotToanThieuError` nếu bất kỳ cột giữ lại nào thiếu 100%. Do bảng Nhật ký không có mã định danh cho từng lượt truy cập và cột `Date` chỉ ghi đến phút, việc loại `3.249` bản ghi trùng 8 trường (`0,69%` tổng số dòng; mức giảm từng sản phẩm `0,10%–1,30%`) mang giới hạn không tách tuyệt đối được truy cập lặp thật cùng IP trong cùng phút, nhưng không làm sai lệch đáng kể kết quả tổng hợp.
