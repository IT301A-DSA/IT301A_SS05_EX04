"""Chương trình menu dòng lệnh tiền điện tổ dân phố. Chạy: python main.py"""
from tien_dien import (TIERS, make_customers, money, usage, bill, breakdown, total_bill, top_user, update_reading,
                       find_customer)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== EVN HÀ NỘI - TIỀN ĐIỆN TỔ DÂN PHỐ 12 =====")
    print("1. Xem tiền điện")
    print("2. Ghi chỉ số mới")
    print("3. Tổng tiền cả tổ")
    print("4. Hộ dùng nhiều điện nhất")
    print("5. Thoát")


def view_menu(customers):
    """Chức năng 1, menu phụ: 1 mọi hộ "<mã> | <tên> | <kWh> kWh | <tiền>"; 2 chi tiết từng bậc của một hộ."""
    print("1. Xem mọi hộ")
    print("2. Xem chi tiết từng bậc của một hộ")
    choice = input("Chọn: ").strip()
    if choice == "1":
        # Mỗi hộ một dòng: mã | tên | số kWh | tiền điện
        for customer in customers:
            kwh = usage(customer)
            print(f"{customer[0]} | {customer[1]} | {kwh} kWh | {money(bill(kwh, TIERS))}")
    elif choice == "2":
        code = input("Nhập mã khách hàng: ")
        try:
            customer = find_customer(customers, code)
        except ValueError as error:  # mã không tồn tại: báo lỗi rồi về menu chính
            print(f"Lỗi: {error}")
            return
        rows = breakdown(usage(customer), TIERS)
        if not rows:  # hộ không dùng điện nên không có bậc nào
            print("Tháng này không dùng điện.")
        else:
            for level, kwh, amount in rows:
                print(f"Bậc {level}: {kwh} kWh = {money(amount)}")
    else:
        print("Lựa chọn không hợp lệ.")  # menu phụ chỉ hỏi một lần, rồi về menu chính


def update_menu(customers):
    """Chức năng 2: hỏi mã và chỉ số mới, ghi vào dữ liệu; dữ liệu sai thì in lỗi, không dừng chương trình."""
    code = input("Nhập mã khách hàng: ")
    reading_text = input("Nhập chỉ số mới: ")
    try:
        customer = update_reading(customers, code, reading_text)
    except ValueError as error:  # ba loại lỗi của update_reading, dữ liệu vẫn nguyên
        print(f"Lỗi: {error}")
        return
    kwh = usage(customer)
    print(f"Đã ghi {customer[0]}: {kwh} kWh, {money(bill(kwh, TIERS))}.")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    customers = make_customers()
    while True:
        show_menu()
        choice = input("Chọn chức năng: ").strip()
        if choice == "1":
            view_menu(customers)
        elif choice == "2":
            update_menu(customers)
        elif choice == "3":
            print(f"Tổng tiền điện cả tổ: {money(total_bill(customers, TIERS))}")
        elif choice == "4":
            top = top_user(customers)
            print(f"Dùng nhiều nhất: {top[0]} - {top[1]} ({usage(top)} kWh)")
        elif choice == "5":
            print("Đã chốt sổ ghi điện. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()