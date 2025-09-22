import os
import cv2
from picamera2 import Picamera2
import time  # Dùng để tạo delay

# Khởi tạo và cấu hình camera CSI
picam2 = Picamera2()
picam2.configure(picam2.create_preview_configuration(main={"format": "RGB888", "size": (640, 480)}))
picam2.start()

DATA_DIR = './data'  # Thư mục lưu ảnh
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

number_of_classes = 26  # 26 chữ cái A-Z
dataset_size = 100  # Số ảnh cho mỗi lớp

# Thu thập ảnh cho từng chữ cái
for j in range(number_of_classes):
    class_dir = os.path.join(DATA_DIR, str(j))
    if not os.path.exists(class_dir):
        os.makedirs(class_dir)

    print(f'Đang thu thập dữ liệu cho lớp {j} (chữ cái {chr(65 + j)})')

    # Đợi người dùng sẵn sàng
    while True:
        frame = picam2.capture_array()
        cv2.putText(frame, 'San sang? Nhan Q de bat dau', (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 255, 0), 2)
        cv2.imshow('frame', frame)
        if cv2.waitKey(25) == ord('q'):
            break

    # Bắt đầu ghi ảnh
    counter = 0
    while counter < dataset_size:
        frame = picam2.capture_array()
        cv2.putText(frame, f'Lop: {chr(65 + j)} - So anh: {counter}', (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.imshow('frame', frame)
        cv2.waitKey(25)
        cv2.imwrite(os.path.join(class_dir, f'{counter}.jpg'), frame)
        counter += 1
        time.sleep(0.1)

picam2.stop()
cv2.destroyAllWindows()