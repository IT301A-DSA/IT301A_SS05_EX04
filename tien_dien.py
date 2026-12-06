"""Nghiệp vụ tính tiền điện bậc thang cho một tổ dân phố, Điện lực EVN Hà Nội.

Mỗi hộ là một list: [mã khách hàng, tên chủ hộ, chỉ số cũ, chỉ số mới] (kWh). Điện tiêu thụ = chỉ số mới - chỉ số cũ.
Bảng giá bậc thang (minh họa, chưa gồm VAT) là list các bộ (số kWh của bậc, đơn giá đồng/kWh); bậc cuối có số kWh None (không giới hạn).
Các hàm tính toán viết bằng ĐỆ QUY, không dùng vòng lặp.
"""

TIERS = [(50, 1893), (50, 1956), (100, 2271), (100, 2860), (100, 3197), (None, 3302)]
SAMPLE_CUSTOMERS = [
    ["PE001", "Nguyễn Văn Hòa", 1200, 1430],
    ["PE002", "Trần Thị Lan", 880, 920],
    ["PE003", "Lê Minh Tâm", 5040, 5440],
    ["PE004", "Đỗ Khánh Vy", 300, 300],
]


def make_customers():
    """Có sẵn. Trả về bản sao danh sách hộ mẫu."""
    return [c[:] for c in SAMPLE_CUSTOMERS]


def money(amount):
    """Có sẵn. 505350 -> "505.350đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def usage(customer):
    """Có sẵn. Số kWh tiêu thụ của một hộ."""
    return customer[3] - customer[2]


def find_customer(customers, code):
    """Hàm phụ (không bắt buộc). Tìm hộ theo mã, bỏ khoảng trắng hai đầu và không phân biệt hoa thường.
    Không thấy thì báo ValueError("Không có khách hàng <MÃ>")."""
    code = code.strip().upper()  # chuẩn hóa mã: " pe004 " -> "PE004"
    for customer in customers:
        if customer[0].upper() == code:
            return customer
    raise ValueError(f"Không có khách hàng {code}")


def bill(kwh, tiers):
    """Tiền điện (đồng) của kwh kWh theo bảng tiers. Đệ quy trên các bậc, không vòng lặp."""
    # Trường hợp cơ sở 1: hết điện để tính hoặc hết bậc -> không còn tiền nào nữa
    if kwh <= 0 or not tiers:
        return 0
    size, price = tiers[0]  # bậc đang xét: (số kWh của bậc, đơn giá)
    # Trường hợp cơ sở 2: phần điện còn lại nằm gọn trong bậc này (bậc cuối size = None nhận hết)
    if size is None or kwh <= size:
        return kwh * price
    # Bước đệ quy: tính đầy bậc này, phần còn lại (kwh - size) giao cho các bậc sau
    return size * price + bill(kwh - size, tiers[1:])


def breakdown(kwh, tiers, level=1):
    """List bộ (bậc, số kWh, tiền) cho các bậc có dùng điện, bậc 1 trước. Đệ quy, không vòng lặp."""
    # Trường hợp cơ sở: hết điện để chia hoặc hết bậc -> không còn dòng nào nữa
    if kwh <= 0 or not tiers:
        return []
    size, price = tiers[0]
    # Số kWh rơi vào bậc này: cả bậc nếu còn dư điện, ngược lại chỉ phần còn lại
    used = kwh if size is None or kwh <= size else size
    # Bước đệ quy: dòng của bậc này đứng trước, nối với chi tiết các bậc sau (bậc +1)
    return [(level, used, used * price)] + breakdown(kwh - used, tiers[1:], level + 1)


def total_bill(customers, tiers):
    """Tổng tiền điện của mọi hộ. Đệ quy trên list hộ, không vòng lặp."""
    # Trường hợp cơ sở: không còn hộ nào -> tổng bằng 0
    if not customers:
        return 0
    # Bước đệ quy: tiền của hộ đầu + tổng của các hộ còn lại
    return bill(usage(customers[0]), tiers) + total_bill(customers[1:], tiers)


def top_user(customers):
    """Hộ dùng nhiều kWh nhất; bằng nhau lấy hộ đứng trước; rỗng trả None. Đệ quy, không vòng lặp, không max()."""
    # Trường hợp cơ sở: list rỗng -> không có hộ nào
    if not customers:
        return None
    # Bước đệ quy: tìm hộ dùng nhiều nhất trong phần còn lại, rồi so với hộ đầu
    best_of_rest = top_user(customers[1:])
    # Dùng >= để khi bằng nhau, hộ đứng trước (hộ đầu) thắng
    if best_of_rest is None or usage(customers[0]) >= usage(best_of_rest):
        return customers[0]
    return best_of_rest


def update_reading(customers, code, reading_text):
    """Ghi chỉ số mới cho hộ có mã code, trả về hộ đó. Lỗi (dữ liệu giữ nguyên): "Không có khách hàng <MÃ>",
    "Chỉ số phải là số nguyên không âm", "Chỉ số mới không được nhỏ hơn chỉ số cũ (<cũ>)"."""
    # Kiểm tra lần lượt, lỗi nào gặp trước thì báo ngay; chưa sửa gì cho tới khi mọi kiểm tra đều qua
    customer = find_customer(customers, code)
    text = reading_text.strip()
    # Chỉ nhận chữ số 0-9: loại "1o0", "-5", "12.5", chuỗi rỗng
    if not (text.isascii() and text.isdigit()):
        raise ValueError("Chỉ số phải là số nguyên không âm")
    new_reading = int(text)
    old_reading = customer[2]
    if new_reading < old_reading:  # bằng chỉ số cũ vẫn được (dùng 0 kWh)
        raise ValueError(f"Chỉ số mới không được nhỏ hơn chỉ số cũ ({old_reading})")
    customer[3] = new_reading
    return customer