# Frontend với Model Comparison - Hướng Dẫn

## 🎯 Tính năng mới

Frontend giờ có **2 tabs**:

### Tab 1: Phân Tích
- Nhập tin nhắn
- Phân tích với cả TF-IDF và FastText
- Hiển thị 2 kết quả song song

### Tab 2: So Sánh Models ⭐ MỚI
- Nút **"Chạy Comparison"** - chạy `model_comparison.py` trực tiếp
- Hiển thị **metrics** (Accuracy, Precision, Recall, F1)
- Hiển thị **charts** (confusion matrix, performance)
- Hiển thị **edge cases** results

## 📋 Yêu cầu

Cần chạy **3 servers**:

### Terminal 1 - TF-IDF API
```bash
python api_server.py
```
Port: 5000

### Terminal 2 - FastText API
```bash
python api_server_fasttext.py
```
Port: 5001

### Terminal 3 - Comparison API ⭐ MỚI
```bash
python api_comparison.py
```
Port: 5002

## 🚀 Cách sử dụng

### 1. Mở frontend
```bash
start index.html
```

### 2. Tab "Phân Tích"
- Nhập tin nhắn
- Bấm "Phân Tích Với Cả 2 Models"
- Xem kết quả của TF-IDF (trái) và FastText (phải)

### 3. Tab "So Sánh Models"
- Bấm "Chạy Comparison"
- Chờ 1-2 phút (đang chạy `model_comparison.py`)
- Xem:
  - 📊 Performance Metrics
  - 📈 Visualization Charts
  - 🧪 Edge Cases Performance

## 📊 Comparison Output

### Metrics Grid
```
┌─────────────┬──────────┬──────────┐
│   Metric    │  TF-IDF  │ FastText │
├─────────────┼──────────┼──────────┤
│  Accuracy   │  85.23%  │  87.45%  │
│  Precision  │  84.10%  │  86.20%  │
│   Recall    │  86.50%  │  88.90%  │
│  F1-Score   │  85.28%  │  87.52%  │
└─────────────┴──────────┴──────────┘
```

### Visualization
- 4 charts tự động load:
  1. Metrics Comparison (bar chart)
  2. TF-IDF Confusion Matrix
  3. FastText Confusion Matrix
  4. Edge Cases Performance

### Edge Cases
```
TF-IDF Correct: 6/8
FastText Correct: 8/8
```

## ⚙️ API Endpoints (Comparison Server)

### POST /run-comparison
Chạy model comparison và trả về kết quả

**Response:**
```json
{
  "success": true,
  "data": {
    "standard_performance": {...},
    "edge_cases": {...}
  },
  "chart_available": true
}
```

### GET /comparison-chart
Trả về ảnh PNG của comparison charts

### GET /comparison-status
Check xem đã có kết quả comparison chưa

## 🔧 Troubleshooting

### Lỗi: "Không kết nối được API Comparison"
→ Chạy `python api_comparison.py` (port 5002)

### Lỗi: "Comparison timeout"
→ Bình thường nếu dataset lớn, chờ thêm

### Chart không hiển thị
→ Kiểm tra file `model_comparison_charts.png` có tồn tại không

### Metrics không hiển thị
→ Kiểm tra file `comparison_results.json` có tồn tại không

## 💡 Tips

### Lần đầu chạy
Chạy comparison **từ terminal** trước:
```bash
python model_comparison.py
```
Để đảm bảo không có lỗi

### Performance
Comparison có thể mất 1-2 phút tùy thuộc kích thước dataset

### Refresh
Nếu đã chạy comparison trước đó, có thể xem lại kết quả mà không cần chạy lại

## 📁 Files cần có

```
d:\vscode\
├── index.html                    # Frontend (MỚI - với tabs)
├── frontend.js                   # JavaScript (cũ vẫn dùng được)
├── api_server.py                 # TF-IDF API (port 5000)
├── api_server_fasttext.py        # FastText API (port 5001)
├── api_comparison.py             # Comparison API (port 5002) ⭐ MỚI
├── model_comparison.py           # Comparison script
├── do an.csv                     # Data
├── scam_detector_model_tfidf.joblib
└── scam_detector_model_fasttext.bin
```

## 🎉 Demo Flow

1. User mở web → Click tab "So Sánh Models"
2. Bấm "Chạy Comparison"
3. Server chạy `model_comparison.py` ở background
4. Sau 1-2 phút:
   - Hiển thị metrics (TF-IDF vs FastText)
   - Load charts (4 visualizations)
   - Hiển thị edge cases results
5. User có thể scroll xem:
   - TF-IDF: 85.23% accuracy
   - FastText: 87.45% accuracy
   - FastText tốt hơn với teencode (8/8 vs 6/8)

---

**Version**: 3.0 (With Comparison Tab)  
**Last Updated**: 2025-12-22
