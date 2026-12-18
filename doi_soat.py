"""Đối soát cuối ngày giữa nhật ký chuyến đi và nhật ký thanh toán của Xanh SM."""


def normalize(code):
    """Có sẵn. Mã chuyến chuẩn: bỏ khoảng trắng hai đầu, chữ in hoa."""
    return code.strip().upper()


def _format_line(label, codes):
    """Định dạng một dòng báo cáo đối soát từ nhãn và danh sách mã."""
    items = ", ".join(codes) if codes else "không có"
    return f"{label} ({len(codes)}): {items}"


def reconcile(trips, payments):
    """Trả dict ba danh sách: "chua_thanh_toan", "khong_co_chuyen", "thanh_toan_trung"."""
    # Dùng set để tra cứu O(1) và list để giữ đúng thứ tự xuất hiện lần đầu trong trips
    trip_set = set()
    trip_order = []
    for raw_code in trips:
        code = normalize(raw_code)
        if code not in trip_set:
            trip_set.add(code)
            trip_order.append(code)

    # Dùng dict (bảo toàn thứ tự chèn lần đầu) để vừa đếm số lần thanh toán vừa tra cứu O(1)
    payment_counts = {}
    for raw_code, _amount in payments:
        code = normalize(raw_code)
        payment_counts[code] = payment_counts.get(code, 0) + 1

    # Mỗi phép kiểm tra `in` trên payment_counts / trip_set đều đạt O(1) trung bình
    chua_thanh_toan = [code for code in trip_order if code not in payment_counts]
    khong_co_chuyen = [code for code in payment_counts if code not in trip_set]
    thanh_toan_trung = [code for code, count in payment_counts.items() if count >= 2]

    return {
        "chua_thanh_toan": chua_thanh_toan,
        "khong_co_chuyen": khong_co_chuyen,
        "thanh_toan_trung": thanh_toan_trung,
    }


def report(result):
    """Các dòng báo cáo đối soát (list chuỗi)."""
    return [
        _format_line("Chưa thanh toán", result["chua_thanh_toan"]),
        _format_line("Thanh toán không có chuyến", result["khong_co_chuyen"]),
        _format_line("Thanh toán trùng", result["thanh_toan_trung"]),
    ]


if __name__ == "__main__":
    trips = ["CX0001", "CX0002", "cx0003 ", "CX0004", "CX0002", "CX0005"]
    payments = [("CX0001", 125000), ("CX0003", 48000), ("CX0009", 61000), ("cx0001", 125000),
                ("CX0005", 230000), ("CX0001", 125000), ("CX0009", 61000)]
    for line in report(reconcile(trips, payments)):
        print(line)
    big_trips = ["CX%06d" % i for i in range(200000)]
    big_payments = [("CX%06d" % i, 50000) for i in range(1000, 201000)]
    big = reconcile(big_trips, big_payments)
    print("Ngày lớn:", len(big["chua_thanh_toan"]), len(big["khong_co_chuyen"]), len(big["thanh_toan_trung"]))
