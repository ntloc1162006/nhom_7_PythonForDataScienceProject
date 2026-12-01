# Cách lấy dữ liệu

Dữ liệu thô **không** được đẩy lên GitHub (đã bị chặn bởi `.gitignore`).
Mỗi thành viên tự tải dữ liệu về theo hướng dẫn dưới đây.

## 1. Nguồn dữ liệu

- Tên nguồn: (điền tên bộ dữ liệu của nhóm)
- Đường dẫn: (điền link tải hoặc link API)
- Giấy phép / điều khoản sử dụng: (điền nếu có)

## 2. Các bước tải

1. Tải tệp dữ liệu từ đường dẫn ở trên.
2. Đặt tệp vào thư mục `data/raw/` với đúng tên khai báo trong `cau_hinh.yaml`
   (mặc định: `du_lieu.csv` hoặc `du_lieu.json`).
3. Nếu dùng API, kiểm tra mục `nguon_du_lieu.api` trong `cau_hinh.yaml`
   (url, kích thước trang, số trang tối đa).

## 3. Kiểm tra

Chạy lệnh sau để kiểm tra việc nạp dữ liệu:

    pytest tests/test_nap.py

## 4. Lưu ý

- Không sửa trực tiếp tệp trong `data/raw/`. Mọi bước làm sạch ghi ra `data/processed/`.
- Bộ đệm của `NapApiPhanTrang` cũng được lưu trong `data/raw/` và không bị đẩy lên GitHub.