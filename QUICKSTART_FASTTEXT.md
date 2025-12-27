# Hướng Dẫn Nhanh - Chạy FastText

## ✅ BƯỚC 1: Cài đặt (đã xong)

```bash
pip install fasttext-wheel matplotlib seaborn
```

## 🚀 BƯỚC 2: Train FastText Model

```bash
python main_fasttext.py
```

**Kết quả mong đợi**:
- File `scam_detector_model_fasttext.bin` sẽ được tạo
- Accuracy > 80%
- Interactive test mode để thử nghiệm

## 📡 BƯỚC 3: Chạy API Server

### Option A: Chỉ FastText
```bash
python api_server_fasttext.py
```
→ Server chạy tại: http://127.0.0.1:5001

### Option B: Chạy song song với TF-IDF

**Terminal 1 - TF-IDF**:
```bash
python api_server.py
```
→ TF-IDF Server: http://127.0.0.1:5000

**Terminal 2 - FastText**:
```bash
python api_server_fasttext.py
```
→ FastText Server: http://127.0.0.1:5001

## 📊 BƯỚC 4: So sánh TF-IDF vs FastText

```bash
python model_comparison.py
```

**Output**:
- Console: Bảng so sánh metrics
- `comparison_results.json`: Kết quả chi tiết
- `model_comparison_charts.png`: Visualization

## 🧪 Test với cURL

### Test FastText (Port 5001)
```bash
curl -X POST http://localhost:5001/predict -H "Content-Type: application/json" -d "{\"message\":\"Tuyển dụngggg lươngggg caoooo\"}"
```

### Test TF-IDF (Port 5000)
```bash
curl -X POST http://localhost:5000/predict -H "Content-Type: application/json" -d "{\"message\":\"Tuyển dụngggg lươngggg caoooo\"}"
```

## 🎯 Edge Cases để test

### Teencode
- "Tuyển dụngggg lươngggg caoooooo"
- "Việc nhẹẹẹẹ lươngggg khủngggg"

### Typos
- "tuyen dung luong cao"
- "viec lam tai nha"

### Mixed
- "Tuyeeeen dụng thu nhậppp 20 triệuuuu"

## 📈 Kỳ vọng kết quả

**FastText sẽ tốt hơn TF-IDF ở**:
- ✅ Xử lý teencode (tuyểnnnnn → tuyển)
- ✅ Xử lý typos (tuyen → tuyển)
- ✅ Hiểu ngữ nghĩa (lương ≈ thu nhập)
- ✅ Từ chưa gặp (OOV)

**TF-IDF vẫn tốt ở**:
- ✅ Tốc độ nhanh
- ✅ Model nhỏ gọn
- ✅ Đơn giản, dễ deploy

## ⚠️ Lưu ý quan trọng

1. **FastText cần Visual C++**: Đã giải quyết bằng cách dùng `fasttext-wheel`
2. **Model size**: FastText (~50-300MB) > TF-IDF (~200KB)
3. **Training time**: FastText chậm hơn TF-IDF nhưng vẫn acceptable
4. **Ports**: TF-IDF (5000), FastText (5001) - Tránh conflict

---

**📖 Xem thêm**: Đọc `README_FASTTEXT.md` để biết chi tiết
