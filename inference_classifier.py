import cv2
import mediapipe as mp
import numpy as np
import pickle
from picamera2 import Picamera2
import time

# ===== KHỞI TẠO CAMERA =====
def init_camera():
    """Khởi tạo và cấu hình camera"""
    picam2 = Picamera2()
    config = picam2.create_preview_configuration(
        main={"size": (640, 480), "format": "RGB888"},
        controls={"FrameRate": 30}
    )
    picam2.configure(config)
    picam2.start()
    time.sleep(2)  # Chờ camera khởi động
    return picam2

# ===== TẢI MÔ HÌNH MÁY HỌC =====
def load_model(model_path):
    """Tải mô hình nhận diện từ file"""
    try:
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
            return model['model']
    except Exception as e:
        print(f"Lỗi khi tải mô hình: {e}")
        exit(1)

# ===== HÀM CHÍNH =====
def main():
    # Khởi tạo camera và mô hình
    picam2 = init_camera()
    model = load_model('model.p')

    # Khởi tạo MediaPipe Hands
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.5
    )

    current_letter = None

    print("Hệ thống nhận diện ASL đã sẵn sàng!")
    print("Hướng dẫn:")
    print("- Giữ bàn tay trong khung hình để nhận diện")
    print("- Nhấn 'q' để thoát chương trình")

    try:
        while True:
            frame = picam2.capture_array()
            if frame is None:
                continue

            img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(img_rgb)

            cv2.rectangle(frame, (100, 100), (540, 380), (0, 255, 0), 2)
            cv2.putText(frame, "Dua tay vao khung", (150, 80),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    mp.solutions.drawing_utils.draw_landmarks(
                        frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                    x_coords = [lm.x for lm in hand_landmarks.landmark]
                    y_coords = [lm.y for lm in hand_landmarks.landmark]

                    data_aux = []
                    for lm in hand_landmarks.landmark:
                        data_aux.append(lm.x - min(x_coords))
                        data_aux.append(lm.y - min(y_coords))

                    try:
                        prediction = model.predict([np.asarray(data_aux)])[0]
                        current_letter = chr(65 + int(prediction))  # A-Z

                        cv2.putText(frame, f'{current_letter}',
                                   (50, 50), cv2.FONT_HERSHEY_SIMPLEX,
                                   1.5, (0, 255, 255), 3)
                    except Exception as e:
                        print(f"Lỗi dự đoán: {e}")
            else:
                current_letter = None

            cv2.imshow('Nhan Dien ASL', frame)

            key = cv2.waitKey(30)
            if key == ord('q'):
                break

    except KeyboardInterrupt:
        print("\nĐang dừng chương trình...")
    finally:
        picam2.stop()
        cv2.destroyAllWindows()
        print("Chương trình đã kết thúc.")

if __name__ == "__main__":
    main()
# Chạy chương trình