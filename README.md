# Phân tích chuỗi cung ứng và nhật ký truy cập DataCo

## Câu hỏi phân tích

## Nguồn dữ liệu

## Cách chạy

## Cấu trúc thư mục

## Danh sách lớp

| Tên lớp | Tệp chứa lớp | Trách nhiệm trong một câu |
| :--- | :--- | :--- |
| `CotToanThieuError` | `src/chuoi_cung_ung/lam_sach.py` | Báo lỗi khi một cột giữ lại chứa 100% giá trị thiếu. |
| `LoaiBanGhiTrung` | `src/chuoi_cung_ung/lam_sach.py` | Loại bỏ bản ghi trùng lặp theo tập cột cấu hình và đếm số dòng bị loại. |
| `ChuanHoaKieu` | `src/chuoi_cung_ung/lam_sach.py` | Ép kiểu cột ngày giờ và cột số về đúng định dạng đích theo cấu hình. |
| `ChuanHoaDanhMuc` | `src/chuoi_cung_ung/lam_sach.py` | Chuẩn hoá khoảng trắng, địa danh, lỗi trượt cột và tách nhãn danh mục trùng mã. |
| `XuLyGiaTriThieu` | `src/chuoi_cung_ung/lam_sach.py` | Kiểm tra cột toàn thiếu và xử lý thiếu theo 3 nhóm vai trò cột (loại dòng, điền mặc định, giữ thiếu). |
| `HopNhatNguon` | `src/chuoi_cung_ung/lam_sach.py` | Gom bảng nhật ký theo khoá sản phẩm duy nhất, ghép trái vào đơn hàng không nhân dòng và thống kê khớp 2 chiều. |
| `BoLamSach` | `src/chuoi_cung_ung/lam_sach.py` | Điều phối quy trình làm sạch đơn hàng, nhật ký và hợp nhất hai nguồn từ `cau_hinh.yaml`. |

## Quyết định làm sạch dữ liệu

Thứ tự xử lý cố định do nhóm thiết kế là `LoaiBanGhiTrung → ChuanHoaKieu → ChuanHoaDanhMuc → XuLyGiaTriThieu` để không đếm chồng lỗi trên bản ghi trùng, giữ đủ `ip` trước khi khử trùng bảng nhật ký, tách cột ngày ra khỏi cột chuỗi trước khi chuẩn hoá văn bản và thu gom triệt để các ô trống phát sinh ở bước cuối.

- **Thống kê đo thực tế trên bảng Đơn hàng (`180.519` dòng thô → `180.519 × 35` cột sạch):** `gia_tri_thieu = 336.209` ô, `ban_ghi_trung = 0` dòng, `kieu_sai = 361.038` ô, `danh_muc_chuan_hoa = 136.335` ô.
- **Thống kê đo thực tế trên bảng Nhật ký truy cập (`469.977` dòng thô → `466.728 × 7` cột sạch):** `gia_tri_thieu = 0` ô, `ban_ghi_trung = 3.249` dòng, `kieu_sai = 466.728` ô, `danh_muc_chuan_hoa = 480.100` ô.

| Khuyết tật | Cách xử lý | Lý do và hệ quả của cách làm khác |
| :--- | :--- | :--- |
| **Giá trị thiếu (`336.209` ô ở bảng Đơn hàng; `0` ô trên 35 cột giữ lại)** | Loại cột toàn thiếu `Product Description` (`180.519` ô = 100% bị loại vì thiếu hoàn toàn) và 3 cột PII có ô thiếu (`Order Zipcode` `155.679`, `Customer Lname` `8`, `Customer Zipcode` `3` — bị loại theo Mục 3.11; tổng `155.690` ô). Với dữ liệu mới trên 35 cột giữ lại: loại dòng nếu thiếu cột bắt buộc (`ma_dong_don_hang`, `ten_san_pham`, `ngay_dat_hang`, doanh thu...); điền `"Khong xac dinh"` cho cột mô tả; giữ `pd.NA`/`NaT` cho ô thiếu lẻ tẻ ở cột số/ngày không bắt buộc (`ngay_giao_hang`, lợi nhuận...), nhưng vẫn phát sinh `CotToanThieuError` nếu bất kỳ cột giữ lại nào thiếu 100% để dừng kiểm tra nguồn. | Nếu dùng `dropna()` xóa dòng ngay trên bảng thô sẽ mất sạch 100% đơn hàng do `Product Description` thiếu hoàn toàn. Nếu điền trung vị cho doanh thu/giá bán sẽ bịa số liệu tài chính; ngược lại nếu xóa dòng khi thiếu `ngay_giao_hang` ở đơn `PENDING` sẽ làm lệch tổng đơn và doanh thu. |
| **Bản ghi trùng (`0` dòng Đơn hàng; `3.249` dòng Nhật ký)** | Loại `3.249` bản ghi trùng toàn phần trên đủ 8 cột của bảng Nhật ký **trước khi xóa `ip`** (`469.977 → 466.728` dòng, mức giảm `0,10%–1,31%`/SP, `corr = 0,999999`). Bảng Đơn hàng chỉ khử trùng toàn phần, không khử theo `(Order Id, Product Card Id)`. | Nếu xóa `ip` trước rồi mới khử trùng sẽ xóa oan tới `28.593` dòng (mất lượt xem thật của nhiều người khác IP trong cùng 1 phút). Trên Đơn hàng, khử theo `(Order Id, Product Card Id)` sẽ xóa oan `20.756` dòng mặt hàng hợp lệ có số lượng và chiết khấu khác nhau. |
| **Kiểu dữ liệu sai (`361.038` ô ngày Đơn hàng; `466.728` ô ngày Nhật ký cần ép kiểu)** | Ép 2 cột ngày đơn hàng (`ngay_dat_hang`, `ngay_giao_hang`) và `thoi_diem_truy_cap` từ chuỗi CSV sang `datetime64[us]` bằng định dạng tường minh `%m/%d/%Y %H:%M` đọc từ `cau_hinh.yaml` (`0` ô lỗi `NaT`); ghi cảnh báo log nếu dữ liệu mới có ô sai định dạng; kiểm chuẩn cột số về `int64`/`Int64` và `float64`. | Tệp CSV lưu cột ngày dưới dạng chuỗi văn bản; nếu giữ kiểu chuỗi thì sắp xếp thời gian sai theo thứ tự chữ cái (ví dụ `"10/1/2017"` đứng trước `"2/1/2017"`), không tách được tháng/năm và không kiểm chứng được `ngay_giao_hang >= ngay_dat_hang`. Truyền `format` tường minh tránh pandas tự đoán và ghi log ngay nếu phát sinh `NaT`. |
| **Danh mục chưa chuẩn hoá (`136.335` ô Đơn hàng; `480.100` ô Nhật ký)** | Cắt khoảng trắng đầu/cuối và gộp khoảng trắng liên tiếp (`21.604` ô Đơn hàng, `480.100` ô Nhật ký); đổi `'EE. UU.' → 'Estados Unidos'` (`111.146` ô); sửa 3 dòng trượt mã bưu chính `95758`/`91732` về bang `'CA'` (`6` ô); khôi phục 8 địa danh dấu `?` qua `cau_hinh.yaml` (`423` ô); gắn hậu tố bộ phận cho nhãn trùng mã (`'Electronics (Footwear)'` / `'Electronics (Outdoors)'`, `3.156` ô). | Nếu không chuẩn hoá khoảng trắng và chữ thường, đối chiếu `Category`/`Department` giữa 2 nguồn khớp `0%`. Nếu giữ `'EE. UU.'`, đơn nội địa Mỹ bị tính nhầm thành đơn xuyên biên giới. Nếu không tách `'Electronics'`, dép (`Footwear`, mã 13) bị gom chung với bóng Golf (`Outdoors`, mã 37); còn tự đặt tên mới sẽ bịa nhãn do thiếu Master Data gốc. |
| **Thông tin cá nhân PII & cột dư thừa (`18` cột Đơn hàng; `ip`, `url` Nhật ký)** | Loại 9 cột PII/tọa độ, 3 cột rác/hằng số và 6 cột trùng lặp 100% giá trị (`max_diff = 0.0`) ở Đơn hàng; loại `ip` ở Nhật ký sau bước khử trùng và chỉ dùng `duong_dan` để trích hành vi xem vs `/add_to_cart` khi hợp nhất. | Giữ PII vi phạm Mục 3.11; giữ các cột bản sao (như `Sales per customer` giống hệt `Order Item Total`) gây nặng bảng và dễ hiểu nhầm ngữ nghĩa khi phân tích. |
| **Hợp nhất hai nguồn & khoá không khớp (`180.519 × 39` cột cuối)** | Gom bảng Nhật ký theo khoá tên sản phẩm chuẩn hoá về `76` dòng duy nhất (đã kiểm chứng song ánh 1–1 với `ma_san_pham` trên `118` sản phẩm), tách riêng `tong_luot_xem_sp` và `tong_luot_them_gio_sp`, ghép `left merge` (`validate="many_to_one"`, `indicator=True`), tạo cờ `co_du_lieu_log` và điền `0` cho dòng không khớp (`167.987` dòng khớp = `93,06%`, `12.532` không khớp; `72` SP khớp, `46` chỉ Đơn hàng, `4` chỉ Nhật ký). | Nếu `merge` trực tiếp không `groupby` sẽ nhân bản lên hàng trăm triệu dòng và làm sai lệch toàn bộ doanh thu. Nếu ghép theo `(Product, Thang)` chỉ khớp `2,90%` (`5.227` dòng) do nhật ký chỉ phủ 5 tháng cuối (`09/2017–01/2018`). Nếu không có cờ `co_du_lieu_log`, bên phân tích sẽ nhầm sản phẩm thiếu dữ liệu log với sản phẩm có `0` lượt xem thật. |

## Kết quả chính

## Môi trường
