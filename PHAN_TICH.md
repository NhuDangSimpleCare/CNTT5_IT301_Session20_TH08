# Phân tích và thiết kế: tốc độ bốc dỡ Gemadept

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hàng chờ cập bến | Chọn menu `"1"` (`str`) | Mỗi tàu một dòng: `<mã tàu> \| <số container> container` | Nếu hàng chờ trống: `Chưa có tàu nào trong hàng chờ.` |
| 2. Thêm tàu | Chọn `"2"`, nhập mã tàu (`str`, không phân biệt hoa thường) và số container (`str`) | Thêm vào cuối hàng chờ, in `Đã thêm <mã>` | Sai định dạng mã (`GMD` + 2 chữ số): `Lỗi: Mã tàu phải có dạng GMD và 2 chữ số`. Mã trùng: `Lỗi: Mã tàu đã có: <mã>`. Số container không phải số nguyên trong `1..5000`: `Lỗi: Số container phải là số nguyên từ 1 đến 5000` |
| 3. Chọn giải pháp | Chọn `"3"`, nhập `"1"` hoặc `"2"` (`str`) | Cập nhật hàm giải pháp đang dùng, in `Đang dùng giải pháp <1\|2>` | Ngoài `"1"`, `"2"`: `Lỗi: Giải pháp phải là 1 hoặc 2` (giữ nguyên giải pháp cũ) |
| 4. Tìm tốc độ nhỏ nhất | Chọn `"4"`, nhập số giờ cho phép (`str`) | In từng tàu `<mã> \| <c> container \| <giờ> giờ`, dòng `Tốc độ nhỏ nhất: <s> container/giờ, tổng <h>/<T> giờ`, dòng `Giải pháp <g>: <k> lần kiểm tra` | Số giờ không phải số nguyên trong `1..10000`: `Lỗi: Số giờ phải là số nguyên từ 1 đến 10000`. Chưa có tàu nào: `Lỗi: Chưa có tàu nào`. Số giờ `<` số tàu: `Lỗi: Không thể xong <n> tàu trong <T> giờ` |
| 5. Đo so sánh hai giải pháp | Chọn `"5"` (`str`) | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms) \| kiểm tra 1 \| kiểm tra 2` cho `n = 100, 200, 400` với `T = 3n` | Không có lỗi nhập liệu |
| 6. Thoát | Chọn `"6"` (`str`) | `Tạm biệt!` và kết thúc chương trình | Lựa chọn menu ngoài `1..6`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

1. Khởi tạo `ships = make_ships()`, đặt mặc định `current_method = "2"` và `solver = choose("2")` (`min_speed_v2`).
2. Vào vòng lặp menu chính:
   - Gọi `show_menu()` và đọc `choice = input("Chọn chức năng (1-6): ").strip()`.
   - Nếu `choice == "1"`: in danh sách các tàu trong `ships`.
   - Nếu `choice == "2"`: đọc mã tàu và số container; gọi `add_ship(ships, raw_code, raw_count)` trong `try...except ValueError`. Hợp lệ in `Đã thêm <mã>`, lỗi in `Lỗi: <error>`.
   - Nếu `choice == "3"`: in menu phụ (1. Thử lần lượt, 2. Tìm nhị phân trên tốc độ), đọc lựa chọn, gọi `choose(method_input)` trong `try...except ValueError`. Hợp lệ cập nhật `solver`, `current_method` và in `Đang dùng giải pháp <current_method>`; lỗi in `Lỗi: <error>`.
   - Nếu `choice == "4"`: đọc số giờ, gọi `check_hours` rồi `solver(ships, hours)` trong `try...except ValueError`. Hợp lệ in số giờ từng tàu `(count + speed - 1) // speed`, tổng giờ và số lần kiểm tra; lỗi in `Lỗi: <error>`.
   - Nếu `choice == "5"`: in tiêu đề bảng, gọi `benchmark()` và in các dòng số đo.
   - Nếu `choice == "6"`: in `Tạm biệt!` và `break`.
   - Trường hợp khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`.

## 3. Hai giải pháp: ý tưởng, tính đơn điệu, mã giả

### Tính đơn điệu và đoạn tìm kiếm `[1, max_containers]`

Với dữ liệu mẫu `ships = [("GMD01", 340), ("GMD02", 125), ("GMD03", 610), ("GMD04", 90), ("GMD05", 455)]` và `hours = 20`:

| Tốc độ `s` (container/giờ) | Giờ từng tàu `ceil(c / s)` | `hours_needed(ships, s)` | Kịp `<= 20` giờ? |
|---:|---|---:|:---:|
| 50 | 7 + 3 + 13 + 2 + 10 | 35 | Không |
| 80 | 5 + 2 + 8 + 2 + 6 | 23 | Không |
| 89 | 4 + 2 + 7 + 2 + 6 | 21 | Không |
| 90 | 4 + 2 + 7 + 1 + 6 | 20 | **Có** |
| 100 | 4 + 2 + 7 + 1 + 5 | 19 | **Có** |
| 305 | 2 + 1 + 2 + 1 + 2 | 8 | **Có** |
| 610 | 1 + 1 + 1 + 1 + 1 | 5 | **Có** |

- **Tính đơn điệu:** Khi tốc độ `s` tăng, mỗi hạng tử $\lceil c_i / s \rceil$ không tăng, nên tổng `hours_needed(ships, s)` **đơn điệu giảm (không tăng)**. Do đó tồn tại một ngưỡng `s*`: mọi `s < s*` đều không kịp (`> hours`), còn mọi `s >= s*` đều kịp (`<= hours`).
- **Vì sao đoạn tìm là `[1, M]` với `M = max(count)`:**
  - Cận dưới là `1` vì tốc độ phải là số nguyên dương (ít nhất 1 container/giờ).
  - Cận trên là `M` (số container của tàu lớn nhất, ở dữ liệu mẫu là `610`) vì ở tốc độ `s = M`, mọi tàu đều có `c <= M` nên mỗi tàu chỉ tốn đúng $\lceil c / M \rceil = 1$ giờ, tổng là `len(ships)` giờ. Vì đã kiểm tra khả thi `hours >= len(ships)` nên `s = M` **chắc chắn luôn kịp**, và tốc độ lớn hơn `M` không làm giảm thêm số giờ nào nữa (mỗi tàu vẫn mất tối thiểu 1 giờ).

### Giải pháp 1 (`min_speed_v1`) — Thử lần lượt
- **Ý tưởng:** Kiểm tra khả thi, rồi thử tuần tự `speed = 1, 2, 3, ...`; tốc độ đầu tiên thỏa `hours_needed(ships, speed) <= hours` chắc chắn là tốc độ nhỏ nhất.
- **Mã giả:**
```text
hàm min_speed_v1(ships, hours):
    check_feasible(ships, hours)
    speed = 1
    checks = 0
    lặp mãi:
        checks = checks + 1
        nếu hours_needed(ships, speed) <= hours:
            trả về (speed, checks)
        speed = speed + 1
```

### Giải pháp 2 (`min_speed_v2`) — Tìm kiếm nhị phân trên đáp án
- **Ý tưởng:** Nhờ tính đơn điệu, tìm giá trị nhỏ nhất trong `[1, M]` thỏa điều kiện "kịp" bằng cách liên tục chia đôi đoạn `[low, high]`.
- **Mã giả:**
```text
hàm min_speed_v2(ships, hours):
    check_feasible(ships, hours)
    low = 1
    high = max(c với (_, c) trong ships)
    best = high
    checks = 0
    trong khi low <= high:
        mid = (low + high) // 2
        checks = checks + 1
        nếu hours_needed(ships, mid) <= hours:
            best = mid
            high = mid - 1      # thử tìm tốc độ nhỏ hơn
        ngược lại:
            low = mid + 1       # chưa kịp, phải tăng tốc độ
    trả về (best, checks)
```

## 4. Giải pháp 2: bất biến, chạy tay 20 giờ

### Câu bất biến của `best`
Trước và sau mỗi lượt lặp `while low <= high`:
- `best` luôn là **một tốc độ hợp lệ (kịp giờ)**: `hours_needed(ships, best) <= hours`.
- Mọi tốc độ nhỏ hơn `low` đều **không kịp** (`hours_needed(ships, s) > hours` với mọi `1 <= s < low`).
- Mọi tốc độ lớn hơn `high` đều **kịp** và có giá trị `>= best` (nên đáp án tối ưu nếu nhỏ hơn `best` bắt buộc nằm trong `[low, high]`).

Khi vòng lặp kết thúc (`low > high`), mọi `s < low` đều không kịp còn `best = low` là tốc độ nhỏ nhất kịp giờ.

### Chạy tay với dữ liệu mẫu và `hours = 20`
`ships = [340, 125, 610, 90, 455]`, khởi tạo `low = 1`, `high = 610`, `best = 610`, `checks = 0`:

| Lần (`checks`) | `low` | `high` | `mid` | `hours_needed(ships, mid)` | So với `20` | Cập nhật | `best` |
|---:|---:|---:|---:|---:|:---:|---|---:|
| 1 | 1 | 610 | 305 | 8 (2+1+2+1+2) | `<= 20` (kịp) | `best = 305`, `high = 304` | 305 |
| 2 | 1 | 304 | 152 | 13 (3+1+5+1+3) | `<= 20` (kịp) | `best = 152`, `high = 151` | 152 |
| 3 | 1 | 151 | 76 | 24 (5+2+9+2+6) | `> 20` (chậm) | `low = 77` | 152 |
| 4 | 77 | 151 | 114 | 16 (3+2+6+1+4) | `<= 20` (kịp) | `best = 114`, `high = 113` | 114 |
| 5 | 77 | 113 | 95 | 19 (4+2+7+1+5) | `<= 20` (kịp) | `best = 95`, `high = 94` | 95 |
| 6 | 77 | 94 | 85 | 22 (4+2+8+2+6) | `> 20` (chậm) | `low = 86` | 95 |
| 7 | 86 | 94 | 90 | 20 (4+2+7+1+6) | `<= 20` (kịp) | `best = 90`, `high = 89` | 90 |
| 8 | 86 | 89 | 87 | 22 (4+2+8+2+6) | `> 20` (chậm) | `low = 88` | 90 |
| 9 | 88 | 89 | 88 | 21 (4+2+7+2+6) | `> 20` (chậm) | `low = 89` | 90 |
| 10 | 89 | 89 | 89 | 21 (4+2+7+2+6) | `> 20` (chậm) | `low = 90` | 90 |

Sau lần 10: `low = 90 > high = 89` -> dừng vòng lặp, trả về `(90, 10)`.
Kiểm tra bẫy "đúng nhỏ nhất": `hours_needed(ships, 90) = 20 <= 20` và `hours_needed(ships, 89) = 21 > 20`.

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 (`min_speed_v1`) | Giải pháp 2 (`min_speed_v2`) |
|---|---|---|
| Tốc độ | Chậm: $O(n \cdot s^*)$, xấu nhất $O(n \cdot M)$ (với `M = 5000`, `n = 100.000` cần tới hàng trăm triệu phép tính) | Rất nhanh: $O(n \log M)$, với `M <= 5000` tối đa chỉ $\lfloor \log_2 5000 \rfloor + 1 = 13$ lần gọi `hours_needed` |
| Bộ nhớ phụ | $O(1)$ (chỉ dùng vài biến nguyên `speed`, `checks`) | $O(1)$ (chỉ dùng vài biến nguyên `low`, `high`, `mid`, `best`, `checks`) |
| Độ dễ đọc | Rất trực quan, dễ hiểu ngay lập tức | Dễ đọc nếu nắm mẫu tìm kiếm nhị phân và bất biến `best` |
| Dễ bảo trì | Dễ sửa điều kiện kiểm tra, nhưng khó mở rộng khi dữ liệu lớn | Gọn gàng, tách biệt hàm `hours_needed` và khung tìm nhị phân; chỉ cần lưu ý tính đơn điệu khi đổi công thức |
| Phù hợp bối cảnh | Chỉ phù hợp kiểm chứng đáp án (oracle) trên tập nhỏ | Rất phù hợp cho điều độ cảng thực tế, kể cả giờ cao điểm hàng trăm nghìn tàu |

Phiên bản Python, máy đo: **Python 3.14.6**, Windows 11 (AMD64), CPU 13th Gen Intel(R) Core(TM) i5-13500HX.

Bảng số đo chức năng 5 (`hours = 3n`, hạt giống `20`):

| n | giải pháp 1 (ms) | giải pháp 2 (ms) | kiểm tra 1 | kiểm tra 2 |
|---:|---:|---:|---:|---:|
| 100 | 5.0 | 0.1 | 894 | 13 |
| 200 | 10.5 | 0.1 | 934 | 12 |
| 400 | 21.2 | 0.3 | 962 | 12 |

Big-O (với `n = len(ships)`, `M = max(count)`, `s*` là tốc độ tối ưu):
- **Giải pháp 1:** Thời gian $O(n \cdot s^*)$ (xấu nhất $O(n \cdot M)$), bộ nhớ phụ $O(1)$.
- **Giải pháp 2:** Thời gian $O(n \log M)$, bộ nhớ phụ $O(1)$.

## 6. Lựa chọn

Chọn **Giải pháp 2 (`min_speed_v2` — Tìm kiếm nhị phân trên đáp án)** làm giải pháp mặc định cho hệ thống cảng Gemadept vì:
1. **Cùng kết quả chính xác** với giải pháp 1 trên mọi đầu vào (đã kiểm chứng trên 300 bộ ngẫu nhiên và các trường hợp biên).
2. **Hiệu năng vượt trội**: thực đo nhanh hơn ~50–100 lần ngay cả ở `n = 400` (0.3 ms so với 21.2 ms; 12 lần kiểm tra so với 962 lần), và xử lý được 100.000 tàu trong dưới 3 giây với tối đa 13 lần kiểm tra, trong khi giải pháp 1 sẽ mất rất lâu.
3. **Không tốn thêm bộ nhớ** ($O(1)$ như giải pháp 1) và mã nguồn vẫn ngắn gọn, rõ ràng. Giải pháp 1 chỉ nên giữ lại để đối chiếu kiểm thử trên dữ liệu nhỏ.
