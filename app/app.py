from flask import Flask, render_template, request, jsonify
import datetime
import numpy as np
from PIL import Image
import mediapipe as mp
from utils import predict_letter

# Khởi tạo Flask app
app = Flask(__name__)

# ===== ROUTE 1: Giao diện chính =====
@app.route('/')
def home():
    return render_template('index.html')

# ===== ROUTE 2: Gửi log ký tự về server và lưu =====
@app.route('/log_prediction', methods=['POST'])
def log_prediction():
    data = request.json
    letter = data.get('letter', '')
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open('../log.txt', 'a') as f:
        f.write(f'{timestamp} - {letter}\n')

    return jsonify({'status': 'success'})

# ===== ROUTE 3: Nhận ảnh từ client, xử lý và trả về ký tự dự đoán =====
@app.route('/predict', methods=['POST'])
def predict():
    if 'image' not in request.files:
        return jsonify({'error': 'No image'}), 400

    try:
        file = request.files['image']
        img = Image.open(file.stream).convert('RGB')
        img_np = np.array(img)

        # Dùng MediaPipe để xử lý landmark
        mp_hands = mp.solutions.hands
        hands = mp_hands.Hands(static_image_mode=True)
        results = hands.process(img_np)

        if results.multi_hand_landmarks:
            landmarks = results.multi_hand_landmarks[0].landmark
            letter = predict_letter(landmarks)
            return jsonify({'letter': letter})
        else:
            return jsonify({'letter': None})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===== Chạy ứng dụng =====
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
