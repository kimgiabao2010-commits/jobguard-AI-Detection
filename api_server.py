from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import sys

# --- CẤU HÌNH TÊN FILE MÔ HÌNH ---
# Đảm bảo 2 file này đang nằm cùng thư mục với file api_server.py
MODEL_FILE = 'scam_detector_model_tfidf.joblib'
VECTORIZER_FILE = 'tfidf_vectorizer.joblib'

# --- KHỞI TẠO APP FLASK ---
app = Flask(__name__)
CORS(app)  # Cho phép Frontend (HTML/JS) gọi vào API này

# --- TẢI MÔ HÌNH AI KHI SERVER KHỞI ĐỘNG ---
print("⏳ Đang tải mô hình AI...")
try:
    model = joblib.load(MODEL_FILE)
    vectorizer = joblib.load(VECTORIZER_FILE)
    print("✅ Đã tải thành công: TF-IDF + Logistic Regression")
except FileNotFoundError:
    print(f"❌ LỖI NGHIÊM TRỌNG: Không tìm thấy file '{MODEL_FILE}' hoặc '{VECTORIZER_FILE}'")
    print("👉 Hãy chắc chắn bạn đã chạy file 'main.py' để tạo ra 2 file này trước.")
    sys.exit(1) # Dừng chương trình nếu thiếu file


# --- ĐỊNH NGHĨA API DỰ ĐOÁN (ENDPOINT) ---
@app.route('/predict', methods=['POST'])
def predict():
    try:
        # 1. Lấy dữ liệu từ Frontend gửi lên
        data = request.get_json(force=True)
        message = data.get('message', '')

        # Kiểm tra dữ liệu rỗng
        if not message or str(message).strip() == "":
            return jsonify({'error': 'Vui lòng nhập nội dung tin nhắn.'}), 400

        # 2. Xử lý tin nhắn qua Vectorizer (Chuyển chữ thành số)
        # Lưu ý: Phải dùng transform (không dùng fit)
        msg_vector = vectorizer.transform([message])

        # 3. Dự đoán bằng Mô hình
        prediction_label = model.predict(msg_vector)[0] # Kết quả: 'Scam' hoặc 'Legit'
        
        # 4. Tính độ tin cậy (Probability)
        proba = model.predict_proba(msg_vector)
        # model.classes_ sẽ cho biết thứ tự [Lớp A, Lớp B]. Ví dụ: ['Legit', 'Scam']
        class_index = list(model.classes_).index(prediction_label)
        confidence_score = proba[0][class_index]

        # 5. Trả kết quả về cho Frontend
        return jsonify({
            'prediction': prediction_label,
            'probability': float(confidence_score)
        })

    except Exception as e:
        print(f"Lỗi khi xử lý dự đoán: {e}")
        return jsonify({'error': 'Lỗi server khi xử lý dữ liệu'}), 500

# --- CHẠY SERVER ---
if __name__ == '__main__':
    print("=" * 60)
    print("🚀 TF-IDF API Server")
    print("=" * 60)
    print("📍 URL: http://127.0.0.1:5000")
    print("🔧 Model: TF-IDF + Logistic Regression")
    print("=" * 60)
    app.run(debug=True, port=5000, use_reloader=False)