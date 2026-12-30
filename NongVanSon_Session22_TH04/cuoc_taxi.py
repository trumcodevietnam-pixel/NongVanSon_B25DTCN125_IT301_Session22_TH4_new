"""Tính cước taxi Vinasun theo bậc quãng đường: tra bậc bằng bisect, cước lũy tiến theo từng bậc."""
from bisect import bisect_left

LIMITS = [10, 100, 300]  # ngưỡng bậc theo đơn vị 0,1 km: đến 1 km, đến 10 km, đến 30 km, trên 30 km
RATES = {"4": [12000, 15800, 13600, 11000], "7": [13000, 17600, 15000, 12400]}  # đồng/km mỗi bậc
NAMES = {"4": "xe 4 chỗ", "7": "xe 7 chỗ"}


def money(value):
    """Có sẵn. 188200 -> "188.200đ"."""
    return "{:,}".format(value).replace(",", ".") + "đ"


def show_km(tenths):
    """Có sẵn. 125 -> "12.5 km"."""
    return "%d.%d km" % (tenths // 10, tenths % 10)


def check_car(text):
    """Loại xe "4" hoặc "7"; trả chuỗi đã bỏ khoảng trắng."""
    car = text.strip()
    if car not in RATES:
        raise ValueError("Loại xe phải là 4 hoặc 7")
    return car


def parse_km(text):
    """Đọc quãng đường "12.5" (tối đa một chữ số thập phân, 0.1 đến 999.9); trả số nguyên theo đơn vị 0,1 km."""
    message = "Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân"
    # Đọc bằng chuỗi, không qua số thực nên không có sai số làm lệch ngưỡng
    parts = text.strip().split(".")
    whole = parts[0]
    fraction = parts[1] if len(parts) == 2 else "0"
    valid = (len(parts) <= 2 and whole.isascii() and whole.isdigit()
             and len(fraction) == 1 and fraction.isascii() and fraction.isdigit())
    if not valid:
        raise ValueError(message)
    tenths = int(whole) * 10 + int(fraction)
    if not 1 <= tenths <= 9999:
        raise ValueError(message)
    return tenths


def tier_of(tenths):
    """Bậc (0 đến 3) của quãng đường; ngưỡng thuộc bậc dưới ("đến 10 km" gồm 10 km). Dùng bisect, không if."""
    # bisect_left: số bằng đúng một ngưỡng được xếp vào bậc dưới của ngưỡng đó
    return bisect_left(LIMITS, tenths)


def fare(car, tenths):
    """Cước lũy tiến (đồng): mỗi bậc tính phần quãng đường nằm trong bậc đó nhân đơn giá của bậc."""
    # Cận trên của từng bậc: các ngưỡng, bậc cuối không giới hạn (dùng chính quãng đường)
    highs = LIMITS + [tenths]
    total = 0
    low = 0
    for rate, high in zip(RATES[car], highs):
        # Phần quãng đường nằm trong bậc (0 nếu chuyến chưa tới bậc này); chia 10 vì đơn vị là 0,1 km
        portion = max(0, min(tenths, high) - low)
        total += portion * rate // 10
        low = high
    return total


def many_trips(car, text):
    """Đọc "12.5; 0.8; 31" (bỏ phần rỗng); trả list (quãng đường, bậc, cước). Sai một chuyến thì báo "Chuyến thứ <k>: <lỗi>"."""
    rows = []
    for part in text.split(";"):
        part = part.strip()
        if part == "":
            continue  # bỏ phần rỗng, số thứ tự chuyến chỉ đếm các phần có nội dung
        try:
            tenths = parse_km(part)
        except ValueError as error:
            raise ValueError("Chuyến thứ %d: %s" % (len(rows) + 1, error))
        rows.append((tenths, tier_of(tenths), fare(car, tenths)))
    if not rows:
        raise ValueError("Chưa nhập chuyến nào")
    return rows
