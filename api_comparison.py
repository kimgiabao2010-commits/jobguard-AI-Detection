from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import subprocess
import os
import json
import time

app = Flask(__name__)
CORS(app)

# File paths
COMPARISON_RESULTS_FILE = 'comparison_results.json'
COMPARISON_CHART_FILE = 'model_comparison_charts.png'

@app.route('/run-comparison', methods=['POST'])
def run_comparison():
    """
    Chạy model_comparison.py và trả về kết quả
    """
    try:
        print("⏳ Đang chạy model comparison...")
        
        # Chạy model_comparison.py với shell=True để tránh lỗi path
        result = subprocess.run(
            'python model_comparison.py',
            shell=True,
            capture_output=True,
            text=True,
            encoding='utf-8',  # Fix Windows encoding issue
            errors='replace',  # Replace invalid chars instead of crashing
            timeout=300,  # 5 minutes timeout
            cwd=os.getcwd()  # Đảm bảo chạy trong thư mục hiện tại
        )
        
        # Log output để debug
        if result.stdout:
            print("STDOUT:", result.stdout[:500])  # In 500 ký tự đầu
        if result.stderr:
            print("STDERR:", result.stderr[:500])
        
        if result.returncode != 0:
            return jsonify({
                'error': 'Lỗi khi chạy comparison',
                'details': result.stderr,
                'stdout': result.stdout
            }), 500
        
        # Đọc kết quả từ file JSON
        if not os.path.exists(COMPARISON_RESULTS_FILE):
            return jsonify({
                'error': 'Không tìm thấy file kết quả',
                'hint': 'File comparison_results.json không được tạo'
            }), 500
        
        with open(COMPARISON_RESULTS_FILE, 'r', encoding='utf-8') as f:
            comparison_data = json.load(f)
        
        # Kiểm tra chart có tồn tại không
        chart_exists = os.path.exists(COMPARISON_CHART_FILE)
        
        return jsonify({
            'success': True,
            'data': comparison_data,
            'chart_available': chart_exists,
            'timestamp': time.time()
        })
    
    except subprocess.TimeoutExpired:
        return jsonify({
            'error': 'Comparison timeout (quá 5 phút)'
        }), 500
    
    except Exception as e:
        import traceback
        return jsonify({
            'error': f'Lỗi không mong đợi: {str(e)}',
            'traceback': traceback.format_exc()
        }), 500

@app.route('/comparison-chart', methods=['GET'])
def get_comparison_chart():
    """
    Trả về ảnh comparison chart
    """
    try:
        if not os.path.exists(COMPARISON_CHART_FILE):
            return jsonify({
                'error': 'Chart chưa được tạo. Hãy chạy comparison trước.'
            }), 404
        
        return send_file(
            COMPARISON_CHART_FILE,
            mimetype='image/png',
            as_attachment=False
        )
    
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@app.route('/comparison-status', methods=['GET'])
def comparison_status():
    """
    Kiểm tra xem đã có kết quả comparison chưa
    """
    try:
        results_exist = os.path.exists(COMPARISON_RESULTS_FILE)
        chart_exists = os.path.exists(COMPARISON_CHART_FILE)
        
        if results_exist:
            # Lấy timestamp của file
            mtime = os.path.getmtime(COMPARISON_RESULTS_FILE)
            
            # Đọc data
            with open(COMPARISON_RESULTS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return jsonify({
                'available': True,
                'chart_available': chart_exists,
                'last_run': mtime,
                'preview': {
                    'tfidf_accuracy': data['standard_performance']['tfidf']['accuracy'],
                    'fasttext_accuracy': data['standard_performance']['fasttext']['accuracy']
                }
            })
        else:
            return jsonify({
                'available': False,
                'message': 'Chưa có kết quả. Hãy chạy comparison.'
            })
    
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 MODEL COMPARISON API SERVER")
    print("=" * 60)
    print("📍 URL: http://127.0.0.1:5002")
    print("📊 Endpoints:")
    print("   • POST /run-comparison - Chạy comparison")
    print("   • GET /comparison-chart - Lấy chart image")
    print("   • GET /comparison-status - Check status")
    print("=" * 60)
    app.run(debug=True, port=5002, use_reloader=False)
