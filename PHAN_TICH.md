# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem thứ tự lên máy bay | Không có input (chỉ chọn `1`) | Danh sách đánh số `1. <mã> \| <nhóm> \| ghế <ghế>` theo thứ tự ưu tiên; danh sách gốc không đổi | Danh sách rỗng -> `Không còn khách chờ` |
| 2. Check-in hành khách | `ticket` (str), `group` (str), `seat` (str) | `Đã check-in <MÃ VÉ>` (chuẩn hóa chữ hoa mã vé, chữ ghế và tên nhóm chuẩn) | Mã sai dạng -> `Lỗi: Mã vé phải có dạng VJ và 4 chữ số`<br>Trùng mã -> `Lỗi: Hành khách đã check-in: <mã>`<br>Nhóm sai -> `Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường`<br>Ghế sai -> `Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F`<br>Ghế trùng -> `Lỗi: Ghế <ghế> đã có người` |
| 3. Mời khách lên máy bay | `k_text` (str, số nguyên `1..n`) | `Mời lên máy bay: <mã1>, <mã2>, ...` và xóa khỏi danh sách chờ | `k <= 0`, `k > n`, hoặc không phải số -> `Lỗi: Số khách phải từ 1 đến <n>`<br>Không còn ai -> `Không còn khách chờ` |
| 4. Thoát | Chọn `4` | `Còn <n> khách chờ. Tạm biệt!` | Chọn ngoài `1-4` -> `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình

```text
1. Khởi tạo passengers = make_passengers() (6 hành khách mẫu).
2. Lặp vô hạn:
   a. Gọi show_menu() và đọc choice = input("Chọn chức năng (1-4): ").strip().
   b. Nếu choice == "1":
      - Gọi ordered = boarding_order(passengers) (Insertion sort trên bản chép).
      - Nếu ordered rỗng -> in "Không còn khách chờ"; ngược lại in từng dòng đánh số từ 1.
   c. Nếu choice == "2":
      - Nhập ticket, group, seat.
      - Gọi check_in(passengers, ticket, group, seat) trong try/except ValueError.
      - Thành công -> in "Đã check-in <mã>"; lỗi -> in "Lỗi: <thông báo>".
   d. Nếu choice == "3":
      - Nếu passengers rỗng -> in "Không còn khách chờ".
      - Ngược lại nhập k_text, gọi board(passengers, k_text) trong try/except ValueError.
      - Thành công -> in "Mời lên máy bay: ..."; lỗi -> in "Lỗi: <thông báo>".
   e. Nếu choice == "4":
      - In "Còn <len(passengers)> khách chờ. Tạm biệt!" và thoát vòng lặp.
   f. Lựa chọn khác:
      - In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.".
```

## 3. Khóa so sánh ba tiêu chí

Để so sánh hai hành khách theo ba tiêu chí có chiều khác nhau (nhóm tăng dần, hàng ghế giảm dần, chữ ghế tăng dần) bằng một phép so sánh tuple chuẩn trong Python, hàm `_boarding_key(passenger)` trả về bộ 3 giá trị:

```python
(group_rank(passenger[1]), -row, letter)
```

- `group_rank(passenger[1])`: `0` (Hỗ trợ đặc biệt) < `1` (SkyBoss) < `2` (Thường) -> ưu tiên nhóm thấp hơn lên trước.
- `-row`: lấy dấu âm của số hàng (`1..40`). Khi hàng lớn hơn (cuối máy bay, ví dụ hàng `31` so với hàng `12`), `-31 < -12` nên hàng lớn hơn đứng trước.
- `letter`: ký tự `'A'..'F'`, so sánh theo thứ tự bảng chữ cái tăng dần (`'A'` trước `'F'`).

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

### Giải thuật
- Sao chép `passengers` sang `result` để không làm thay đổi danh sách gốc.
- Duyệt `i` từ `1` đến `len(result) - 1`:
  - Lưu `current = result[i]` và `current_key = _boarding_key(current)`.
  - Đặt `j = i - 1`.
  - Trong khi `j >= 0` và `_boarding_key(result[j]) > current_key`: dịch `result[j]` sang `result[j + 1]`, giảm `j` đi `1`.
  - Chèn `current` vào vị trí `result[j + 1]`.

### Lưu đồ

```mermaid
flowchart TD
    A["Bắt đầu: sao chép passengers -> result"] --> B["i = 1"]
    B --> C{"i < len(result)?"}
    C -- Không --> D["Trả về result"]
    C -- Có --> E["current = result[i], j = i - 1"]
    E --> F{"j >= 0 và key(result[j]) > key(current)?"}
    F -- Có --> G["result[j + 1] = result[j]; j = j - 1"]
    G --> F
    F -- Không --> H["result[j + 1] = current; i = i + 1"]
    H --> C
```

### Chạy tay trên 6 khách mẫu

Khởi tạo:
- `VJ1001`: `(2, -12, 'C')`
- `VJ1002`: `(1, -2, 'A')`
- `VJ1003`: `(2, -31, 'F')`
- `VJ1004`: `(0, -18, 'B')`
- `VJ1005`: `(2, -31, 'A')`
- `VJ1006`: `(1, -1, 'C')`

Quá trình chèn từng bước:
1. **i = 1 (`VJ1002`, khóa `(1, -2, 'A')`):** so với `VJ1001 (2, -12, 'C')` -> nhỏ hơn, đẩy `VJ1001` sang phải.
   -> `[VJ1002, VJ1001, VJ1003, VJ1004, VJ1005, VJ1006]`
2. **i = 2 (`VJ1003`, khóa `(2, -31, 'F')`):** so với `VJ1001 (2, -12, 'C')` -> nhỏ hơn; so với `VJ1002 (1, -2, 'A')` -> lớn hơn, dừng.
   -> `[VJ1002, VJ1003, VJ1001, VJ1004, VJ1005, VJ1006]`
3. **i = 3 (`VJ1004`, khóa `(0, -18, 'B')`):** nhỏ hơn cả `VJ1001`, `VJ1003`, `VJ1002` -> chèn lên đầu.
   -> `[VJ1004, VJ1002, VJ1003, VJ1001, VJ1005, VJ1006]`
4. **i = 4 (`VJ1005`, khóa `(2, -31, 'A')`):** nhỏ hơn `VJ1001` và `VJ1003` (cùng hàng 31 nhưng `'A' < 'F'`), lớn hơn `VJ1002`.
   -> `[VJ1004, VJ1002, VJ1005, VJ1003, VJ1001, VJ1006]`
5. **i = 5 (`VJ1006`, khóa `(1, -1, 'C')`):** nhỏ hơn `VJ1001`, `VJ1003`, `VJ1005`, lớn hơn `VJ1002 (1, -2, 'A')` (hàng 2 lên trước hàng 1).
   -> `[VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001]`
