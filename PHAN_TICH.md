# Phân tích và thiết kế: đối soát chuyến và thanh toán

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `reconcile(trips, payments)` | `trips`: `list[str]` (mã chuyến thô); `payments`: `list[tuple[str, int\|float]]` (cặp `(mã chuyến, số tiền)`) | `dict[str, list[str]]` có 3 khóa `"chua_thanh_toan"`, `"khong_co_chuyen"`, `"thanh_toan_trung"`, mỗi danh sách giữ đúng thứ tự xuất hiện lần đầu và không lặp mã | - **Bẫy 1 (chuyến gửi lại):** mã lặp trong `trips` chỉ tính 1 lần.<br>- **Bẫy 2 (thanh toán ≥ 2 lần):** xuất hiện đúng 1 lần trong `"thanh_toan_trung"`; nếu không có trong `trips` thì có ở cả `"khong_co_chuyen"` và `"thanh_toan_trung"`.<br>- **Bẫy 3 (chữ thường/khoảng trắng):** chuẩn hóa qua `normalize` trước khi lưu/so khớp.<br>- **Bẫy 4 (list rỗng):** trả list rỗng `[]` ở các khóa tương ứng.<br>- **Bẫy 5 (200.000 phần tử):** xử lý < 2 giây nhờ tra cứu $O(1)$. |
| `report(result)` | `result`: `dict[str, list[str]]` (kết quả trả về từ `reconcile`) | `list[str]` gồm đúng 3 dòng theo thứ tự: `Chưa thanh toán (k): ...`, `Thanh toán không có chuyến (k): ...`, `Thanh toán trùng (k): ...` | - **Bẫy 4 (danh sách con rỗng):** phần sau dấu `:` ghi `không có` (ví dụ `"Chưa thanh toán (0): không có"`). |

## 2. Chạy tay reconcile của kịch bản

Dữ liệu kịch bản:
- `trips = ["CX0001", "CX0002", "cx0003 ", "CX0004", "CX0002", "CX0005"]`
- `payments = [("CX0001", 125000), ("CX0003", 48000), ("CX0009", 61000), ("cx0001", 125000), ("CX0005", 230000), ("CX0001", 125000), ("CX0009", 61000)]`

| Bước | Cấu trúc phụ 1 (`trip_set`: `set`) | Cấu trúc phụ 2 (`trip_order`: `list`) | Cấu trúc phụ 3 (`payment_counts`: `dict`) |
|---|---|---|---|
| Khởi tạo | `{}` | `[]` | `{}` |
| Sau khi duyệt xong `trips` | `{"CX0001", "CX0002", "CX0003", "CX0004", "CX0005"}` | `["CX0001", "CX0002", "CX0003", "CX0004", "CX0005"]` *(bỏ qua `"CX0002"` lặp)* | `{}` |
| Sau khi duyệt xong `payments` | `{"CX0001", "CX0002", "CX0003", "CX0004", "CX0005"}` | `["CX0001", "CX0002", "CX0003", "CX0004", "CX0005"]` | `{"CX0001": 3, "CX0003": 1, "CX0009": 2, "CX0005": 1}` *(giữ đúng thứ tự chèn lần đầu)* |
| Tổng hợp 3 danh sách | `chua_thanh_toan = ["CX0002", "CX0004"]` | `khong_co_chuyen = ["CX0009"]` | `thanh_toan_trung = ["CX0001", "CX0009"]` |

## 3. Thiết kế cấu trúc phụ

Để vừa tra cứu $O(1)$ trung bình vừa bảo toàn thứ tự xuất hiện lần đầu (không dùng `collections`), `reconcile` dùng 3 cấu trúc phụ chuẩn:
1. `trip_set` (`set`): lưu tập mã chuyến duy nhất đã chuẩn hóa của `trips` để kiểm tra `"có trong trips không"` (`code not in trip_set`) trong $O(1)$ trung bình.
2. `trip_order` (`list`): lưu các mã chuyến duy nhất của `trips` theo đúng thứ tự xuất hiện lần đầu (`if code not in trip_set` mới `append`) để xây dựng `"chua_thanh_toan"`.
3. `payment_counts` (`dict`): ánh xạ `mã chuyến chuẩn -> số lần thanh toán`. Trong Python 3.7+, `dict` vừa là bảng băm tra cứu $O(1)$ trung bình (`code not in payment_counts`), vừa giữ nguyên thứ tự khóa xuất hiện lần đầu trong `payments` (phục vụ trực tiếp cho `"khong_co_chuyen"` và `"thanh_toan_trung"`).

## 4. Vì sao không dùng list(set(...))

- `set` trong Python dùng bảng băm (hash table) không lưu thứ tự chèn phần tử, nên `list(set(...))` trả về các phần tử theo thứ tự các ô trong bảng băm (thay đổi ngẫu nhiên theo hash seed mỗi lần chạy), làm mất thứ tự thời gian mà các nhóm xử lý yêu cầu.
- **Ví dụ:** Với `trips = ["CX0002", "CX0001", "CX0004"]` và `payments = []`, kết quả đúng phải là `["CX0002", "CX0001", "CX0004"]`, nhưng `list(set(trips))` có thể trả về `["CX0004", "CX0002", "CX0001"]` hoặc thứ tự khác tùy phiên chạy Python.

## 5. Chi phí nếu tra trên list

- Nếu kiểm tra `"có trong danh sách thanh toán không"` bằng toán tử `in` trên `list` gồm $M = 200.000$ phần tử, mỗi lần `in` tốn trung bình $M / 2 = 100.000$ (xấu nhất $200.000$) phép so sánh.
- Với ngày có $N = 200.000$ chuyến cần kiểm tra, tổng số phép so sánh vào khoảng:
  - Trung bình (khi phần lớn không khớp hoặc gần cuối): lên tới ~$200.000 \times 100.000 = 2 \times 10^{10}$ (**20 tỷ**) phép so sánh (xấu nhất $200.000 \times 200.000 = 4 \times 10^{10}$, tức **40 tỷ** phép so sánh), chạy mất hàng chục phút thay vì dưới 2 giây.

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| 1. Kịch bản mẫu (`TRIPS`, `PAYMENTS`) | `chua_thanh_toan=['CX0002','CX0004']`, `khong_co_chuyen=['CX0009']`, `thanh_toan_trung=['CX0001','CX0009']` | `{'chua_thanh_toan': ['CX0002', 'CX0004'], 'khong_co_chuyen': ['CX0009'], 'thanh_toan_trung': ['CX0001', 'CX0009']}` (Đạt) |
| 2. Bẫy 1 — Chuyến gửi lại: `trips=["CX10","CX10","CX10"]`, `payments=[("CX10",50000)]` | Cả 3 danh sách đều rỗng `[]`, dòng báo cáo đều `(0): không có` | `{'chua_thanh_toan': [], 'khong_co_chuyen': [], 'thanh_toan_trung': []}` (Đạt) |
| 3. Bẫy 2 — Trùng 3 lần & không có chuyến: `trips=["CX10"]`, `payments=[("CX20",10000)]*3` | `chua=['CX10']`, `khong=['CX20']`, `trung=['CX20']` | `{'chua_thanh_toan': ['CX10'], 'khong_co_chuyen': ['CX20'], 'thanh_toan_trung': ['CX20']}` (Đạt) |
| 4. Bẫy 3 — Chữ thường & khoảng trắng: `trips=[" cx01 ","CX02"]`, `payments=[("CX01",30000)]` | `chua=['CX02']`, `khong=[]`, `trung=[]` | `{'chua_thanh_toan': ['CX02'], 'khong_co_chuyen': [], 'thanh_toan_trung': []}` (Đạt) |
| 5. Bẫy 4 — List rỗng: `trips=[]`, `payments=[("CX99",40000)]` (và `[], []`) | `chua=[]`, `khong=['CX99']`, `trung=[]`; với `[], []` trả 3 list rỗng | `{'chua_thanh_toan': [], 'khong_co_chuyen': ['CX99'], 'thanh_toan_trung': []}` (Đạt) |
| 6. Bẫy 5 — Ngày lớn: `200.000` trips, `200.000` payments | `len(chua)=1000`, `len(khong)=1000`, `trung=[]`, xong trong `< 2s` | `Ngày lớn: 1000 1000 0`, `test_ngay_lon` đạt trong `< 2s` (Đạt) |

## 7. Độ phức tạp

Gọi $N = \text{len}(\text{trips})$, $M = \text{len}(\text{payments})$, $U_T \le N$ là số mã chuyến duy nhất trong `trips`, $U_P \le M$ là số mã chuyến duy nhất trong `payments`.

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `normalize(code)` | $O(L)$ với $L$ là độ dài chuỗi mã chuyến | $O(L)$ cho chuỗi chuẩn hóa mới |
| `reconcile(trips, payments)` | **$O(N + M)$ trung bình** (duyệt `trips` một lượt với thao tác `set` $O(1)$ trung bình, duyệt `payments` một lượt với `dict` $O(1)$ trung bình, rồi duyệt tối đa $U_T + U_P$ phần tử để lập 3 kết quả) | **$O(U_T + U_P) = O(N + M)$** (lưu `trip_set`, `trip_order`, `payment_counts` và 3 danh sách kết quả) |
| `report(result)` | **$O(K)$** với $K \le U_T + U_P$ là tổng số mã trong 3 danh sách kết quả (nối chuỗi một lần cho mỗi dòng) | **$O(K)$** cho 3 chuỗi báo cáo đầu ra |
