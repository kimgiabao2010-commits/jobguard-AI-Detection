import pandas as pd
import string
import re
import os
import joblib
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import fasttext
import tempfile

# --- CẤU HÌNH CƠ BẢN ---
FILE_NAME = 'do an.csv'
FASTTEXT_MODEL_FILE = 'scam_detector_model_fasttext.bin'
FASTTEXT_TRAIN_FILE = 'fasttext_train.txt'
FASTTEXT_TEST_FILE = 'fasttext_test.txt'
VOCAB_STATS_FILE = 'fasttext_vocabulary_stats.joblib'

# --- HÀM TIỀN XỬ LÝ TEXT ---
def preprocess_text(text):
    """Tiền xử lý text cho FastText - giữ lại nhiều thông tin hơn TF-IDF."""
    if not isinstance(text, str):
        return ""
    
    # Chuyển lowercase
    text = text.lower()
    
    # Loại bỏ URLs
    text = re.sub(r'http\S+|www\S+', '', text)
    
    # Loại bỏ email
    text = re.sub(r'\S+@\S+', '', text)
    
    # Loại bỏ ký tự đặc biệt nhưng GIỮ LẠI dấu cách
    text = re.sub(r'[^\w\s]', ' ', text)
    
    # Loại bỏ số (tùy chọn - có thể giữ lại nếu cần)
    text = re.sub(r'\d+', '', text)
    
    # Loại bỏ khoảng trắng thừa
    text = ' '.join(text.split())
    
    return text

def extract_vocabulary_by_label(df):
    """Trích xuất từ vựng riêng cho mỗi nhãn."""
    scam_words = set()
    legit_words = set()
    
    for idx, row in df.iterrows():
        if isinstance(row['Message'], str):
            words = set(preprocess_text(row['Message']).split())
            words = {w for w in words if len(w) > 2}
            
            if row['Label'] == 'Scam':
                scam_words.update(words)
            elif row['Label'] == 'Legit':
                legit_words.update(words)
    
    return scam_words, legit_words

# ==============================================================================
##                          QUY TRÌNH HUẤN LUYỆN FASTTEXT
# ==============================================================================

print("\n" + "="*80)
print("TRAIN MODEL - FASTTEXT (Character N-grams + Word Embeddings)")
print("="*80)

# Kiểm tra model cũ
is_retrain = os.path.exists(FASTTEXT_MODEL_FILE) and os.path.exists(VOCAB_STATS_FILE)

if is_retrain:
    print("📌 Đã phát hiện model cũ. Chế độ: RETRAIN")
    old_stats = joblib.load(VOCAB_STATS_FILE)
    old_scam_words = old_stats['scam_words']
    old_legit_words = old_stats['legit_words']
    old_total_samples = old_stats['total_samples']
    print(f"   📊 Model cũ - Tổng mẫu: {old_total_samples}")
    print(f"   📚 Từ vựng Scam cũ: {len(old_scam_words)} words")
    print(f"   📗 Từ vựng Legit cũ: {len(old_legit_words)} words")
else:
    print("📌 Chưa có model cũ. Chế độ: TRAIN MỚI")
    old_scam_words = set()
    old_legit_words = set()
    old_total_samples = 0

### 1. ĐỌC DỮ LIỆU
try:
    df = pd.read_csv(FILE_NAME, encoding='utf-8')
    print(f"\n✅ Đã đọc dữ liệu thành công từ {FILE_NAME}")
except FileNotFoundError:
    print(f"❌ Lỗi: Không tìm thấy file {FILE_NAME}")
    exit()

df.dropna(subset=['Message', 'Label'], inplace=True)

# Chuẩn hóa labels
df['Label'] = df['Label'].str.strip().str.capitalize()
df['Label'] = df['Label'].replace({'Spam': 'Scam'})

# Thống kê
total_samples = len(df)
scam_count = len(df[df['Label'] == 'Scam'])
legit_count = len(df[df['Label'] == 'Legit'])

print(f"\n📊 THỐNG KÊ DỮ LIỆU:")
print(f"   • Tổng mẫu: {total_samples}")
print(f"   • Mẫu Scam: {scam_count} ({scam_count/total_samples*100:.1f}%)")
print(f"   • Mẫu Legit: {legit_count} ({legit_count/total_samples*100:.1f}%)")

if is_retrain:
    new_samples = total_samples - old_total_samples
    print(f"   • 🆕 Mẫu mới: {new_samples}")

### 2. CHIA DỮ LIỆU
X = df['Message']
y = df['Label']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"\n✂️ Đã chia dữ liệu:")
print(f"   • Dữ liệu huấn luyện: {len(X_train)} mẫu")
print(f"   • Dữ liệu kiểm tra: {len(X_test)} mẫu")

### 3. TẠO FILE TRAINING CHO FASTTEXT
# FastText yêu cầu format: __label__<class> <text>
print(f"\n📝 Đang tạo file training cho FastText...")

with open(FASTTEXT_TRAIN_FILE, 'w', encoding='utf-8') as f:
    for idx in X_train.index:
        label = y_train[idx].lower()
        text = preprocess_text(X_train[idx])
        if text:  # Chỉ ghi nếu text không rỗng
            f.write(f'__label__{label} {text}\n')

with open(FASTTEXT_TEST_FILE, 'w', encoding='utf-8') as f:
    for idx in X_test.index:
        label = y_test[idx].lower()
        text = preprocess_text(X_test[idx])
        if text:
            f.write(f'__label__{label} {text}\n')

print(f"✅ Đã tạo file training: {FASTTEXT_TRAIN_FILE}")
print(f"✅ Đã tạo file test: {FASTTEXT_TEST_FILE}")

### 4. HUẤN LUYỆN FASTTEXT MODEL
print(f"\n🧠 Đang huấn luyện FastText model...")
print(f"   ⚙️ Cấu hình:")
print(f"      • Embedding dimension: 100")
print(f"      • Character n-grams: 3-6 (để xử lý typos và teencode)")
print(f"      • Learning rate: 0.1")
print(f"      • Epochs: 25")

model = fasttext.train_supervised(
    input=FASTTEXT_TRAIN_FILE,
    dim=100,              # Kích thước vector embedding
    lr=0.1,               # Learning rate
    epoch=25,             # Số lượng epoch
    wordNgrams=2,         # Word n-grams (bigrams)
    minn=3,               # Min character n-gram length
    maxn=6,               # Max character n-gram length
    loss='softmax',       # Loss function
    verbose=2             # Hiển thị progress
)

print("✅ Đã huấn luyện model thành công!")

### 5. ĐÁNH GIÁ MODEL
print("\n" + "="*80)
print("📈 KẾT QUẢ ĐÁNH GIÁ MÔ HÌNH")
print("="*80)

# Test trên test set
result = model.test(FASTTEXT_TEST_FILE)
print(f"\n📊 Test Set Performance:")
print(f"   • Số samples test: {result[0]}")
print(f"   • Precision@1: {result[1]:.4f}")
print(f"   • Recall@1: {result[2]:.4f}")

# Đánh giá chi tiết
y_pred = []
y_true = []

for idx in X_test.index:
    text = preprocess_text(X_test[idx])
    if text:
        prediction = model.predict(text)[0][0].replace('__label__', '').capitalize()
        y_pred.append(prediction)
        y_true.append(y_test[idx])

accuracy = accuracy_score(y_true, y_pred)
print(f"\n📊 Accuracy: {accuracy:.4f}")
print("\n📋 Classification Report:")
print(classification_report(y_true, y_pred))

# Confusion Matrix
cm = confusion_matrix(y_true, y_pred)
print("\n📊 Confusion Matrix:")
print(cm)

### 6. PHÂN TÍCH TỪ VỰNG
print("\n" + "="*80)
print("📚 PHÂN TÍCH TỪ VỰNG")
print("="*80)

new_scam_words, new_legit_words = extract_vocabulary_by_label(df)

print(f"\n📊 Tổng từ vựng hiện tại:")
print(f"   • Từ vựng Scam: {len(new_scam_words)} words")
print(f"   • Từ vựng Legit: {len(new_legit_words)} words")

if is_retrain:
    newly_learned_scam = new_scam_words - old_scam_words
    newly_learned_legit = new_legit_words - old_legit_words
    
    print(f"\n🆕 TỪ MỚI HỌC ĐƯỢC:")
    print(f"   • Từ Scam mới: {len(newly_learned_scam)} words")
    if newly_learned_scam:
        sample = list(newly_learned_scam)[:15]
        print(f"      Ví dụ: {', '.join(sample)}")
    
    print(f"   • Từ Legit mới: {len(newly_learned_legit)} words")
    if newly_learned_legit:
        sample = list(newly_learned_legit)[:15]
        print(f"      Ví dụ: {', '.join(sample)}")

# FastText đặc biệt: Kiểm tra khả năng xử lý OOV
print(f"\n🎯 ĐẶC ĐIỂM FASTTEXT:")
print(f"   ✅ Character n-grams (3-6): Xử lý được từ chưa gặp, typos, teencode")
print(f"   ✅ Word embeddings: Hiểu được ngữ nghĩa (từ đồng nghĩa)")
print(f"   ✅ Lightweight: Model size ~50-300MB, chạy mượt trên CPU")

### 7. LƯU MODEL VÀ STATS
print("\n💾 Đang lưu model và thống kê...")

try:
    # Lưu FastText model
    model.save_model(FASTTEXT_MODEL_FILE)
    
    # Lưu vocabulary stats
    vocab_stats = {
        'scam_words': new_scam_words,
        'legit_words': new_legit_words,
        'total_samples': total_samples,
        'last_trained': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'accuracy': accuracy,
        'precision': result[1],
        'recall': result[2]
    }
    joblib.dump(vocab_stats, VOCAB_STATS_FILE)
    
    print(f"✅ Đã lưu thành công:")
    print(f"   • FastText Model → {FASTTEXT_MODEL_FILE}")
    print(f"   • Vocabulary Stats → {VOCAB_STATS_FILE}")
except Exception as e:
    print(f"❌ Lỗi khi lưu file: {e}")

# ==============================================================================
# --- 8. KIỂM TRA MÔ HÌNH INTERACTIVELY ---
# ==============================================================================

def kiem_tra_tin_nhan(tin_nhan_moi):
    """Kiểm tra tin nhắn với FastText model."""
    if not tin_nhan_moi or tin_nhan_moi.isspace():
        return "Vui lòng nhập nội dung.", 0.0
    
    text = preprocess_text(tin_nhan_moi)
    
    # Dự đoán với FastText
    predictions = model.predict(text, k=2)  # Lấy top 2 predictions
    
    # Parse kết quả
    label = predictions[0][0].replace('__label__', '').capitalize()
    confidence = predictions[1][0]
    
    # Tính trust score (xác suất của Legit)
    if label == 'Legit':
        trust_score = confidence
    else:
        # Nếu predict là Scam, lấy xác suất của Legit (nếu có)
        if len(predictions[0]) > 1 and '__label__legit' in predictions[0][1]:
            trust_score = predictions[1][1]
        else:
            trust_score = 1 - confidence
    
    return label, trust_score

print("\n\n" + "="*80)
print("KHU VỰC KIỂM TRA MÔ HÌNH (FASTTEXT)")
print("="*80)
print("Nhập tin nhắn bạn muốn kiểm tra (Gõ 'thoat' để dừng).")
print("="*80)

while True:
    try:
        tin_nhan = input("\n👉 NHẬP TIN NHẮN: ")
        
        if tin_nhan.lower() in ('thoat', 'exit'):
            print("Đã dừng chương trình. Hẹn gặp lại!")
            break
        
        ket_qua, trust_score = kiem_tra_tin_nhan(tin_nhan)
        percent = trust_score * 100
        
        if percent <= 50:
            emoji = '🚨'
            color = '\033[91m'  # Đỏ
            status = "CẢNH BÁO: RỦI RO CAO (SCAM)"
        else:
            emoji = '✅'
            color = '\033[92m'  # Xanh
            status = "AN TOÀN (LEGIT)"
        
        print(f"{color}{emoji} Kết quả: {status}")
        print(f"🛡️ Độ uy tín: {percent:.2f}%\033[0m")
        
    except Exception as e:
        print(f"Có lỗi xảy ra: {e}")
        break
