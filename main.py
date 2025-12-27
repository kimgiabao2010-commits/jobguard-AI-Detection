import pandas as pd
import string
import re
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os
from datetime import datetime

# --- KHỐI HÀM XỬ LÝ TEXT (Tokenize & Clean) ---
def tokenize_and_clean(messages):
    """Tokenize messages, remove punctuation, numbers, and convert to lowercase."""
    all_words = set()
    for msg in messages:
        if isinstance(msg, str):
            msg = msg.translate(str.maketrans('', '', string.punctuation))
            msg = re.sub(r'\d+', '', msg)
            words = msg.lower().split()
            words = [word for word in words if len(word) > 2]
            all_words.update(words)
    return all_words

def extract_vocabulary_by_label(df):
    """TRÍCH xuất từ vựng riêng cho mỗi nhãn (Scam vs Legit)"""
    scam_words = set()
    legit_words = set()
    
    for idx, row in df.iterrows():
        if isinstance(row['Message'], str):
            msg = row['Message'].translate(str.maketrans('', '', string.punctuation))
            msg = re.sub(r'\d+', '', msg)
            words = set(msg.lower().split())
            words = {w for w in words if len(w) > 2}
            
            if row['Label'] == 'Scam':
                scam_words.update(words)
            elif row['Label'] == 'Legit':
                legit_words.update(words)
    
    return scam_words, legit_words

# --- CÁC THAM SỐ CƠ BẢN ---
FILE_NAME = 'do an.csv'
MODEL_FILE = 'scam_detector_model_tfidf.joblib'
VECTORIZER_FILE = 'tfidf_vectorizer.joblib'
VOCAB_STATS_FILE = 'vocabulary_stats.joblib'

# ==============================================================================
##                                  QUY TRÌNH ML
# ==============================================================================

print("\n" + "="*80)
print("TRAIN MODEL - TF-IDF + LOGISTIC REGRESSION")
print("="*80)

# Kiểm tra xem đã có model cũ chưa
is_retrain = os.path.exists(MODEL_FILE) and os.path.exists(VECTORIZER_FILE) and os.path.exists(VOCAB_STATS_FILE)

if is_retrain:
    print("📌 Đã phát hiện model cũ. Chế độ: RETRAIN (học thêm từ dữ liệu mới)")
    # Load vocabulary stats cũ
    old_stats = joblib.load(VOCAB_STATS_FILE)
    old_scam_words = old_stats['scam_words']
    old_legit_words = old_stats['legit_words']
    old_total_samples = old_stats['total_samples']
    print(f"   📊 Model cũ - Tổng mẫu: {old_total_samples}")
    print(f"   📚 Từ vựng Scam cũ: {len(old_scam_words)} words")
    print(f"   📗 Từ vựng Legit cũ: {len(old_legit_words)} words")
else:
    print("📌 Chưa có model cũ. Chế độ: TRAIN MỚI (lần đầu tiên)")
    old_scam_words = set()
    old_legit_words = set()
    old_total_samples = 0

### 1. 📂 ĐỌC DỮ LIỆU & LÀM SẠCH BAN ĐẦU
try:
    df = pd.read_csv(FILE_NAME, encoding='utf-8')
    print(f"\n✅ Đã đọc dữ liệu thành công từ {FILE_NAME}")
except FileNotFoundError:
    print(f"❌ Lỗi: Không tìm thấy file {FILE_NAME}. Vui lòng kiểm tra lại tên file và đường dẫn.")
    exit()

df.dropna(subset=['Message', 'Label'], inplace=True)

# Chuẩn hóa labels (fix lỗi Legit vs legit)
df['Label'] = df['Label'].str.strip().str.capitalize()
df['Label'] = df['Label'].replace({'Spam': 'Scam'})  # Chuyển Spam thành Scam nếu có

# Thống kê dữ liệu
total_samples = len(df)
scam_count = len(df[df['Label'] == 'Scam'])
legit_count = len(df[df['Label'] == 'Legit'])

print(f"\n📊 THỐNG KÊ DỮ LIỆU:")
print(f"   • Tổng mẫu: {total_samples}")
print(f"   • Mẫu Scam: {scam_count} ({scam_count/total_samples*100:.1f}%)")
print(f"   • Mẫu Legit: {legit_count} ({legit_count/total_samples*100:.1f}%)")

if is_retrain:
    new_samples = total_samples - old_total_samples
    print(f"   • 🆕 Mẫu mới thêm vào: {new_samples}")

### 2. ✂️ CHIA DỮ LIỆU (Train và Test)
X = df['Message']
y = df['Label']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"\n✂️ Đã chia dữ liệu:")
print(f"   • Dữ liệu huấn luyện: {len(X_train)} mẫu")
print(f"   • Dữ liệu kiểm tra: {len(X_test)} mẫu")

### 3. 🔢 VECTOR HÓA (Chuyển Text thành Số bằng TF-IDF)
print("\n🔢 Đang vector hóa dữ liệu...")
vectorizer = TfidfVectorizer(ngram_range=(1, 3), max_features=5000)
X_train_vectors = vectorizer.fit_transform(X_train)
X_test_vectors = vectorizer.transform(X_test)
print("✅ Đã Vector hóa dữ liệu thành công.")

### 4. 🧠 HUẤN LUYỆN & ĐÁNH GIÁ MÔ HÌNH (Logistic Regression)
print("\n🧠 Đang huấn luyện model...")
model = LogisticRegression(solver='liblinear', random_state=42, max_iter=1000)
model.fit(X_train_vectors, y_train)

y_pred = model.predict(X_test_vectors)

print("\n" + "="*80)
print("📈 KẾT QUẢ ĐÁNH GIÁ MÔ HÌNH")
print("="*80)
print(f"Độ Chính Xác (Accuracy): {accuracy_score(y_test, y_pred):.4f}")
print("\nBáo cáo phân loại chi tiết:\n")
print(classification_report(y_test, y_pred))

### 5. 📚 PHÂN TÍCH TỪ VỰNG MỚI HỌC ĐƯỢC
print("\n" + "="*80)
print("📚 PHÂN TÍCH TỪ VỰNG HỌC ĐƯỢC")
print("="*80)

# Trích xuất từ vựng mới
new_scam_words, new_legit_words = extract_vocabulary_by_label(df)

print(f"\n📊 Tổng từ vựng hiện tại:")
print(f"   • Từ vựng Scam: {len(new_scam_words)} words")
print(f"   • Từ vựng Legit: {len(new_legit_words)} words")

if is_retrain:
    # Tính từ mới học được
    newly_learned_scam = new_scam_words - old_scam_words
    newly_learned_legit = new_legit_words - old_legit_words
    
    print(f"\n🆕 TỪ MỚI HỌC ĐƯỢC:")
    print(f"   • Từ Scam mới: {len(newly_learned_scam)} words")
    if newly_learned_scam:
        sample_scam = list(newly_learned_scam)[:15]
        print(f"      Ví dụ: {', '.join(sample_scam)}")
    
    print(f"   • Từ Legit mới: {len(newly_learned_legit)} words")
    if newly_learned_legit:
        sample_legit = list(newly_learned_legit)[:15]
        print(f"      Ví dụ: {', '.join(sample_legit)}")
else:
    print(f"\n✨ Đây là lần đầu tiên train model!")

### 6. 💾 LƯU MÔ HÌNH, VECTORIZER VÀ VOCABULARY STATS
print("\n💾 Đang lưu model và thống kê...")

try:
    # Lưu model và vectorizer
    joblib.dump(model, MODEL_FILE)
    joblib.dump(vectorizer, VECTORIZER_FILE)
    
    # Lưu vocabulary stats để so sánh lần sau
    vocab_stats = {
        'scam_words': new_scam_words,
        'legit_words': new_legit_words,
        'total_samples': total_samples,
        'last_trained': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    joblib.dump(vocab_stats, VOCAB_STATS_FILE)
    
    print(f"✅ Đã lưu thành công:")
    print(f"   • Model → {MODEL_FILE}")
    print(f"   • Vectorizer → {VECTORIZER_FILE}")
    print(f"   • Vocabulary Stats → {VOCAB_STATS_FILE}")
except Exception as e:
    print(f"❌ Lỗi khi lưu file: {e}")

# ==============================================================================
# --- 7. KIỂM TRA MÔ HÌNH VỚI MẪU MỚI (TRUST SCORE) ---
# ==============================================================================

def kiem_tra_tin_nhan(tin_nhan_moi):
    """Sử dụng mô hình để tính ĐIỂM UY TÍN (TRUST SCORE)."""
    
    if not tin_nhan_moi or tin_nhan_moi.isspace():
        return "Vui lòng nhập nội dung.", 0.0

    # Vector hóa
    tin_nhan_vector = vectorizer.transform([tin_nhan_moi])

    # Dự đoán nhãn (Scam hay Legit)
    du_doan = model.predict(tin_nhan_vector)[0]
    
    # Lấy xác suất
    xac_suat_arr = model.predict_proba(tin_nhan_vector)[0]
    
    # --- LOGIC: Luôn lấy xác suất của nhãn LEGIT ---
    # Mục đích: Điểm càng cao = Càng an toàn. Điểm càng thấp = Càng lừa đảo.
    try:
        legit_index = list(model.classes_).index('Legit')
        trust_score = xac_suat_arr[legit_index]
    except ValueError:
        # Phòng trường hợp nhãn không phải chữ 'Legit'
        trust_score = 0.5 

    return du_doan, trust_score


print("\n\n=============== KHU VỰC KIỂM TRA MÔ HÌNH (TRUST SCORE) ===============")
print("Nhập tin nhắn bạn muốn kiểm tra (Gõ 'thoat' để dừng).")
print("======================================================================")

while True:
    try:
        tin_nhan = input("\n👉 NHẬP TIN NHẮN: ")

        if tin_nhan.lower() in ('thoat', 'exit'):
            print("Đã dừng chương trình. Hẹn gặp lại!")
            break

        # Lấy kết quả và Điểm uy tín
        ket_qua, trust_score = kiem_tra_tin_nhan(tin_nhan)
        
        # Đổi ra phần trăm (0 -> 100)
        percent = trust_score * 100

        # Logic hiển thị
        if percent <= 50:
            # Nếu độ uy tín từ 0-50% -> Báo ĐỎ (Scam)
            emoji = '🚨'
            color = '\033[91m' # Đỏ
            status_text = "CẢNH BÁO: RỦI RO CAO (SCAM)"
        else:
            # Nếu độ uy tín từ 51-100% -> Báo XANH (An toàn)
            emoji = '✅'
            color = '\033[92m' # Xanh lá
            status_text = "AN TOÀN (LEGIT)"

        # In kết quả ra màn hình
        print(f"{color}{emoji} Kết quả phân tích: {status_text}")
        print(f"🛡️ Độ uy tín của tin nhắn: {percent:.2f}%\033[0m")

    except Exception as e:
        print(f"Có lỗi xảy ra: {e}")
        break