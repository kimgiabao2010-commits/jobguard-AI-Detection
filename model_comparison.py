import pandas as pd
import numpy as np
import joblib
import fasttext
import re
import time
import json
import sys
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
from sklearn.model_selection import train_test_split
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend for server
import matplotlib.pyplot as plt
import seaborn as sns

# Fix Windows encoding for emoji
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# --- CẤU HÌNH ---
DATA_FILE = 'do an.csv'

# TF-IDF
TFIDF_MODEL_FILE = 'scam_detector_model_tfidf.joblib'
TFIDF_VECTORIZER_FILE = 'tfidf_vectorizer.joblib'

# FastText
FASTTEXT_MODEL_FILE = 'scam_detector_model_fasttext.bin'

# Output
COMPARISON_RESULTS_FILE = 'comparison_results.json'

# --- HÀM TIỀN XỬ LÝ ---
def preprocess_for_fasttext(text):
    """Tiền xử lý cho FastText."""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'http\S+|www\S+', '', text)
    text = re.sub(r'\S+@\S+', '', text)
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\d+', '', text)
    text = ' '.join(text.split())
    return text

# ==============================================================================
##                          LOAD MODELS
# ==============================================================================

print("\n" + "="*80)
print("MODEL COMPARISON: TF-IDF vs FASTTEXT")
print("="*80)

print("\n⏳ Đang load models...")

# Load TF-IDF
try:
    tfidf_model = joblib.load(TFIDF_MODEL_FILE)
    tfidf_vectorizer = joblib.load(TFIDF_VECTORIZER_FILE)
    print("✅ TF-IDF Model loaded")
except Exception as e:
    print(f"❌ Không load được TF-IDF model: {e}")
    exit()

# Load FastText
try:
    fasttext_model = fasttext.load_model(FASTTEXT_MODEL_FILE)
    print("✅ FastText Model loaded")
except Exception as e:
    print(f"❌ Không load được FastText model: {e}")
    exit()

# ==============================================================================
##                          LOAD DATA
# ==============================================================================

print("\n📂 Đang load dữ liệu...")

try:
    df = pd.read_csv(DATA_FILE, encoding='utf-8')
    df.dropna(subset=['Message', 'Label'], inplace=True)
    df['Label'] = df['Label'].str.strip().str.capitalize()
    df['Label'] = df['Label'].replace({'Spam': 'Scam'})
    print(f"✅ Đã load {len(df)} samples")
except Exception as e:
    print(f"❌ Không load được dữ liệu: {e}")
    exit()

# Chia dữ liệu (phải dùng cùng random_state để công bằng)
X = df['Message']
y = df['Label']
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"   • Training: {len(X_train)} samples")
print(f"   • Testing: {len(X_test)} samples")

# ==============================================================================
##                    1. STANDARD PERFORMANCE COMPARISON
# ==============================================================================

print("\n" + "="*80)
print("1. STANDARD PERFORMANCE COMPARISON")
print("="*80)

# --- TF-IDF Predictions ---
print("\n🔢 TF-IDF đang dự đoán...")
start_time = time.time()
X_test_tfidf = tfidf_vectorizer.transform(X_test)
y_pred_tfidf = tfidf_model.predict(X_test_tfidf)
tfidf_time = time.time() - start_time

tfidf_accuracy = accuracy_score(y_test, y_pred_tfidf)
tfidf_precision = precision_score(y_test, y_pred_tfidf, pos_label='Scam', average='binary')
tfidf_recall = recall_score(y_test, y_pred_tfidf, pos_label='Scam', average='binary')
tfidf_f1 = f1_score(y_test, y_pred_tfidf, pos_label='Scam', average='binary')

print(f"✅ TF-IDF hoàn thành trong {tfidf_time:.4f}s")
print(f"   • Accuracy:  {tfidf_accuracy:.4f}")
print(f"   • Precision: {tfidf_precision:.4f}")
print(f"   • Recall:    {tfidf_recall:.4f}")
print(f"   • F1-Score:  {tfidf_f1:.4f}")

# --- FastText Predictions ---
print("\n🧠 FastText đang dự đoán...")
start_time = time.time()
y_pred_fasttext = []
for text in X_test:
    processed = preprocess_for_fasttext(text)
    if processed:
        pred = fasttext_model.predict(processed)[0][0].replace('__label__', '').capitalize()
        y_pred_fasttext.append(pred)
    else:
        y_pred_fasttext.append('Legit')  # Default nếu text rỗng
fasttext_time = time.time() - start_time

fasttext_accuracy = accuracy_score(y_test, y_pred_fasttext)
fasttext_precision = precision_score(y_test, y_pred_fasttext, pos_label='Scam', average='binary')
fasttext_recall = recall_score(y_test, y_pred_fasttext, pos_label='Scam', average='binary')
fasttext_f1 = f1_score(y_test, y_pred_fasttext, pos_label='Scam', average='binary')

print(f"✅ FastText hoàn thành trong {fasttext_time:.4f}s")
print(f"   • Accuracy:  {fasttext_accuracy:.4f}")
print(f"   • Precision: {fasttext_precision:.4f}")
print(f"   • Recall:    {fasttext_recall:.4f}")
print(f"   • F1-Score:  {fasttext_f1:.4f}")

# ==============================================================================
##                    2. EDGE CASE TESTING
# ==============================================================================

print("\n" + "="*80)
print("2. EDGE CASE TESTING (Teencode, Typos, Synonyms)")
print("="*80)

edge_cases = [
    # Teencode
    {"text": "Tuyển dụngggg lươngggg caoooo", "expected": "Scam", "type": "Teencode"},
    {"text": "Việc nhẹẹẹẹ lươngggg khủngggg", "expected": "Scam", "type": "Teencode"},
    {"text": "Tuyển nữ sinhhhhh viênnnn", "expected": "Scam", "type": "Teencode"},
    
    # Typos
    {"text": "tuyen dung luong cao khong kinh nghiem", "expected": "Scam", "type": "Typo"},
    {"text": "viec lam thu nhap cao", "expected": "Scam", "type": "Typo"},
    
    # Synonyms
    {"text": "Thu nhập cao không cần kinh nghiệm", "expected": "Scam", "type": "Synonym"},
    {"text": "Công việc đãi ngộ tốt", "expected": "Legit", "type": "Synonym"},
    
    # Mixed
    {"text": "Tuyeeeen dụng thu nhậppp 20 triệuuuu", "expected": "Scam", "type": "Mixed"},
]

tfidf_edge_correct = 0
fasttext_edge_correct = 0

print("\n📊 Kết quả từng test case:\n")
print(f"{'Test Case':<50} {'Expected':<10} {'TF-IDF':<10} {'FastText':<10} {'Type':<10}")
print("-" * 90)

for case in edge_cases:
    text = case['text']
    expected = case['expected']
    case_type = case['type']
    
    # TF-IDF prediction
    text_vec = tfidf_vectorizer.transform([text])
    tfidf_pred = tfidf_model.predict(text_vec)[0]
    
    # FastText prediction
    processed = preprocess_for_fasttext(text)
    fasttext_pred = fasttext_model.predict(processed)[0][0].replace('__label__', '').capitalize()
    
    # Check correctness
    tfidf_correct = "✅" if tfidf_pred == expected else "❌"
    fasttext_correct = "✅" if fasttext_pred == expected else "❌"
    
    if tfidf_pred == expected:
        tfidf_edge_correct += 1
    if fasttext_pred == expected:
        fasttext_edge_correct += 1
    
    print(f"{text:<50} {expected:<10} {tfidf_pred} {tfidf_correct:<8} {fasttext_pred} {fasttext_correct:<8} {case_type:<10}")

print("\n" + "-" * 90)
print(f"Edge Case Accuracy:")
print(f"   • TF-IDF:   {tfidf_edge_correct}/{len(edge_cases)} ({tfidf_edge_correct/len(edge_cases)*100:.1f}%)")
print(f"   • FastText: {fasttext_edge_correct}/{len(edge_cases)} ({fasttext_edge_correct/len(edge_cases)*100:.1f}%)")

# ==============================================================================
##                    3. PERFORMANCE BENCHMARKS
# ==============================================================================

print("\n" + "="*80)
print("3. PERFORMANCE BENCHMARKS")
print("="*80)

# Prediction time per message
tfidf_time_per_msg = tfidf_time / len(X_test) * 1000  # ms
fasttext_time_per_msg = fasttext_time / len(X_test) * 1000  # ms

print(f"\n⏱️ Thời gian dự đoán trung bình:")
print(f"   • TF-IDF:   {tfidf_time_per_msg:.2f} ms/message")
print(f"   • FastText: {fasttext_time_per_msg:.2f} ms/message")

# ==============================================================================
##                    4. SUMMARY COMPARISON TABLE
# ==============================================================================

print("\n" + "="*80)
print("4. SUMMARY COMPARISON")
print("="*80)

comparison_data = {
    "Metric": ["Accuracy", "Precision", "Recall", "F1-Score", "Edge Case Acc", "Speed (ms/msg)"],
    "TF-IDF": [
        f"{tfidf_accuracy:.4f}",
        f"{tfidf_precision:.4f}",
        f"{tfidf_recall:.4f}",
        f"{tfidf_f1:.4f}",
        f"{tfidf_edge_correct/len(edge_cases):.4f}",
        f"{tfidf_time_per_msg:.2f}"
    ],
    "FastText": [
        f"{fasttext_accuracy:.4f}",
        f"{fasttext_precision:.4f}",
        f"{fasttext_recall:.4f}",
        f"{fasttext_f1:.4f}",
        f"{fasttext_edge_correct/len(edge_cases):.4f}",
        f"{fasttext_time_per_msg:.2f}"
    ]
}

comparison_df = pd.DataFrame(comparison_data)
print("\n" + comparison_df.to_string(index=False))

# ==============================================================================
##                    5. SAVE RESULTS
# ==============================================================================

results = {
    "standard_performance": {
        "tfidf": {
            "accuracy": tfidf_accuracy,
            "precision": tfidf_precision,
            "recall": tfidf_recall,
            "f1_score": tfidf_f1,
            "total_time": tfidf_time,
            "time_per_message_ms": tfidf_time_per_msg
        },
        "fasttext": {
            "accuracy": fasttext_accuracy,
            "precision": fasttext_precision,
            "recall": fasttext_recall,
            "f1_score": fasttext_f1,
            "total_time": fasttext_time,
            "time_per_message_ms": fasttext_time_per_msg
        }
    },
    "edge_cases": {
        "tfidf_correct": tfidf_edge_correct,
        "fasttext_correct": fasttext_edge_correct,
        "total_cases": len(edge_cases),
        "tfidf_accuracy": tfidf_edge_correct / len(edge_cases),
        "fasttext_accuracy": fasttext_edge_correct / len(edge_cases)
    }
}

with open(COMPARISON_RESULTS_FILE, 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print(f"\n💾 Đã lưu kết quả so sánh vào: {COMPARISON_RESULTS_FILE}")

# ==============================================================================
##                    6. VISUALIZATION
# ==============================================================================

print("\n📊 Đang tạo visualizations...")

# Create figure with subplots
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('TF-IDF vs FastText Comparison', fontsize=16, fontweight='bold')

# 1. Metrics Comparison Bar Chart
metrics = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
tfidf_values = [tfidf_accuracy, tfidf_precision, tfidf_recall, tfidf_f1]
fasttext_values = [fasttext_accuracy, fasttext_precision, fasttext_recall, fasttext_f1]

x = np.arange(len(metrics))
width = 0.35

axes[0, 0].bar(x - width/2, tfidf_values, width, label='TF-IDF', color='skyblue')
axes[0, 0].bar(x + width/2, fasttext_values, width, label='FastText', color='lightcoral')
axes[0, 0].set_ylabel('Score')
axes[0, 0].set_title('Performance Metrics Comparison')
axes[0, 0].set_xticks(x)
axes[0, 0].set_xticklabels(metrics, rotation=15)
axes[0, 0].legend()
axes[0, 0].grid(axis='y', alpha=0.3)

# 2. Confusion Matrix - TF-IDF
cm_tfidf = confusion_matrix(y_test, y_pred_tfidf, labels=['Legit', 'Scam'])
sns.heatmap(cm_tfidf, annot=True, fmt='d', cmap='Blues', ax=axes[0, 1],
            xticklabels=['Legit', 'Scam'], yticklabels=['Legit', 'Scam'])
axes[0, 1].set_title('TF-IDF Confusion Matrix')
axes[0, 1].set_ylabel('True Label')
axes[0, 1].set_xlabel('Predicted Label')

# 3. Confusion Matrix - FastText
cm_fasttext = confusion_matrix(y_test, y_pred_fasttext, labels=['Legit', 'Scam'])
sns.heatmap(cm_fasttext, annot=True, fmt='d', cmap='Oranges', ax=axes[1, 0],
            xticklabels=['Legit', 'Scam'], yticklabels=['Legit', 'Scam'])
axes[1, 0].set_title('FastText Confusion Matrix')
axes[1, 0].set_ylabel('True Label')
axes[1, 0].set_xlabel('Predicted Label')

# 4. Edge Case Performance
edge_case_data = ['TF-IDF', 'FastText']
edge_case_values = [tfidf_edge_correct, fasttext_edge_correct]
colors = ['skyblue', 'lightcoral']

axes[1, 1].bar(edge_case_data, edge_case_values, color=colors)
axes[1, 1].set_ylabel('Correct Predictions')
axes[1, 1].set_title('Edge Case Performance')
axes[1, 1].set_ylim([0, len(edge_cases) + 1])
axes[1, 1].grid(axis='y', alpha=0.3)

# Add value labels on bars
for i, v in enumerate(edge_case_values):
    axes[1, 1].text(i, v + 0.1, f'{v}/{len(edge_cases)}', ha='center', fontweight='bold')

plt.tight_layout()
plt.savefig('model_comparison_charts.png', dpi=300, bbox_inches='tight')
print(f"✅ Đã lưu visualization: model_comparison_charts.png")

# ==============================================================================
##                    CONCLUSION
# ==============================================================================

print("\n" + "="*80)
print("🏆 KẾT LUẬN")
print("="*80)

winner_accuracy = "FastText" if fasttext_accuracy > tfidf_accuracy else "TF-IDF"
winner_edge = "FastText" if fasttext_edge_correct > tfidf_edge_correct else "TF-IDF"
winner_speed = "TF-IDF" if tfidf_time_per_msg < fasttext_time_per_msg else "FastText"

print(f"\n🎯 Overall Accuracy: {winner_accuracy} wins!")
print(f"🔥 Edge Cases (Teencode/Typos): {winner_edge} wins!")
print(f"⚡ Speed: {winner_speed} wins!")

print("\n💡 KHUYẾN NGHỊ:")
if fasttext_edge_correct > tfidf_edge_correct:
    print("   ✅ FastText xử lý tốt hơn với teencode, typos và từ chưa gặp")
    print("   ✅ FastText hiểu ngữ nghĩa tốt hơn nhờ word embeddings")
    print("   → KHUYẾN NGHỊ: Dùng FastText cho production")
else:
    print("   ✅ TF-IDF đơn giản và hiệu quả")
    print("   → KHUYẾN NGHỊ: TF-IDF đủ tốt cho bài toán này")

print("\n" + "="*80)
