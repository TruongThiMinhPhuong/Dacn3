import os
import pickle
import mediapipe as mp
import cv2

# Khởi tạo MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=True, min_detection_confidence=0.3)

DATA_DIR = './data'  # Thư mục chứa ảnh đã thu thập
data = []     # Lưu đặc trưng tọa độ
labels = []   # Lưu nhãn (lớp)

# Duyệt qua từng thư mục lớp
for dir_ in os.listdir(DATA_DIR):
    dir_path = os.path.join(DATA_DIR, dir_)
    if os.path.isdir(dir_path):
        for img_path in os.listdir(dir_path):
            data_aux = []
            x_, y_ = [], []

            # Đọc ảnh
            img = cv2.imread(os.path.join(dir_path, img_path))
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

            results = hands.process(img_rgb)

            # Trích xuất 21 điểm đặc trưng
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    for landmark in hand_landmarks.landmark:
                        x_.append(landmark.x)
                        y_.append(landmark.y)

                    for landmark in hand_landmarks.landmark:
                        # Chuẩn hóa tọa độ theo min để giảm ảnh hưởng vị trí tay
                        data_aux.append(landmark.x - min(x_))
                        data_aux.append(landmark.y - min(y_))

                data.append(data_aux)
                labels.append(dir_)

# Lưu dữ liệu ra file pickle
with open('data.pickle', 'wb') as f:
    pickle.dump({'data': data, 'labels': labels}, f)