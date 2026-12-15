# Phân tích và thiết kế: lệnh chờ Agribank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lệnh chờ | Không có | In từng lệnh theo thứ tự FIFO; cuối danh sách in `Tổng: <n> lệnh, <tổng tiền>` | Danh sách rỗng: in tổng 0 lệnh, 0đ; không làm thay đổi hàng đợi |
| 2. Nhập lệnh | Tài khoản nhận (chuỗi), số tiền (chuỗi số) | Kiểm tra tài khoản gồm đúng 13 chữ số; số tiền là số nguyên trong [10.000, 500.000.000]. Thêm cuối hàng, cấp mã LC tiếp theo | Tài khoản sai: `Lỗi: Số tài khoản phải gồm 13 chữ số`; tiền sai/âm/thập phân/ngoài khoảng: `Lỗi: Số tiền phải là số nguyên từ 10.000 đến 500.000.000`. Dữ liệu sai không thêm node, không cấp mã |
| 3. Xử lý lệnh | k (chuỗi biểu diễn số nguyên dương) | Lấy tối đa k lệnh từ đầu hàng, in từng lệnh đã xử lý và số lệnh còn lại | k không phải số nguyên dương: `Lỗi: Số lệnh phải là số nguyên dương`; hàng rỗng: `Lỗi: Không có lệnh chờ xử lý`. Nếu k lớn hơn size thì xử lý hết |
| 4. Đo | Không có; dùng n = 10.000, 20.000, 40.000 | In thời gian lấy hết bằng `list.pop(0)` và `remove_first`, cùng byte mỗi phần tử | Dữ liệu được dựng trước khi bấm giờ; chỉ đo thao tác lấy từ đầu |
| 5. Thoát | Chọn `5` | In `Agribank cảm ơn quý khách!` và kết thúc | Lựa chọn ngoài 1–5: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`; tiếp tục hiện menu |

## 2. Luồng chương trình

1. Khởi tạo `OrderLine` rỗng, có `head`, `tail`, `size`, `issued`; sau đó nạp 4 lệnh mẫu qua `make_line()`.
2. Lặp: in menu, đọc lựa chọn. Mỗi chức năng được gọi trong nhánh tương ứng; lỗi dữ liệu được bắt bằng `ValueError` và in tiền tố `Lỗi:`, không làm dừng chương trình.
3. Xem: duyệt từ `head` bằng con trỏ tạm, cộng số lệnh và số tiền, không thay đổi hàng đợi.
4. Nhập: xác thực cả hai trường trước; tạo mã từ bộ đếm `issued`, nối node vào `tail`, tăng `size` và `issued`.
5. Xử lý: xác thực k; lặp tối đa k lần, mỗi lần lấy `head`, in lệnh; nếu lấy node cuối thì đặt cả `head` và `tail` về `None`.
6. Đo: tạo riêng list và linked list trước khi đo; dùng đồng hồ `timeit` chỉ quanh vòng lặp lấy hết phần tử. Đo bộ nhớ bằng `sys.getsizeof` theo công thức đề bài.
7. Chọn 5 thì in lời cảm ơn và thoát.

## 3. Thời gian

| Thao tác | list | Danh sách liên kết | Lý do |
|---|---:|---:|---|
| Lấy một phần tử ở đầu | O(n) | O(1) | `pop(0)` phải dịch các phần tử còn lại; `remove_first` chỉ cập nhật `head` |
| Lấy hết n phần tử | O(n²) | O(n) | List dịch lần lượt n-1, n-2, ... phần tử; linked list thực hiện n lần thao tác O(1) |

**Môi trường đo:** Python 3.13.5 (CPython), Linux-6.18.64-x86_64-with-glibc2.41.

| n | pop(0) (ms) | remove_first (ms) |
|---:|---:|---:|
| 10,000 | 5.35 | 1.11 |
| 20,000 | 19.59 | 2.27 |
| 40,000 | 89.41 | 6.52 |

Khi n tăng gấp đôi, thời gian `pop(0)` tăng xấp xỉ theo bình phương (lý thuyết khoảng 4 lần); `remove_first` tăng xấp xỉ tuyến tính (lý thuyết khoảng 2 lần). Số đo thực tế có dao động do tải hệ thống và chi phí cố định, nên không nhất thiết đúng chính xác các tỷ lệ này.

## 4. Bộ nhớ

Theo công thức trong đề và `sys.getsizeof` trên môi trường đo:
- Một ô list: **8 byte** (phần con trỏ lưu tham chiếu; không tính đối tượng được tham chiếu).
- Một node: **136 byte** (kích thước đối tượng `Node` cộng `__dict__`; không tính bộ nhớ của giá trị).
- Với 40.000 phần tử, phần chênh lệch ước tính: **5000.00 KiB** (node nhiều hơn list).

Node tốn bộ nhớ hơn vì ngoài tham chiếu đến dữ liệu còn có tham chiếu `next` để nối node, cùng phần chi phí của đối tượng Python và từ điển thuộc tính `__dict__`. Danh sách Python lưu các tham chiếu liên tiếp trong vùng mảng nên chi phí mỗi ô thấp hơn. Đây là phép so sánh theo đúng công thức bài yêu cầu, chưa tính phần bộ nhớ của tuple lệnh và các đối tượng dữ liệu.

## 5. Kết luận

Danh sách liên kết đơn có `head` và `tail` giúp thêm cuối và lấy đầu đều O(1), phù hợp hàng đợi FIFO có nhiều lệnh và thường xuyên xử lý từ đầu. Đổi lại, mỗi node tốn bộ nhớ lớn hơn một ô list. Với hàng chục nghìn lệnh chờ, lợi ích giảm thời gian xử lý và tránh dịch chuyển hàng loạt phần tử thường đáng giá hơn phần bộ nhớ tăng thêm; cần cân đối với giới hạn RAM và tải thực tế. Trong hệ thống ngân hàng thật, cần bổ sung lưu bền vững, giao dịch nguyên tử, kiểm soát đồng thời, nhật ký và cơ chế khôi phục; cấu trúc dữ liệu trong bài chỉ minh họa hàng đợi trong bộ nhớ.
