"""Tra số hiệu bưu gửi EMS của Bưu điện Việt Nam (VNPost): list xếp sẵn + tìm kiếm nhị phân và set; đo thời gian, bộ nhớ."""
from bisect import bisect_left
import random
import sys
import timeit


def make_codes():
    """Có sẵn. Dữ liệu mẫu: các số hiệu đang lưu kho, đã xếp tăng dần."""
    return ["EE100200301VN", "EE100200315VN", "EE100200342VN", "EE100200388VN", "EE100200410VN",
            "EE100200457VN", "EE100200493VN", "EE100200520VN"]


def check_code(text):
    """Số hiệu dạng EE + 9 chữ số + VN (không phân biệt hoa thường); trả chuỗi viết hoa."""
    code = text.strip().upper()
    if (
        len(code) != 13
        or not code.startswith("EE")
        or not code.endswith("VN")
        or not (code[2:11].isascii() and code[2:11].isdigit())
    ):
        raise ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")
    return code


class Tracker:
    """Kho bưu gửi: codes là list luôn xếp tăng dần, code_set là set cùng nội dung (hai cấu trúc luôn khớp)."""

    def __init__(self, codes=()):
        self.codes = sorted(codes)
        self.code_set = set(self.codes)

    def has_list(self, code):
        """Có số hiệu trong list không: tìm vị trí bằng bisect rồi so một phần tử; không dùng in trên list."""
        i = bisect_left(self.codes, code)
        return i < len(self.codes) and self.codes[i] == code

    def has_set(self, code):
        """Có số hiệu trong set không."""
        return code in self.code_set

    def add(self, text):
        """Nhận bưu gửi vào kho; trả (số hiệu, vị trí trong list)."""
        code = check_code(text)
        i = bisect_left(self.codes, code)
        if i < len(self.codes) and self.codes[i] == code:
            raise ValueError(f"Số hiệu đã có: {code}")
        self.codes.insert(i, code)
        self.code_set.add(code)
        return code, i

    def deliver(self, text):
        """Phát xong: bỏ số hiệu khỏi cả list và set; trả số hiệu."""
        code = check_code(text)
        i = bisect_left(self.codes, code)
        if i >= len(self.codes) or self.codes[i] != code:
            raise ValueError(f"Không có số hiệu: {code}")
        del self.codes[i]
        self.code_set.remove(code)
        return code

    def batch(self, text):
        """Kiểm tra nhiều số hiệu (cách nhau bởi khoảng trắng hoặc dấu phẩy); trả (list có, list không có) theo thứ tự nhập."""
        parts = text.replace(",", " ").split()
        if not parts:
            raise ValueError("Chưa nhập số hiệu nào")
        # Kiểm tra toàn bộ mã hợp lệ trước khi tra để một mã sai làm cả lượt báo lỗi
        checked = [check_code(part) for part in parts]
        found = []
        missing = []
        for code in checked:
            if self.has_list(code):
                found.append(code)
            else:
                missing.append(code)
        return found, missing


def benchmark(sizes=(100000, 200000, 400000), queries=20000):
    """Mỗi n một dòng (n, ms list nhị phân, ms set, KB list, KB set) cho cùng queries số hiệu ngẫu nhiên; hạt giống 20."""
    rng = random.Random(20)
    rows = []
    half = queries // 2
    for n in sizes:
        tracker = Tracker("EE%09dVN" % k for k in rng.sample(range(10 ** 9), n))
        existing = rng.choices(tracker.codes, k=half)
        random_codes = ["EE%09dVN" % rng.randrange(10 ** 9) for _ in range(queries - half)]
        sample = existing + random_codes
        rng.shuffle(sample)
        list_ms = timeit.timeit(lambda: [tracker.has_list(q) for q in sample], number=1) * 1000
        set_ms = timeit.timeit(lambda: [tracker.has_set(q) for q in sample], number=1) * 1000
        list_kb = round(sys.getsizeof(tracker.codes) / 1024)
        set_kb = round(sys.getsizeof(tracker.code_set) / 1024)
        rows.append((n, round(list_ms, 1), round(set_ms, 1), list_kb, set_kb))
    return rows
