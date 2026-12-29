"""Chương trình menu dòng lệnh tính tốc độ bốc dỡ Gemadept. Chạy: python main.py"""
from toc_do_boc_do import make_ships, hours_needed, check_hours, choose, add_ship, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== GEMADEPT - TỐC ĐỘ BỐC DỠ NHỎ NHẤT =====")
    print("1. Xem hàng chờ cập bến")
    print("2. Thêm tàu")
    print("3. Chọn giải pháp")
    print("4. Tìm tốc độ nhỏ nhất")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    ships = make_ships()
    current_method = "2"
    solver = choose(current_method)

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()

        if choice == "1":
            if not ships:
                print("Chưa có tàu nào trong hàng chờ.")
            else:
                for code, count in ships:
                    print(f"{code} | {count} container")

        elif choice == "2":
            raw_code = input("Mã tàu: ")
            raw_count = input("Số container: ")
            try:
                ship_code = add_ship(ships, raw_code, raw_count)
                print(f"Đã thêm {ship_code}")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "3":
            print("1. Thử lần lượt")
            print("2. Tìm nhị phân trên tốc độ")
            method_input = input("Chọn giải pháp (1-2): ")
            try:
                solver = choose(method_input)
                current_method = method_input.strip()
                print(f"Đang dùng giải pháp {current_method}")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "4":
            hours_input = input("Số giờ cho phép: ")
            try:
                hours = check_hours(hours_input)
                speed, checks = solver(ships, hours)
                for code, count in ships:
                    ship_hours = (count + speed - 1) // speed
                    print(f"{code} | {count} container | {ship_hours} giờ")
                total_hours = hours_needed(ships, speed)
                print(f"Tốc độ nhỏ nhất: {speed} container/giờ, tổng {total_hours}/{hours} giờ")
                print(f"Giải pháp {current_method}: {checks} lần kiểm tra")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "5":
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms) | kiểm tra 1 | kiểm tra 2")
            for size, ms_v1, ms_v2, checks_v1, checks_v2 in benchmark():
                print(f"{size} | {ms_v1:.1f} | {ms_v2:.1f} | {checks_v1} | {checks_v2}")

        elif choice == "6":
            print("Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
