"""Chương trình menu dòng lệnh lệnh chuyển tiền chờ Agribank. Chạy: python main.py"""
from lenh_cho import make_line, money, submit, pending_total, process, bench_drain, memory_per_item

SIZES = (10000, 20000, 40000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== AGRIBANK - LỆNH CHUYỂN TIỀN CHỜ XỬ LÝ =====")
    print("1. Xem lệnh chờ")
    print("2. Nhập lệnh")
    print("3. Xử lý lệnh")
    print("4. Đo so sánh với list")
    print("5. Thoát")

def show_pending(line):
    """Hiển thị các lệnh đang chờ và tổng tiền."""

    current = line.head

    # Duyệt danh sách từ đầu đến cuối
    while current is not None:
        order_id, account, amount = current.value

        print(
            f"{order_id} | {account} | {money(amount)}"
        )

        current = current.next

    # Hiển thị tổng số lệnh và tổng tiền
    print(
        f"Tổng: {line.size} lệnh, "
        f"{money(pending_total(line))}"
    )


def show_benchmark():
    """Đo và hiển thị thời gian, bộ nhớ."""
    print("n | pop(0) (ms) | remove_first (ms)")
    results = bench_drain(SIZES)
    for n, list_time, linked_time in results:
        print(f"{n} | {list_time:.1f} | {linked_time:.1f}")

    # Đo bộ nhớ mỗi phần tử
    slot, node = memory_per_item()
    print(
        f"Bộ nhớ mỗi phần tử: "
        f"list {slot:g} byte, node {node} byte"
    )


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    # Khởi tạo hàng đợi mẫu
    line = make_line()

    while True:
        show_menu()

        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            break

        # Chức năng 1: Xem lệnh chờ
        if choice == "1":
            show_pending(line)

        # Chức năng 2: Nhập lệnh
        elif choice == "2":
            try:
                account = input("Tài khoản nhận: ")
                amount = input("Số tiền: ")

                order = submit(line, account, amount)

                print(
                    f"Đã nhập {order[0]}: "
                    f"{money(order[2])}. "
                    f"Còn {line.size} lệnh chờ."
                )

            except ValueError as error:
                print(f"Lỗi: {error}")

            except EOFError:
                break

        # Chức năng 3: Xử lý lệnh
        elif choice == "3":
            try:
                k = input("Số lệnh cần xử lý: ")

                processed = process(line, k)

                for order in processed:
                    print(
                        f"Đã xử lý {order[0]}: "
                        f"{money(order[2])}"
                    )

                print(f"Còn {line.size} lệnh chờ.")

            except ValueError as error:
                print(f"Lỗi: {error}")

            except EOFError:
                break

        # Chức năng 4: Đo so sánh
        elif choice == "4":
            show_benchmark()

        # Chức năng 5: Thoát
        elif choice == "5":
            print("Agribank cảm ơn quý khách!")
            break

        # Lựa chọn không hợp lệ
        else:
            print(
                "Lựa chọn không hợp lệ, "
                "vui lòng nhập số từ 1 đến 5."
            )


if __name__ == "__main__":
    main()