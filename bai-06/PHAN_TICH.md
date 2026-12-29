# Phân tích và thiết kế: tra bưu gửi VNPost

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem bưu gửi trong kho | Chọn `"1"` (`str`) | Mỗi dòng `<vị trí>. <số hiệu>`, bắt đầu từ 0 | Kho rỗng: `Kho trống.` (Bẫy 2: không lỗi chỉ số khi rỗng) |
| 2. Nhận bưu gửi | Chọn `"2"`, số hiệu (`str`, không phân biệt hoa thường) | `Đã nhận <số hiệu> ở vị trí <i>` | Sai định dạng: `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`. Trùng mã: `Lỗi: Số hiệu đã có: <số hiệu>`. Bẫy 2: chèn đúng vị trí `0` hoặc `len(codes)`. Bẫy 3: `codes` và `code_set` không đổi khi lỗi |
| 3. Phát xong bưu gửi | Chọn `"3"`, số hiệu (`str`, không phân biệt hoa thường) | `Đã phát <số hiệu>` | Sai định dạng: `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`. Không tồn tại (Bẫy 1: vị trí chèn khác phần tử hoặc bằng `len`): `Lỗi: Không có số hiệu: <số hiệu>`. Bẫy 3: xóa đồng thời cả `codes` và `code_set` |
| 4. Kiểm tra hàng loạt | Chọn `"4"`, chuỗi nhiều số hiệu cách nhau bởi khoảng trắng/dấu phẩy (`str`) | `Có <k>/<n> số hiệu trong kho` và `Không có: <danh sách>` nếu thiếu | Rỗng/chỉ dấu phẩy (Bẫy 4): `Lỗi: Chưa nhập số hiệu nào`. Có ít nhất 1 mã sai (Bẫy 4): `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN` (hủy cả lượt) |
| 5. Đo so sánh list và set | Chọn `"5"` (`str`) | Bảng `n \| list nhị phân (ms) \| set (ms) \| list (KB) \| set (KB)` với `n = 100000, 200000, 400000`, `20000` lần tra (Bẫy 5: tra nhanh bằng `bisect_left`, không dùng `in`/vòng lặp) | Không có bẫy dữ liệu nhập |
| 6. Thoát | Chọn `"6"` (`str`) | `Kho còn <số lượng> bưu gửi. Tạm biệt!` và thoát vòng lặp | Lựa chọn ngoài `1`–`6`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

1. Khởi tạo `tracker = Tracker(make_codes())` gồm `codes` (list luôn tăng dần) và `code_set` (set đồng bộ nội dung).
2. Lặp vô hạn:
   - In menu chính (`show_menu()`), đọc `choice = input(...).strip()`.
   - `choice == "1"`: in lần lượt từng phần tử kèm chỉ số từ 0 (hoặc báo `Kho trống.`).
   - `choice == "2"`: đọc số hiệu, gọi `tracker.add(text)` trong `try/except ValueError`; thành công in vị trí chèn, lỗi in `Lỗi: <thông báo>`.
   - `choice == "3"`: đọc số hiệu, gọi `tracker.deliver(text)` trong `try/except ValueError`; thành công in đã phát, lỗi in `Lỗi: <thông báo>`.
   - `choice == "4"`: đọc chuỗi nhiều số hiệu, gọi `tracker.batch(text)` (dùng `has_list`) trong `try/except ValueError`; in số lượng có/tổng và danh sách thiếu (nếu có).
   - `choice == "5"`: gọi `benchmark()` và in bảng kết quả.
   - `choice == "6"`: in số bưu gửi còn lại trong kho, chào tạm biệt rồi `break`.
   - Khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`

## 3. has_list và deliver: giải thuật, chạy tay

**Giải thuật `has_list(code)`:**
1. Gọi `i = bisect_left(self.codes, code)` để tìm vị trí đầu tiên có thể chèn `code` mà list vẫn giữ thứ tự tăng dần.
2. Trả về `True` khi và chỉ khi `i < len(self.codes)` và `self.codes[i] == code`; ngược lại trả về `False`. (Tránh lỗi `IndexError` khi `i == len` và tránh nhầm vị trí chèn của phần tử không tồn tại.)

**Giải thuật `deliver(text)`:**
1. Chuẩn hóa và kiểm tra định dạng qua `code = check_code(text)` (sai thì ném `ValueError`).
2. Gọi `i = bisect_left(self.codes, code)`.
3. Nếu `i >= len(self.codes)` hoặc `self.codes[i] != code`, ném `ValueError(f"Không có số hiệu: {code}")` (không chạm vào hai cấu trúc).
4. Xóa `del self.codes[i]` và `self.code_set.remove(code)` rồi trả về `code`.

**Chạy tay trên `codes` mẫu (`len = 8`):**
`["EE100200301VN", "EE100200315VN", "EE100200342VN", "EE100200388VN", "EE100200410VN", "EE100200457VN", "EE100200493VN", "EE100200520VN"]`

- **Trường hợp có (`code = "EE100200388VN"`):**
  - `bisect_left`: `(lo=0, hi=8, mid=4, "EE100200410VN" >= target -> hi=4)` → `(lo=0, hi=4, mid=2, "EE100200342VN" < target -> lo=3)` → `(lo=3, hi=4, mid=3, "EE100200388VN" >= target -> hi=3)` → dừng tại `i = 3`.
  - `has_list`: `3 < 8` và `codes[3] == "EE100200388VN"` → `True`.
  - `deliver`: xóa `codes[3]` và `"EE100200388VN"` trong `code_set`, còn 7 phần tử, `codes == sorted(code_set)`.
- **Trường hợp lớn hơn mọi số hiệu (`code = "EE100200999VN"`):**
  - `bisect_left`: `(lo=0, hi=8, mid=4, "EE100200410VN" < target -> lo=5)` → `(lo=5, hi=8, mid=6, "EE100200493VN" < target -> lo=7)` → `(lo=7, hi=8, mid=7, "EE100200520VN" < target -> lo=8)` → dừng tại `i = 8`.
  - `has_list`: `8 < 8` sai ngay (không truy cập `codes[8]`) → `False`.
  - `deliver`: `8 >= 8` đúng → ném `ValueError("Không có số hiệu: EE100200999VN")`, giữ nguyên hai cấu trúc.

## 4. Số đo và Big-O

Phiên bản Python, máy đo: Python 3.10.16, Linux x86_64 (môi trường kiểm thử tự động, `queries = 20000`, `seed = 20`).

| n | list nhị phân (ms) | set (ms) | list (KB) | set (KB) |
|---|---|---|---|---|
| 100000 | 46.1 | 13.3 | 782 | 4096 |
| 200000 | 41.8 | 9.3 | 1586 | 8192 |
| 400000 | 52.2 | 14.1 | 3215 | 16384 |

*(Lưu ý: với `n = 100000` có nhiễu khởi động lần đo đầu nên hơi cao hơn `200000`; xu hướng chung vẫn rõ ràng: `set` tra nhanh hơn khoảng 3–4,5 lần, còn `list` tốn ít bộ nhớ hơn khoảng 5 lần.)*

**Độ phức tạp Big-O (với `n` bưu gửi):**

| Thao tác | `list` xếp sẵn (`codes`) | `set` (`code_set`) |
|---|---|---|
| Tra cứu | $O(\log n)$ | $O(1)$ trung bình ($O(n)$ xấu nhất) |
| Nhận (`add`) | $O(n)$ (tìm $O(\log n)$ + dịch phần tử) | $O(1)$ trung bình |
| Phát xong (`deliver`) | $O(n)$ (tìm $O(\log n)$ + dịch phần tử) | $O(1)$ trung bình |
| Bộ nhớ cấu trúc | Ít (~8 byte/phần tử trên hệ 64-bit) | Cao gấp ~5 lần `list` do bảng băm dự phòng ô trống |

## 5. Chọn list hay set

- **Khi nào nên chọn `list` xếp sẵn dù tra chậm hơn `set`:**
  - Cần in/xuất danh sách bưu gửi theo thứ tự tăng dần mà không phải sắp xếp lại ($O(n)$ thay vì $O(n \log n)$).
  - Cần tra theo khoảng, tìm số hiệu kế tiếp/trước đó (`bisect_left`/`bisect_right`).
  - Hệ thống hạn chế bộ nhớ RAM và số lượng ghi/xóa ít.
- **Đề xuất cho bưu cục VNPost:**
  - Nếu nghiệp vụ chính chỉ là quét kiểm tra tồn kho, nhận và phát xong liên tục với tần suất cao (kho tổng hàng trăm nghìn bưu gửi), **nên chọn `set`** để đạt thời gian $O(1)$ cho cả tra, thêm và xóa (mức RAM tăng thêm từ ~3 MB lên ~16 MB ở 400.000 mã hoàn toàn chấp nhận được trên máy tính hiện nay).
  - Nếu bưu cục vừa cần tra cực nhanh vừa bắt buộc thường xuyên in danh sách theo thứ tự hoặc tra theo dải mã (ví dụ đối soát cuối ca), có thể giữ cả hai cấu trúc song song hoặc lưu chính bằng `set` rồi chỉ sắp xếp khi cần xuất báo cáo.
