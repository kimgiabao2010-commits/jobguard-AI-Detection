# Discord Bot - Dual Model Comparison

## 🤖 Tính năng

Bot Discord này sẽ:
- ✅ Phân tích tin nhắn với **CẢ 2 MODELS** cùng lúc
- ✅ Trả về **2 kết quả riêng biệt** (TF-IDF và FastText)
- ✅ So sánh và đưa ra kết luận
- ✅ Embed đẹp với màu sắc riêng cho từng model

## 📋 Yêu cầu

### 1. Cài đặt dependencies
```bash
pip install discord.py requests
```

### 2. Chạy cả 2 API servers

**Terminal 1 - TF-IDF:**
```bash
python api_server.py
```

**Terminal 2 - FastText:**
```bash
python api_server_fasttext.py
```

### 3. Chạy Discord Bot

**Terminal 3:**
```bash
python discord_bot_dual.py
```

## 🎯 Cách sử dụng

### Method 1: Tag bot trong channel
```
@JobGuard Tuyển dụng lương cao không cần kinh nghiệm
```

### Method 2: Direct Message (DM)
Nhắn trực tiếp cho bot:
```
Tuyển dụng lương cao không cần kinh nghiệm
```

## 📊 Response Format

Bot sẽ trả về **3 embeds**:

### 1. TF-IDF Result (Blue 🔷)
```
🔷 TF-IDF Model
🚨 CẢNH BÁO

Dự đoán: Scam
Độ tin cậy: 85.23%
Model: TF-IDF + Logistic Regression
```

### 2. FastText Result (Purple 💜)
```
💜 FastText Model
🚨 CẢNH BÁO

Dự đoán: Scam
Độ tin cậy: 88.45%
Model: FastText + Character N-grams
```

### 3. Comparison (Blue 📊)

**Nếu cả 2 đồng ý:**
```
📊 Kết luận
✅ Cả 2 models đều đồng ý: Scam
Độ tin cậy trung bình: 86.84%
```

**Nếu 2 models khác nhau:**
```
📊 Kết luận
⚠️ 2 models cho kết quả khác nhau!

TF-IDF: Scam
FastText: Legit

💡 Lưu ý:
FastText xử lý typos/teencode tốt hơn. TF-IDF nhanh hơn.
```

## 🎨 Color Coding

| Model | Color | Hex |
|-------|-------|-----|
| TF-IDF | 🔷 Blue | #3B82F6 |
| FastText | 💜 Purple | #EC4899 |
| Scam | 🔴 Red | #FF0000 |
| Legit | 🟢 Green | #00FF00 |
| Warning | 🟡 Yellow | #F59E0B |

## ⚙️ Configuration

Trong `discord_bot_dual.py`:

```python
DISCORD_TOKEN = "YOUR_TOKEN_HERE"           # Discord bot token
TFIDF_API_URL = "http://127.0.0.1:5000/predict"    # TF-IDF
FASTTEXT_API_URL = "http://127.0.0.1:5001/predict" # FastText
```

## 🧪 Test Cases

### Test 1: Cả 2 models đồng ý (Scam)
```
@JobGuard Tuyển nhân viên làm việc tại nhà, lương 15 triệu, không cần kinh nghiệm
```
**Expected**: 
- TF-IDF: 🚨 Scam
- FastText: 🚨 Scam
- Kết luận: ✅ Đồng ý

### Test 2: Teencode (FastText tốt hơn)
```
@JobGuard Tuyểnnnnn dụngggg lươngggg caoooooo
```
**Expected**:
- TF-IDF: Có thể sai
- FastText: 🚨 Scam (xử lý tốt teencode)
- Kết luận: ⚠️ Khác nhau

### Test 3: Legit message
```
@JobGuard Công ty ABC tuyển kế toán có 2 năm kinh nghiệm, bằng cấp chuyên môn
```
**Expected**:
- TF-IDF: ✅ Legit
- FastText: ✅ Legit
- Kết luận: ✅ Đồng ý

## ⚠️ Troubleshooting

### Bot không phản hồi
→ Kiểm tra bot có quyền đọc tin nhắn trong channel không

### "Lỗi kết nối TF-IDF API"
→ Chạy `python api_server.py` trên port 5000

### "Lỗi kết nối FastText API"  
→ Chạy `python api_server_fasttext.py` trên port 5001

### Cả 2 đều lỗi
→ Kiểm tra cả 2 servers đang chạy:
```bash
# Windows
netstat -an | findstr "5000 5001"
```

## 💡 Advantages

### So với bot đơn model:
- ✅ **Độ tin cậy cao hơn**: 2 models xác nhận lẫn nhau
- ✅ **Phát hiện edge cases**: Biết khi nào models không đồng ý
- ✅ **Educational**: User hiểu sự khác biệt giữa TF-IDF và FastText

## 🔧 Customization

### Thay đổi màu sắc
```python
tfidf_color = 0xFF0000     # Red for TF-IDF
fasttext_color = 0x00FF00  # Green for FastText
```

### Thêm thông tin
```python
tfidf_embed.add_field(
    name="Thời gian xử lý", 
    value=f"{elapsed_time:.2f}s",
    inline=True
)
```

### Thay đổi timeout
```python
timeout=10  # 10 seconds timeout cho API calls
```

## 📝 Files

```
d:\vscode\
├── discord_bot_dual.py         # NEW - Dual model bot
├── discord_bot.py              # OLD - Single model (TF-IDF)
├── api_server.py               # TF-IDF API (port 5000)
└── api_server_fasttext.py      # FastText API (port 5001)
```

## 🎉 Demo Flow

1. User: `@JobGuard Tuyển dụngggg lươngggg caoooo`
2. Bot: "⏳ Đang phân tích..."
3. Bot gửi 3 embeds:
   - 🔷 TF-IDF: Scam 85%
   - 💜 FastText: Scam 92% (tốt hơn với teencode)
   - 📊 Kết luận: Cả 2 đồng ý Scam

---

**Version**: 1.0 (Dual Model)  
**Last Updated**: 2025-12-22
