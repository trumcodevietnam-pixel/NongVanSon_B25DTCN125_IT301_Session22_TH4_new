# Phân tích và thiết kế: cước taxi Vinasun

## 1. Input / Output

Quy ước: dữ liệu gõ vào là `str`. Quãng đường được đọc bằng chuỗi và lưu thành **số nguyên theo đơn vị 0,1 km** (`12.5` -> `125`). Chương trình bắt đầu với xe 4 chỗ. Lỗi dữ liệu được bắt trong `main` và in ra dạng `Lỗi: <thông báo>`, chương trình không dừng và loại xe đang chọn không đổi.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem bảng cước | không có | `Bậc 1 (đến 1.0 km): 12.000đ/km`, ..., `Bậc 4 (trên 30.0 km): 11.000đ/km` của loại xe đang chọn | Không có bẫy |
| 2. Chọn loại xe | loại xe `4` hoặc `7` (str, bỏ khoảng trắng hai đầu) | `Đang tính cho xe 7 chỗ`; tiêu đề menu đổi theo loại xe | Nhập khác `4`, `7`: `Lỗi: Loại xe phải là 4 hoặc 7`, loại xe cũ được giữ nguyên |
| 3. Tính cước một chuyến | quãng đường (str) | `12.5 km \| bậc 3 \| 188.200đ` | Bẫy 1, đúng ngưỡng: 10 km vào bậc 2 (`10.0 km \| bậc 2 \| 154.200đ`), 10.1 km mới sang bậc 3 (`155.560đ`). Bẫy 2: `0`, `1000`, `12.55`, `1,5`, `5.`, chữ: `Lỗi: Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân`. Bẫy 3: mỗi bậc chỉ tính phần quãng đường nằm trong bậc |
| 4. Tính cước nhiều chuyến | các quãng đường cách nhau `;` (str) | Từng chuyến `12.5 km \| bậc 3 \| 188.200đ`, rồi `Tổng 3 chuyến: 635.000đ` | Phần rỗng bị bỏ (`12.5; ;31`). Bẫy 4, một chuyến sai: `Lỗi: Chuyến thứ 2: Quãng đường phải từ ...` (số thứ tự đếm các chuyến có nội dung), không in chuyến nào và không in tổng. Không có chuyến nào: `Lỗi: Chưa nhập chuyến nào` |
| 5. Thoát | không có | `Tạm biệt!` | Menu nhập khác 1 đến 5: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

Bẫy 5 (đối soát cuối ngày): 100.000 chuyến xong trong 2 giây (đo được khoảng 0,3 giây trên máy soạn bài); `tier_of` chỉ có một câu lệnh `return bisect_left(...)`, không `if`, `for`, `while`.

## 2. Luồng chương trình và menu phụ

```plaintext
main():
    car = "4"                                   # bắt đầu với xe 4 chỗ
    lặp mãi:
        in menu (tiêu đề ghi loại xe đang chọn); đọc choice
        thử:
            "1": in bảng cước của car
            "2": menu phụ: in "Chọn loại xe: 4 hoặc 7"; đọc loại xe
                 car = check_car(...)           # sai thì báo lỗi và car giữ nguyên
                 in "Đang tính cho <xe 4 chỗ | xe 7 chỗ>"
            "3": tenths = parse_km(đọc quãng đường)
                 in "<km> | bậc <tier_of + 1> | <money(fare)>"
            "4": rows = many_trips(car, đọc danh sách)   # sai một chuyến thì báo lỗi, chưa in gì
                 in từng chuyến, rồi "Tổng <n> chuyến: <tổng cước>"
            "5": in "Tạm biệt!", thoát vòng lặp
            khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
        bắt ValueError: in "Lỗi: <thông báo>"        # chương trình không dừng
        bắt EOFError: thoát vòng lặp

parse_km(text):    tách chuỗi bằng dấu "."; phần nguyên toàn chữ số; phần thập phân (nếu có) đúng 1 chữ số;
                   tenths = nguyên × 10 + thập phân; phải từ 1 đến 9999, sai thì báo lỗi
tier_of(tenths):   bisect_left(LIMITS, tenths)
fare(car, tenths): với mỗi bậc: phần = max(0, min(tenths, cận trên) - cận dưới); cộng phần × đơn giá // 10
many_trips:        tách bằng ";", bỏ phần rỗng, mỗi phần parse_km (lỗi thì gắn "Chuyến thứ k: "),
                   trả list (tenths, bậc, cước); không có chuyến nào thì báo "Chưa nhập chuyến nào"
```

Các hàm nghiệp vụ không gọi `input()`, `print()`.

## 3. bisect_left hay bisect_right: bảng bậc

Quy tắc "đến": ngưỡng thuộc **bậc dưới** ("đến 10 km" gồm đúng 10 km). Bậc tính từ 1 ở bảng dưới (kết quả của hàm là bậc từ 0, cộng 1 để hiển thị). `LIMITS = [10, 100, 300]` theo đơn vị 0,1 km.

| Quãng đường | Đơn vị 0,1 km | `bisect_left` (bậc) | `bisect_right` (bậc) | Đúng theo quy tắc "đến" |
|---|---|---|---|---|
| 1 km | 10 | 1 | 2 | 1 (đúng ngưỡng, bậc dưới) |
| 1.1 km | 11 | 2 | 2 | 2 |
| 10 km | 100 | 2 | 3 | 2 |
| 10.1 km | 101 | 3 | 3 | 3 |
| 30 km | 300 | 3 | 4 | 3 |
| 30.1 km | 301 | 4 | 4 | 4 |

`bisect_left(LIMITS, x)` trả vị trí đầu tiên mà chèn `x` vào mà list vẫn tăng, tức là số phần tử **nhỏ hơn hẳn** `x`; khi `x` bằng đúng một ngưỡng thì ngưỡng đó không bị đếm, nên `x` thuộc bậc dưới. Đây là cách chọn đúng. `bisect_right` đếm cả phần tử bằng `x`, nên các chuyến đúng 1 km, 10 km, 30 km bị đẩy sang bậc trên, chính là lỗi của phần mềm cũ (chuyến đúng 10 km tính sang bậc 3) dưới dạng khác.

## 4. Cước lũy tiến: giải thuật, chạy tay 12.5 km

**Giải thuật** (`fare(car, tenths)`):

1. Cận trên của các bậc là các ngưỡng `10, 100, 300`; bậc cuối không giới hạn nên lấy cận trên là chính quãng đường.
2. `total = 0`, `low = 0` (cận dưới của bậc đầu).
3. Với từng bậc theo thứ tự (đơn giá `rate`, cận trên `high`): phần quãng đường nằm trong bậc là `max(0, min(tenths, high) - low)`. Bằng 0 nếu chuyến chưa tới bậc này.
4. Cộng `phần × rate // 10` vào `total` (chia 10 vì phần tính theo 0,1 km còn đơn giá theo đồng/km).
5. Đặt `low = high`, sang bậc kế tiếp; trả `total` khi hết bậc.

**Chạy tay chuyến 12.5 km** (`tenths = 125`, xe 4 chỗ, đơn giá 12000, 15800, 13600, 11000):

| Bậc | Cận dưới | Cận trên | Phần trong bậc `min(125, cận trên) - cận dưới` | Cước bậc (phần × đơn giá // 10) |
|---|---|---|---|---|
| 1 | 0 | 10 | 10 | 10 × 12000 // 10 = 12.000 |
| 2 | 10 | 100 | 90 | 90 × 15800 // 10 = 142.200 |
| 3 | 100 | 300 | 25 | 25 × 13600 // 10 = 34.000 |
| 4 | 300 | (125) | `max(0, 125 - 300)` = 0 | 0 |

Tổng: 12.000 + 142.200 + 34.000 = **188.200đ**, đúng với đề (1 km bậc 1, 9 km bậc 2, 2,5 km bậc 3). Bậc của chuyến là `bisect_left(LIMITS, 125) + 1 = 3`.

**Vì sao lưu theo 0,1 km thay vì số thực:** số thực nhị phân không biểu diễn chính xác 0,1; phép tính trên số thực cho kết quả như `0.1 * 3 = 0.30000000000000004`, và cộng dồn mười lần 0,1 bằng vòng lặp (`t += 0.1`) ra `0.9999999999999999` chứ không phải `1.0`. Với quãng đường tính hoặc cộng bằng số thực, một chuyến đúng ngưỡng 1 km, 10 km, 30 km có thể bị lệch một chút nên so với ngưỡng sai bậc, đúng loại lỗi "đúng 10 km bị tính sang bậc 3". Số nguyên đơn vị 0,1 km thì chính xác tuyệt đối, so với ngưỡng bằng `bisect` không bao giờ lệch, và phép chia `// 10` chỉ nằm ở bước tính tiền. Việc đọc quãng đường cũng làm bằng chuỗi (tách phần nguyên và đúng một chữ số thập phân), nên `12.55`, `5.`, `1,5` bị từ chối rõ ràng.

## 5. Thêm bậc mới; Big-O

**Khi thêm một bậc mới vào bảng cước:** chỉ sửa **dữ liệu**: thêm một ngưỡng vào `LIMITS` và thêm một đơn giá vào list của từng loại xe trong `RATES` (số đơn giá luôn nhiều hơn số ngưỡng một phần tử). `tier_of` (`bisect_left` trên `LIMITS`), `fare` (vòng lặp theo `RATES` và `LIMITS`), `show_table` và menu giữ nguyên, vì chúng đọc bảng chứ không chứa số. Với chuỗi `if … elif` phải thêm một nhánh mới, sửa điều kiện của nhánh liền kề, sửa cả công thức cước từng bậc ở nhiều chỗ, và rất dễ sai ở ngưỡng (`<` thay vì `<=`).

**Big-O** (k là số bậc, n là số chuyến):

| Hàm | Big-O | Lý do |
|---|---|---|
| `tier_of` | O(log k) | `bisect_left` tìm nhị phân trên list ngưỡng đã xếp: mỗi bước loại một nửa (với 3 ngưỡng chỉ cần tối đa 2 phép so sánh). Chuỗi `if … elif` là O(k) |
| `fare` | O(k) | Duyệt một lần qua k bậc, mỗi bậc O(1). Với k = 4 là hằng số, không phụ thuộc quãng đường (cước một chuyến tính trong thời gian cố định) |
| `many_trips` | O(n) khi k cố định | Mỗi chuyến gồm đọc chuỗi, `tier_of` và `fare` đều O(1) với k cố định, nên 100.000 chuyến chạy trong khoảng 0,3 giây |
