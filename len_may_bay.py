"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    seat = text.strip().upper()
    if len(seat) < 2 or seat[-1] not in "ABCDEF" or not seat[:-1].isdigit():
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    row = int(seat[:-1])
    if row < 1 or row > 40:
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    return row, seat[-1]


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    normalized = name.strip().casefold()
    for index, group_name in enumerate(GROUPS):
        if group_name.casefold() == normalized:
            return index
    raise ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    ticket_code = ticket.strip().upper()
    if len(ticket_code) != 6 or not ticket_code.startswith("VJ") or not ticket_code[2:].isdigit():
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")

    for existing in passengers:
        if existing[0].upper() == ticket_code:
            raise ValueError(f"Hành khách đã check-in: {ticket_code}")

    rank = group_rank(group)
    canonical_group = GROUPS[rank]
    row, letter = parse_seat(seat)
    canonical_seat = f"{row}{letter}"

    for existing in passengers:
        if existing[2].upper() == canonical_seat:
            raise ValueError(f"Ghế {canonical_seat} đã có người")

    passengers.append([ticket_code, canonical_group, canonical_seat])
    return ticket_code


def _boarding_key(passenger):
    """Khóa so sánh: nhóm tăng dần, hàng giảm dần (-row), chữ ghế tăng dần."""
    row, letter = parse_seat(passenger[2])
    return (group_rank(passenger[1]), -row, letter)


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    result = [item[:] for item in passengers]
    for i in range(1, len(result)):
        current = result[i]
        current_key = _boarding_key(current)
        j = i - 1
        while j >= 0 and _boarding_key(result[j]) > current_key:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = current
    return result


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    n = len(passengers)
    text = k_text.strip()
    if not text.isdigit():
        raise ValueError(f"Số khách phải từ 1 đến {n}")
    k = int(text)
    if k < 1 or k > n:
        raise ValueError(f"Số khách phải từ 1 đến {n}")

    ordered = boarding_order(passengers)
    boarded_codes = [item[0] for item in ordered[:k]]
    boarded_set = set(boarded_codes)
    passengers[:] = [item for item in passengers if item[0] not in boarded_set]
    return boarded_codes
