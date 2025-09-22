import mediapipe as mp
import numpy as np
import pickle

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1)
model = pickle.load(open('../model.p', 'rb'))['model']

def predict_letter(landmarks):
    x_coords = [lm.x for lm in landmarks]
    y_coords = [lm.y for lm in landmarks]

    data_aux = []
    for lm in landmarks:
        data_aux.append(lm.x - min(x_coords))
        data_aux.append(lm.y - min(y_coords))

    try:
        prediction = model.predict([np.asarray(data_aux)])[0]
        return chr(65 + int(prediction))
    except Exception:
        return None
def process_image(image):
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = hands.process(image)

    if results.multi_hand_landmarks:
        letter = predict_letter(results.multi_hand_landmarks[0].landmark)
        return letter
    else:
        return None
def process_video(video_path):
    cap = cv2.VideoCapture(video_path)
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        letter = process_image(frame)
        if letter:
            print(f"Predicted letter: {letter}")

        cv2.imshow('Video', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
def process_webcam():
    cap = cv2.VideoCapture(0)
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        letter = process_image(frame)
        if letter:
            print(f"Predicted letter: {letter}")

        cv2.imshow('Webcam', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()