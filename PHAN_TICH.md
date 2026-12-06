# Phân tích và thiết kế: tiền điện bậc thang

## 1. Input / Output

Quy ước chung:

- Mã khách hàng nhập vào được bỏ khoảng trắng hai đầu và đổi sang chữ hoa (`" pe004 "` thành `PE004`).
- Mọi thông báo lỗi khi in ra có tiền tố `Lỗi: `. Sau mỗi thao tác chương trình quay lại menu chính, không dừng vì lỗi.
- Các hàm nghiệp vụ không gọi `input()`, `print()`; chỉ `main.py` đọc và in. Lỗi nghiệp vụ được báo bằng `ValueError`, `main.py` bắt lại và in.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Menu chính | Lựa chọn (chuỗi `1` đến `5`) | In menu, chạy chức năng được chọn | Nhập `x`, `9`, chuỗi rỗng...: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi hiện lại menu |
| 1.1 Xem tiền điện, mọi hộ | Lựa chọn menu phụ `1` (chuỗi) | Mỗi hộ một dòng `<mã> \| <tên> \| <kWh> kWh \| <tiền>`, ví dụ `PE001 \| Nguyễn Văn Hòa \| 230 kWh \| 505.350đ` | Hộ không dùng điện (chỉ số mới bằng chỉ số cũ) vẫn in bình thường: `PE004 \| Đỗ Khánh Vy \| 0 kWh \| 0đ`. Menu phụ nhập sai: `Lựa chọn không hợp lệ.` rồi về menu chính |
| 1.2 Xem tiền điện, chi tiết từng bậc của một hộ | Lựa chọn menu phụ `2` (chuỗi), mã khách hàng (chuỗi) | Mỗi bậc có dùng điện một dòng `Bậc <số>: <kWh> kWh = <tiền>`, bậc 1 trước. Ví dụ PE001: `Bậc 1: 50 kWh = 94.650đ`, `Bậc 2: 50 kWh = 97.800đ`, `Bậc 3: 100 kWh = 227.100đ`, `Bậc 4: 30 kWh = 85.800đ` | Hộ 0 kWh: `Tháng này không dùng điện.`. Mã không có: `Lỗi: Không có khách hàng PE009` |
| 2. Ghi chỉ số mới | Mã khách hàng (chuỗi), chỉ số mới (chuỗi, đổi sang số nguyên) | `Đã ghi PE004: 50 kWh, 94.650đ.` (chỉ số mới bằng chỉ số cũ vẫn hợp lệ, ra 0 kWh) | `Lỗi: Không có khách hàng PE009`; `Lỗi: Chỉ số phải là số nguyên không âm` (với `1o0`, `-5`, `12.5`, chuỗi rỗng); `Lỗi: Chỉ số mới không được nhỏ hơn chỉ số cũ (880)`. Cả ba trường hợp đều giữ nguyên dữ liệu |
| 3. Tổng tiền cả tổ | Không nhập gì | `Tổng tiền điện cả tổ: 1.606.320đ` với dữ liệu mẫu; sau khi ghi 350 cho PE004 là `1.700.970đ` | Hộ 0 kWh cộng 0đ, không phải lỗi |
| 4. Hộ dùng nhiều điện nhất | Không nhập gì | `Dùng nhiều nhất: PE003 - Lê Minh Tâm (400 kWh)` | Hai hộ bằng nhau: lấy hộ đứng trước. Danh sách rỗng: `top_user` trả `None` (chương trình không xóa hộ nên menu không gặp trường hợp này) |
| 5. Thoát | Lựa chọn `5` (chuỗi) | `Đã chốt sổ ghi điện. Tạm biệt!` rồi dừng vòng lặp | Không có |

## 2. Luồng chương trình

Chương trình chính (`main`):

```
customers = make_customers()
lặp mãi:
    in menu chính; đọc lựa chọn, bỏ khoảng trắng hai đầu
    "1": view_menu(customers)
    "2": update_menu(customers)
    "3": in "Tổng tiền điện cả tổ: " + money(total_bill(customers, TIERS))
    "4": top = top_user(customers)
         in "Dùng nhiều nhất: <mã> - <tên> (<kWh> kWh)"
    "5": in "Đã chốt sổ ghi điện. Tạm biệt!"; thoát vòng lặp
    khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5." (quay lại đầu vòng lặp)
```

Chức năng 1 (`view_menu`), menu phụ chỉ hỏi một lần rồi về menu chính:

```
in menu phụ; đọc lựa chọn
"1": với mỗi hộ in "<mã> | <tên> | <kWh> kWh | <tiền>"
"2": đọc mã
     tìm hộ; không có -> in "Lỗi: Không có khách hàng <MÃ>", về menu chính
     rows = breakdown(usage(hộ), TIERS)
     rows rỗng -> in "Tháng này không dùng điện."
     ngược lại -> với mỗi (bậc, kWh, tiền) in "Bậc <bậc>: <kWh> kWh = <tiền>"
khác: in "Lựa chọn không hợp lệ."
```

Chức năng 2 (`update_menu` gọi `update_reading`):

```
đọc mã, đọc chỉ số mới (cả hai đều hỏi trước khi kiểm tra)
update_reading:
    tìm hộ theo mã          -> không có: ValueError "Không có khách hàng <MÃ>"
    chỉ số mới là số nguyên không âm? -> không: ValueError "Chỉ số phải là số nguyên không âm"
    chỉ số mới >= chỉ số cũ? -> không: ValueError "Chỉ số mới không được nhỏ hơn chỉ số cũ (<cũ>)"
    ghi chỉ số mới vào hộ, trả về hộ
main bắt ValueError -> in "Lỗi: <thông báo>"
thành công -> in "Đã ghi <mã>: <kWh> kWh, <tiền>."
```

Dữ liệu chỉ bị sửa ở dòng ghi cuối cùng, sau khi cả ba kiểm tra đã qua, nên khi có lỗi dữ liệu giữ nguyên.

## 3. Bốn hàm đệ quy

| Hàm | Trường hợp cơ sở | Bước đệ quy | Vì sao dừng |
|---|---|---|---|
| bill | `kwh <= 0` hoặc hết bậc: trả 0. Phần điện còn lại nằm gọn trong bậc đang xét (`kwh <= số kWh của bậc`, hoặc bậc cuối có `None`): trả `kwh * đơn giá` | `số kWh của bậc * đơn giá + bill(kwh - số kWh của bậc, tiers[1:])`: tính đầy bậc đầu, phần còn lại giao cho các bậc sau | Mỗi lần gọi bỏ đi một bậc (`tiers[1:]`), bảng giá hữu hạn nên tối đa 6 lần là hết bậc; bậc cuối `None` luôn là trường hợp cơ sở |
| breakdown | `kwh <= 0` hoặc hết bậc: trả `[]` | `[(bậc, used, used * đơn giá)] + breakdown(kwh - used, tiers[1:], bậc + 1)`, với `used` là cả bậc nếu còn dư điện, ngược lại là phần còn lại | Như `bill`: mỗi lần gọi bỏ một bậc; khi `used` bằng toàn bộ phần còn lại thì `kwh - used = 0` và gọi kế tiếp trả `[]` |
| total_bill | Danh sách hộ rỗng: trả 0 | `bill(usage(hộ đầu), tiers) + total_bill(customers[1:], tiers)` | Mỗi lần gọi bỏ một hộ, danh sách hữu hạn nên sau đúng n lần thì rỗng |
| top_user | Danh sách rỗng: trả `None` | `best = top_user(customers[1:])`; trả hộ đầu nếu `best` là `None` hoặc `usage(hộ đầu) >= usage(best)`, ngược lại trả `best` (dấu `>=` để bằng nhau thì hộ đứng trước thắng) | Mỗi lần gọi bỏ một hộ, sau đúng n lần thì rỗng |

Chạy tay `bill(230, TIERS)`:

| Tầng | kWh còn lại | Bậc | kWh tính ở bậc | Tiền bậc |
|---|---|---|---|---|
| 1 | 230 | 1 (50 kWh, 1.893đ) | 50 | 50 * 1.893 = 94.650đ |
| 2 | 180 | 2 (50 kWh, 1.956đ) | 50 | 50 * 1.956 = 97.800đ |
| 3 | 130 | 3 (100 kWh, 2.271đ) | 100 | 100 * 2.271 = 227.100đ |
| 4 | 30 | 4 (100 kWh, 2.860đ) | 30 (30 <= 100: trường hợp cơ sở) | 30 * 2.860 = 85.800đ |

Tầng 4 trả về 85.800đ mà không gọi tiếp. Các tầng trên cộng dần khi quay lui:

- Tầng 3 trả `227.100 + 85.800 = 312.900`
- Tầng 2 trả `97.800 + 312.900 = 410.700`
- Tầng 1 trả `94.650 + 410.700 = 505.350`

Kết quả `bill(230, TIERS) = 505.350đ`, khớp với dòng của PE001.

## 4. Độ sâu đệ quy

**`bill` (và `breakdown`)** phụ thuộc vào **số bậc**, không phụ thuộc số kWh. Mỗi tầng chỉ xử lý một bậc rồi bỏ nó khỏi `tiers`, nên độ sâu không vượt quá số bậc của bảng giá (6 bậc, nhiều nhất 6 tầng gọi). 230 kWh dùng 4 tầng; 400 kWh dùng 5 tầng; 100.000 kWh vẫn chỉ dùng 6 tầng vì bậc cuối không giới hạn nhận hết phần còn lại.

**`total_bill` (và `top_user`)** phụ thuộc vào **số hộ n**. Mỗi tầng xử lý một hộ rồi cắt nó đi (`customers[1:]`), nên cần n tầng cộng thêm một tầng cho danh sách rỗng, tức n + 1 tầng. Tổ mẫu 4 hộ dùng 5 tầng, 400 hộ dùng 401 tầng, vẫn dưới giới hạn mặc định của Python (`sys.getrecursionlimit()` là 1000), nên mục "400 hộ" chạy được. Chạy thử cho thấy khoảng 990 hộ vẫn chạy, còn 1000 hộ trở lên bị `RecursionError`.

**Tổ có 2.000 hộ**: `total_bill` và `top_user` cần khoảng 2.001 tầng, vượt giới hạn 1000 nên báo `RecursionError: maximum recursion depth exceeded`. Cách xử lý:

- Chia đôi danh sách mỗi lần gọi (đệ quy chia để trị): độ sâu chỉ còn khoảng log2(2000), xấp xỉ 11 tầng.
- Nâng giới hạn bằng `sys.setrecursionlimit(...)`: chạy được nhưng tốn bộ nhớ stack và có thể làm sập chương trình nếu nâng quá cao.
- Dùng vòng lặp thay cho đệ quy, nhưng bài này yêu cầu không dùng vòng lặp ở các hàm tính toán.

Ngoài độ sâu, mỗi tầng còn cắt danh sách (`customers[1:]`) nên tổng việc sao chép khoảng n²/2 phần tử; với 400 hộ vẫn chạy tức thì (mục "400 hộ" yêu cầu dưới 2 giây).