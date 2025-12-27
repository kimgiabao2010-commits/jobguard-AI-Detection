# FastText Implementation - Hướng Dẫn Sử Dụng

## 📌 Giới thiệu

FastText là công nghệ machine learning từ Facebook, đặc biệt phù hợp với tiếng Việt và xử lý:
- ✅ **Teencode**: "tuyểnnnnn", "lươngggggg"
- ✅ **Typos**: "tuyen dung", "luong cao"
- ✅ **Từ chưa gặp (OOV)**: Hiểu được từ mới nhờ character n-grams
- ✅ **Ngữ nghĩa**: Biết "lương" ≈ "thu nhập"

## 🚀 Cài đặt

### 1. Cài đặt dependencies

```bash
pip install -r requirements.txt
```

Hoặc cài riêng FastText:

```bash
pip install fasttext
```

### 2. Cấu trúc thư mục

```
d:\vscode\
├── do an.csv                          # Dữ liệu training
├── main_fasttext.py                   # Script training FastText
├── api_server_fasttext.py             # API server (port 5001)
├── model_comparison.py                # So sánh TF-IDF vs FastText
├── test_cases_fasttext.py             # Test cases đặc biệt
├── scam_detector_model_fasttext.bin   # Model (sau khi train)
└── fasttext_vocabulary_stats.joblib   # Thống kê từ vựng
```

## 📖 Hướng dẫn sử dụng

### 1. Train FastText Model

```bash
python main_fasttext.py
```

**Quá trình**:
1. Load dữ liệu từ `do an.csv`
2. Preprocessing text
3. Train FastText với character n-grams (3-6)
4. Đánh giá performance
5. Lưu model vào `scam_detector_model_fasttext.bin`
6. Interactive testing mode

**Output**:
- `scam_detector_model_fasttext.bin` - FastText model
- `fasttext_vocabulary_stats.joblib` - Thống kê từ vựng
- `fasttext_train.txt` - Training data (FastText format)
- `fasttext_test.txt` - Test data (FastText format)

### 2. Chạy API Server

#### Option A: Chỉ chạy FastText

```bash
python api_server_fasttext.py
```

Server sẽ chạy tại: `http://127.0.0.1:5001`

#### Option B: Chạy song song với TF-IDF

**Terminal 1** (TF-IDF):
```bash
python api_server.py
```

**Terminal 2** (FastText):
```bash
python api_server_fasttext.py
```

### 3. Test API

```bash
# Test FastText API
curl -X POST http://localhost:5001/predict ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"Tuyển dụngggg lươngggg caoooo\"}"

# Test TF-IDF API (so sánh)
curl -X POST http://localhost:5000/predict ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"Tuyển dụngggg lươngggg caoooo\"}"
```

### 4. So sánh TF-IDF vs FastText

```bash
python model_comparison.py
```

**Kết quả**:
- Console report với metrics comparison
- `comparison_results.json` - Kết quả chi tiết
- `model_comparison_charts.png` - Visualization

### 5. Xem test cases

```bash
python test_cases_fasttext.py
```

Hiển thị tất cả test cases cho teencode, typos, slang, semantic variations.

## 📊 API Response Format

### Request
```json
{
  "message": "Tuyển dụng lương cao không cần kinh nghiệm"
}
```

### Response (FastText)
```json
{
  "prediction": "Scam",
  "probability": 0.15,
  "confidence": 0.85,
  "model": "FastText"
}
```

- `prediction`: Nhãn dự đoán (Scam/Legit)
- `probability`: Trust score (xác suất Legit, 0-1)
- `confidence`: Độ tin cậy của prediction chính
- `model`: Model được sử dụng

## 🔧 Tùy chỉnh FastText

Trong `main_fasttext.py`, bạn có thể điều chỉnh:

```python
model = fasttext.train_supervised(
    input=FASTTEXT_TRAIN_FILE,
    dim=100,              # Kích thước embedding (tăng nếu data lớn)
    lr=0.1,               # Learning rate
    epoch=25,             # Số epoch (tăng nếu accuracy chưa cao)
    wordNgrams=2,         # Word n-grams
    minn=3,               # Min character n-gram
    maxn=6,               # Max character n-gram
)
```

## 🎯 So sánh TF-IDF vs FastText

| **Feature** | **TF-IDF** | **FastText** |
|-------------|------------|--------------|
| Xử lý Teencode | ❌ Không | ✅ Có (character n-grams) |
| Xử lý Typos | ❌ Không | ✅ Có |
| Hiểu ngữ nghĩa | ❌ Không | ✅ Có (embeddings) |
| Xử lý OOV | ❌ Không | ✅ Có |
| Model size | ~200KB | ~50-300MB |
| Speed | Rất nhanh | Nhanh |
| Accuracy | Tốt | Tốt hơn với edge cases |

## 🐛 Troubleshooting

### Lỗi: `ModuleNotFoundError: No module named 'fasttext'`

```bash
pip install fasttext
```

### Lỗi: Model file không tồn tại

Đảm bảo đã chạy `main_fasttext.py` để train model trước.

### Lỗi: Port 5001 already in use

Đổi port trong `api_server_fasttext.py`:
```python
app.run(debug=True, port=5002, use_reloader=False)
```

## 💡 Tips

1. **Train lại model** khi có dữ liệu mới:
   ```bash
   python main_fasttext.py
   ```

2. **So sánh performance** định kỳ:
   ```bash
   python model_comparison.py
   ```

3. **Test với edge cases**:
   - Teencode: "tuyểnnnnn dụng"
   - Typos: "tuyen ung"
   - Mixed: "Tuyeeeen lươngggg caooooo"

4. **Optimize FastText**:
   - Tăng `dim` nếu dataset lớn
   - Tăng `epoch` nếu accuracy chưa cao
   - Điều chỉnh `minn` và `maxn` cho character n-grams

## 📝 Notes

- FastText model file (~50-300MB) lớn hơn TF-IDF (~200KB) nhưng vẫn **nhẹ hơn PhoBERT** rất nhiều
- FastText chạy **mượt trên CPU**, không cần GPU
- Character n-grams (3-6) giúp xử lý được các biến thể teencode
- Word embeddings giúp hiểu ngữ nghĩa tốt hơn TF-IDF

---

**Tác giả**: Job Scam Detection Project  
**Version**: 1.0  
**Last Updated**: 2025-12-22
