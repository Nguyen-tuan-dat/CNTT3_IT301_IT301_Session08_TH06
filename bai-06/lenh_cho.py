"""Nghiệp vụ lệnh chuyển tiền chờ xử lý tại Agribank.

Lệnh là tuple (mã lệnh, số tài khoản nhận, số tiền). Lệnh được xử lý theo thứ tự nhập: lấy ở head, nhập ở tail.
Danh sách lệnh là danh sách liên kết đơn có head, tail, size. Không dùng list Python để lưu danh sách lệnh.
"""
import sys
import timeit


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class OrderLine:
    """Danh sách liên kết đơn có head, tail, size; issued là số lệnh đã cấp mã."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0
        self.issued = 0

    def add_last(self, value):
        """Thêm value sau tail, tăng size."""
        new_node = Node(value)

        # Trường hợp danh sách đang rỗng
        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1

    def remove_first(self):
        """Lấy và trả về giá trị ở head, giảm size; rỗng báo IndexError("danh sách rỗng, không có phần tử để lấy")."""
        if self.head is None:
            raise IndexError(
                "danh sách rỗng, không có phần tử để lấy"
            )
        value = self.head.value
        self.head = self.head.next
        self.size -= 1

        # Nếu lấy node cuối cùng
        if self.head is None:
            self.tail = None
        return value
    

def money(value):
    """Có sẵn. 2500000 -> "2.500.000đ"."""
    return f"{value:,}".replace(",", ".") + "đ"


def submit(line, account_text, amount_text):
    """Nhập lệnh: tài khoản đủ 13 chữ số, số tiền là số nguyên 10.000 đến 500.000.000. Mã lệnh "LC" + số lệnh đã cấp (4 chữ số).
    Lỗi: "Số tài khoản phải gồm 13 chữ số", "Số tiền phải là số nguyên từ 10.000 đến 500.000.000". Trả về lệnh vừa nhập."""
    # Chuẩn hóa dữ liệu
    account = str(account_text).strip()
    amount_string = str(amount_text).strip()

    # Kiểm tra tài khoản gồm đúng 13 chữ số
    if len(account) != 13 or not all(
        "0" <= char <= "9" for char in account
    ):
        raise ValueError(
            "Số tài khoản phải gồm 13 chữ số"
        )

    # Kiểm tra số tiền là số nguyên dương
    if not amount_string or not all(
        "0" <= char <= "9" for char in amount_string
    ):
        raise ValueError(
            "Số tiền phải là số nguyên từ 10.000 đến 500.000.000"
        )
    amount = int(amount_string)
    if amount < 10000 or amount > 500000000:
        raise ValueError(
            "Số tiền phải là số nguyên từ 10.000 đến 500.000.000"
        )

    # Cấp mã lệnh mới, không sử dụng lại mã cũ
    line.issued += 1
    order_id = f"LC{line.issued:04d}"
    order = (order_id, account, amount)

    # Thêm lệnh vào cuối hàng đợi
    line.add_last(order)
    return order


def make_line():
    """Có sẵn. Danh sách mẫu 4 lệnh."""
    line = OrderLine()
    for account, amount in [("1500201234567", "2500000"), ("3100205551234", "15000000"),
                            ("1500209876543", "750000"), ("5400201112223", "120000000")]:
        submit(line, account, amount)
    return line


def pending_total(line):
    """Tổng số tiền các lệnh đang chờ, duyệt từ head."""
    total = 0
    current = line.head

    # Duyệt từ đầu đến cuối danh sách
    while current is not None:
        total += current.value[2]
        current = current.next
    return total


def process(line, k_text):
    """Xử lý tối đa k lệnh (k nguyên dương) theo thứ tự, trả về list lệnh đã xử lý.
    Lỗi: "Số lệnh phải là số nguyên dương"; không còn lệnh: "Không có lệnh chờ xử lý"."""
    k_string = str(k_text).strip()

    # Kiểm tra k là số nguyên dương
    if not k_string or not all(
        "0" <= char <= "9" for char in k_string
    ):
        raise ValueError(
            "Số lệnh phải là số nguyên dương"
        )

    k = int(k_string)
    if k <= 0:
        raise ValueError(
            "Số lệnh phải là số nguyên dương"
        )

    # Kiểm tra hàng đợi rỗng
    if line.size == 0:
        raise ValueError(
            "Không có lệnh chờ xử lý"
        )
    processed = []

    # Lấy tối đa k lệnh từ đầu
    count = min(k, line.size)
    for _ in range(count):
        order = line.remove_first()
        processed.append(order)
    return processed


def bench_drain(sizes, number=1):
    """Với từng n: dựng sẵn list và OrderLine n phần tử (không tính giờ), đo (ms) lấy hết từ đầu bằng pop(0) và bằng remove_first.
    Trả về list bộ (n, ms list, ms danh sách liên kết)."""
    results = []

    for n in sizes:
        list_times = []
        linked_times = []

        for _ in range(number):

            # Dựng list ngoài phần đo
            data = list(range(n))

            # Chỉ đo pop(0)
            def drain_list():
                while data:
                    data.pop(0)
            elapsed = timeit.timeit(drain_list, number=1) * 1000
            list_times.append(elapsed)

            # Dựng danh sách liên kết ngoài phần đo
            line = OrderLine()

            for i in range(n):
                line.add_last(i)

            # Chỉ đo remove_first
            def drain_linked():
                while line.size > 0:
                    line.remove_first()

            elapsed = timeit.timeit(drain_linked, number=1) * 1000
            linked_times.append(elapsed)

        # Tính thời gian trung bình
        avg_list = sum(list_times) / number
        avg_linked = sum(linked_times) / number
        results.append((n, avg_list, avg_linked))
    return results


def memory_per_item():
    """Byte cho mỗi phần tử: list = (getsizeof([0] * 1000) - getsizeof([])) / 1000; node = getsizeof(Node(0)) + getsizeof(Node(0).__dict__).
    Không tính bộ nhớ của chính giá trị. Trả về (byte mỗi ô list, byte mỗi node)."""
    # Bộ nhớ một ô list
    slot = (sys.getsizeof([0] * 1000) - sys.getsizeof([])) / 1000

    # Bộ nhớ một node
    sample = Node(0)
    node = (sys.getsizeof(sample) + sys.getsizeof(sample.__dict__))
    return slot, node
