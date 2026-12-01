"""Đối soát danh sách đơn giữa hệ thống Shopee và đơn vị vận chuyển."""


def normalize_code(code):
    """Có sẵn: chuẩn hóa mã đơn (bỏ khoảng trắng hai đầu, chữ hoa)."""
    return code.strip().upper()


def same_orders_v1(ours, carrier):
    """Giải pháp thứ nhất: chuẩn hoá ra bản sao, sắp xếp rồi so từng cặp.

    Trả về True nếu hai list có cùng các mã đơn, mỗi mã cùng số lần, không kể thứ tự.
    Độ phức tạp: thời gian O(n log n), bộ nhớ phụ O(n).
    """
    ours_copy = []
    carrier_copy = []

    for i in range(len(ours)):
        ours_copy.append(normalize_code(ours[i]))

    for i in range(len(carrier)):
        carrier_copy.append(normalize_code(carrier[i]))

    ours_copy.sort()
    carrier_copy.sort()

    return ours_copy == carrier_copy


def same_orders_v2(ours, carrier):
    """Giải pháp thứ hai: đếm số lần xuất hiện của từng mã ở cả hai bên.

    Trả về như mục 2.1. Độ phức tạp: thời gian O(n^2), bộ nhớ phụ O(n).
    """
    if len(ours) != len(carrier):
        return False

    ours_copy = []
    carrier_copy = []

    for i in range(len(ours)):
        ours_copy.append(normalize_code(ours[i]))

    for i in range(len(carrier)):
        carrier_copy.append(normalize_code(carrier[i]))

    for code in ours_copy:
        count_ours = 0
        count_carrier = 0

        for item in ours_copy:
            if item == code:
                count_ours += 1

        for item in carrier_copy:
            if item == code:
                count_carrier += 1

        if count_carrier != count_ours:
            return False

    return True


def reconcile_message(ours, carrier):
    """Trả về thông báo đối soát, dùng giải pháp thứ nhất (xem đề, mục 2.2).

    Thứ tự xét: cả hai rỗng -> khác số đơn -> khớp -> lệch mã.
    Độ phức tạp: O(n log n).
    """
    if not ours and not carrier:
        return "Chưa có đơn để đối soát."

    if len(ours) != len(carrier):
        return f"Lệch: số đơn khác nhau ({len(ours)} và {len(carrier)})."

    if same_orders_v1(ours, carrier):
        return f"Khớp {len(ours)} đơn."

    return "Lệch: có mã đơn không khớp."


if __name__ == "__main__":
    ours = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]
    carrier = ["DH9003", " dh9001", "DH9005", "DH9002", "DH9004 "]
    print("Ngày 11/11:", same_orders_v1(ours, carrier), same_orders_v2(ours, carrier), "|", reconcile_message(ours, carrier))
    print("Thiếu một đơn:", reconcile_message(ours, carrier[:4]))
    twice = ["DH9001", "DH9001", "DH9002"]
    print("Trùng số lần khác nhau:", same_orders_v1(twice, ["DH9001", "DH9002", "DH9002"]), same_orders_v2(twice, ["DH9001", "DH9002", "DH9002"]))
    print("Sai một mã:", reconcile_message(ours, ["DH9003", "DH9001", "DH9005", "DH9002", "DH9006"]))
    print("Hai bên chưa có đơn:", reconcile_message([], []))
    print("List của đơn vị vận chuyển giữ nguyên:", carrier)
