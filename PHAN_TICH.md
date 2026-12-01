# Phân tích và thiết kế: đối soát đơn hàng

## 1. Input / Output

**Quy ước:** `ours`, `carrier` là `list[str]` — mỗi phần tử là một mã đơn thô (có
thể thừa khoảng trắng, viết thường do nhân viên bưu cục nhập tay). Hàm **không
được sửa** hai list này vì chúng còn dùng để lưu trữ.

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `same_orders_v1(ours, carrier)` | 2 × `list[str]` | `bool`: `True` nếu hai list có cùng các mã sau chuẩn hoá, mỗi mã cùng số lần, không kể thứ tự; ngược lại `False` | Bẫy 1 (khác thứ tự/cách viết) → `True`; Bẫy 2 (cùng mã, khác số lần) → `False`; Bẫy 3 (khác số đơn) → `False`; Bẫy 4 (rỗng/rỗng) → `True` |
| `same_orders_v2(ours, carrier)` | 2 × `list[str]` | `bool`, **trùng kết quả với `v1`** với mọi dữ liệu | như trên |
| `reconcile_message(ours, carrier)` | 2 × `list[str]` | `str`: đúng 1 trong 4 thông báo ở bảng dưới | Bẫy 1 → `"Khớp 5 đơn."`; Bẫy 2 → `"Lệch: có mã đơn không khớp."`; Bẫy 3 → `"Lệch: số đơn khác nhau (5 và 4)."`; Bẫy 4 → `"Chưa có đơn để đối soát."`; Bẫy 5 → 50.000 đơn vẫn trả lời < 3 giây |

**Lưu ý về kiểu trả về:** `kiem_tra.py` kiểm bằng `f(...) is True`, nên hai hàm
đối soát phải trả về **đúng kiểu `bool`** (`True`/`False`), không trả `1`/`0`
hay giá trị truthy khác.

**Bốn thông báo và thứ tự ưu tiên** (đề nêu 3 thông báo ở mục 2.2, thông báo
thứ 4 nằm ở bẫy 4; thứ tự xét suy ra từ `kiem_tra.py` và câu "kiểm tra số đơn
trước" ở bẫy 3):

| Thứ tự | Điều kiện | Thông báo |
|---|---|---|
| 1 | `ours` rỗng **và** `carrier` rỗng | `Chưa có đơn để đối soát.` |
| 2 | `len(ours) != len(carrier)` | `Lệch: số đơn khác nhau (<len ours> và <len carrier>).` |
| 3 | hai list khớp | `Khớp <len ours> đơn.` |
| 4 | còn lại (cùng số đơn nhưng lệch mã) | `Lệch: có mã đơn không khớp.` |

Ca rỗng phải xét **đầu tiên**; nếu để lọt xuống nhánh "khớp" sẽ ra
`"Khớp 0 đơn."` (sai đề). Ca lệch số đơn phải xét **trước** ca lệch mã, vì đề
yêu cầu ghi rõ số đơn của hai bên.

Ghi chú: **"số đơn" = số phần tử** của list (số lượt giao được tính phí), không
phải số mã phân biệt.

---

## 2. Giải pháp 1 — Sao chép, chuẩn hoá, sắp xếp rồi so từng cặp

Ý tưởng:
Hai list là multiset bằng nhau khi và chỉ khi sau khi sắp xếp chúng trùng khít
từng vị trí. Nên ta duyệt từng list, chuẩn hoá từng mã rồi nối vào một list
**mới** (`ours_copy`, `carrier_copy`) — nhờ vậy list gốc không bị đụng tới. Sau
đó gọi `.sort()` trên hai bản sao và so bằng `==`. Vì đã sắp xếp, các mã trùng
nhau nằm cạnh nhau nên "mỗi mã cùng số lần" được kiểm tra tự động.

Minh họa trên ví dụ ở mục 1:

```
ours    = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]
carrier = ["DH9003", " dh9001", "DH9005", "DH9002", "DH9004 "]

Bước 1: ours_copy = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]
Bước 2: carrier_copy = ["DH9003", "DH9001", "DH9005", "DH9002", "DH9004"]
        (" dh9001" -> "DH9001", "DH9004 " -> "DH9004")
Bước 3: sort(ours_copy)    = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]
        sort(carrier_copy) = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]
Bước 4: hai list bằng nhau từng vị trí -> True
```

Mã giả:

```
HÀM same_orders_v1(ours, carrier):
    ours_copy    ← []                       # list MỚI, không đụng list gốc
    carrier_copy ← []

    VỚI MỖI m TRONG ours:
        ours_copy.thêm( chuẩn_hoá(m) )
    VỚI MỖI m TRONG carrier:
        carrier_copy.thêm( chuẩn_hoá(m) )

    ours_copy.sắp_xếp()
    carrier_copy.sắp_xếp()

    TRẢ VỀ (ours_copy == carrier_copy)
```

Độ phức tạp: thời gian `O(n log n)` (hai lần `sort` chi phối); bộ nhớ phụ `O(n)`
(hai list bản sao).

Vì sao không phá dữ liệu: mọi thao tác ghi đều thực hiện trên `ours_copy` /
`carrier_copy`. `ours` và `carrier` chỉ được **đọc**.

---

## 3. Giải pháp 2 — Đếm số lần xuất hiện của từng mã ở hai bên

Ý tưởng:
Vẫn tạo hai bản sao đã chuẩn hoá như giải pháp 1, nhưng **không sắp xếp**. Thay
vào đó, với mỗi mã trong `ours_copy`, đếm xem nó xuất hiện bao nhiêu lần trong
`ours_copy` và bao nhiêu lần trong `carrier_copy`; chỉ cần một mã lệch số lần
là kết luận `False`. Vì hai bản sao đã chuẩn hoá sẵn nên vòng đếm chỉ cần so
chuỗi trực tiếp, không gọi lại `normalize_code`.

Minh họa trên ví dụ ở mục 1:

```
ours_copy    = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]
carrier_copy = ["DH9003", "DH9001", "DH9005", "DH9002", "DH9004"]

mã "DH9001": đếm trong ours_copy = 1, trong carrier_copy = 1 -> bằng
mã "DH9002": 1 và 1 -> bằng
mã "DH9003": 1 và 1 -> bằng
mã "DH9004": 1 và 1 -> bằng
mã "DH9005": 1 và 1 -> bằng
Hết vòng lặp, không mã nào lệch -> True
```

Mã giả:

```
HÀM same_orders_v2(ours, carrier):
    NẾU len(ours) != len(carrier):          # bẫy 3: chặn sớm
        TRẢ VỀ False

    ours_copy, carrier_copy ← hai bản sao đã chuẩn hoá (như giải pháp 1)

    VỚI MỖI code TRONG ours_copy:
        count_ours    ← số phần tử của ours_copy    bằng code
        count_carrier ← số phần tử của carrier_copy bằng code

        NẾU count_carrier != count_ours:
            TRẢ VỀ False                    # bẫy 2: so SỐ LẦN

    TRẢ VỀ True
```

**Vì sao phải kiểm tra độ dài trước:** vòng lặp chỉ duyệt các mã **có trong
`ours`**. Nếu `carrier` dài hơn và chứa một mã lạ (ví dụ `ours = ["DH1"]`,
`carrier = ["DH1", "DH2"]`), thì mã `DH1` đếm ra 1 = 1, vòng lặp kết thúc mà
không ai xét `DH2` → trả `True` sai. Kiểm tra `len` trước vừa xử lý bẫy 3 vừa
chặn luôn trường hợp này.

Độ phức tạp: thời gian `O(n²)` (mỗi trong n mã lại quét cả hai list); bộ nhớ phụ
`O(n)` (hai bản sao đã chuẩn hoá). Đây là giải pháp **đúng về logic nhưng chậm**
— đúng tinh thần bẫy 2: cách "mỗi mã bên này có ở bên kia" thì sai, còn "đếm số
lần" thì đúng, nhưng đếm bằng cách quét lại list thì tốn `O(n²)`.

---

## 4. Đo thời gian bằng `timeit`

Cách đo: hai list `n` đơn **khớp nhau nhưng ngược thứ tự** (trường hợp xấu nhất,
buộc phải xử lý hết cả hai list). Mỗi số là **min của 3 lần chạy**, mỗi lần
`number=1`.

| n | Giải pháp 1 (giây) | Giải pháp 2 (giây) |
|---|---|---|
| 1.000 | 0,00018 | 0,01802 |
| 2.000 | 0,00023 | 0,07232 |
| 4.000 | 0,00046 | 0,29230 |

Phiên bản Python và máy đo: **Python 3.15.2**, Windows 11, CPU Intel64 Family 6
Model 186 Stepping 2 (GenuineIntel), RAM 16 GB, SSD.

Đọc bảng số:

- Giải pháp 1: n tăng gấp đôi → thời gian tăng ~1,3–2,0 lần ⇒ khớp `O(n log n)`.
- Giải pháp 2: n tăng gấp đôi → thời gian tăng **~4 lần** (0,018 → 0,072 → 0,292)
  ⇒ đúng dấu hiệu `O(n²)`.
- Ở n = 4.000, giải pháp 2 chậm hơn giải pháp 1 khoảng **635 lần**.
- Ngoại suy tới 50.000 đơn (gấp 12,5 lần n = 4.000): giải pháp 2 cần khoảng
  `0,2923 × 12,5² ≈ 45,7 giây` ⇒ **vượt mốc 3 giây**; giải pháp 1 cần khoảng
  `0,00046 × 12,5 × 1,3 ≈ 0,008 giây`.

---

## 5. So sánh

| Tiêu chí | Giải pháp 1 (sắp xếp) | Giải pháp 2 (đếm) |
|---|---|---|
| Thời gian (Big-O) | `O(n log n)` — hai lần `sort` chi phối, phần so chỉ `O(n)` | `O(n²)` — mỗi trong n mã lại quét cả hai list |
| Bộ nhớ phụ (Big-O) | `O(n)` — hai list bản sao đã chuẩn hoá | `O(n)` — cũng hai list bản sao, cộng vài biến đếm |
| Kết quả đo | 0,00046 s ở n = 4.000; tăng ~tuyến tính | 0,29230 s ở n = 4.000; tăng ~bậc hai, chậm hơn ~635 lần |
| Dễ đọc, dễ bảo trì | Ngắn, ý tưởng "sắp xếp rồi so" dễ thấy đúng; không có vòng lặp lồng | Có vòng lặp lồng, dài hơn; phải nhớ kiểm tra độ dài trước, nếu quên là sai |
| Phù hợp với bối cảnh | **Phù hợp**: 50.000 đơn xong trong ~0,01 s, dư sức dưới 3 s | **Không phù hợp**: 50.000 đơn mất ~46 s, vượt mốc 3 s hơn 15 lần |

Giải pháp được chọn và lý do:

Chọn **giải pháp 1** cho `reconcile_message`.

Lý do dựa trên bảng so sánh:

1. **Ràng buộc cứng của bài là thời gian.** Bối cảnh là chốt sổ trước 23 giờ với
   50.000 đơn mỗi bên và hạn 3 giây. Giải pháp 1 mất ~0,01 s (dư ~300 lần),
   giải pháp 2 mất ~46 s (vượt ~15 lần). Đây là tiêu chí quyết định.
2. **Bộ nhớ phụ hai bên như nhau (`O(n)`)** nên không phải lý do để chọn giải
   pháp 2; trong khi đó chênh lệch thời gian là ~635 lần ở n = 4.000 và còn
   tăng tiếp khi n lớn hơn.
3. **Dễ đọc và ít rủi ro bảo trì hơn.** Giải pháp 1 chỉ cần chứng minh "hai
   multiset bằng nhau ⇔ sắp xếp xong trùng khít". Giải pháp 2 còn phụ thuộc
   vào một điều kiện ngầm (phải kiểm tra độ dài trước), dễ làm hỏng khi sửa code
   về sau.
4. **Giải pháp 2 vẫn được giữ lại** trong code với vai trò đối chứng: nó diễn
   đạt trực tiếp yêu cầu của bẫy 2 ("so số lần"), và `kiem_tra.py` dùng nó để
   kiểm chéo rằng hai cách làm cho cùng kết quả.

---

## 6. Chạy tay

Chạy tay trên hai list của **bẫy 2**:

```
ours    = ["DH9001", "DH9001", "DH9002"]
carrier = ["DH9001", "DH9002", "DH9002"]
```

| Bước | Giải pháp 1 (sắp xếp) | Giải pháp 2 (đếm) |
|---|---|---|
| 1 | Duyệt `ours`, chuẩn hoá → `ours_copy = ["DH9001", "DH9001", "DH9002"]` | Duyệt `ours`, chuẩn hoá → `ours_copy = ["DH9001", "DH9001", "DH9002"]` |
| 2 | Duyệt `carrier`, chuẩn hoá → `carrier_copy = ["DH9001", "DH9002", "DH9002"]` | Duyệt `carrier`, chuẩn hoá → `carrier_copy = ["DH9001", "DH9002", "DH9002"]` |
| 3 | `len(ours) = 3`, `len(carrier) = 3` → bằng nhau, không thoát sớm | `len(ours) = 3`, `len(carrier) = 3` → bằng nhau, không thoát sớm |
| 4 | `ours_copy.sort()` → `["DH9001", "DH9001", "DH9002"]` | Lấy `code = "DH9001"` (phần tử đầu của `ours_copy`) |
| 5 | `carrier_copy.sort()` → `["DH9001", "DH9002", "DH9002"]` | Đếm trong `ours_copy`: 2 lần → `count_ours = 2` |
| 6 | So vị trí 0: `DH9001 == DH9001` → bằng | Đếm trong `carrier_copy`: 1 lần → `count_carrier = 1` |
| 7 | So vị trí 1: `DH9001 != DH9002` → lệch | `count_carrier != count_ours` (1 ≠ 2) → lệch |
| 8 | **Trả về `False`** | **Trả về `False`** |

Cả hai giải pháp đều dừng ở bước 7–8, **không đi hết vòng lặp**. Đây chính là
chỗ cách làm sai "mỗi mã bên này đều có ở bên kia" sẽ kết luận nhầm thành `True`
(vì `DH9001` và `DH9002` đều có mặt ở cả hai bên, chỉ khác số lần).
