import subprocess
import mediapipe as mp
import numpy as np

# Inisialisasi MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5)

mp_drawing = mp.solutions.drawing_utils

def classify_gesture(hand_landmarks):
    # Ini adalah fungsi placeholder. Implementasi nyata akan melibatkan
    # logika ML yang lebih kompleks atau model yang terlatih.
    # Untuk demo, kita akan membuat klasifikasi sederhana berdasarkan posisi landmark.

    if not hand_landmarks:
        return "Tidak Ada Tangan"

    # Contoh sederhana: deteksi "jempol ke atas"
    # Asumsi: Titik 8 (ujung jari telunjuk) lebih tinggi dari titik 6 (pangkal jari telunjuk)
    # dan titik 4 (ujung jempol) lebih tinggi dari titik 3 (pangkal jempol)
    # dan jari-jari lain ditekuk (misalnya, titik 12/16/20 dekat dengan 10/14/18)

    # Mendapatkan koordinat Y (sumbu vertikal) dari landmark
    # (Catatan: dalam koordinat gambar, Y menurun saat naik)

    # Titik jempol: 4 (ujung), 3 (tengah), 2 (pangkal)
    # Titik telunjuk: 8 (ujung), 7 (tengah), 6 (pangkal)

    wrist_y = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST].y

    thumb_tip_y = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP].y
    thumb_ip_y = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_IP].y

    index_finger_tip_y = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP].y
    index_finger_pip_y = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_PIP].y

    middle_finger_tip_y = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_TIP].y
    middle_finger_pip_y = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_PIP].y

    ring_finger_tip_y = hand_landmarks.landmark[mp_hands.HandLandmark.RING_FINGER_TIP].y
    ring_finger_pip_y = hand_landmarks.landmark[mp_hands.HandLandmark.RING_FINGER_PIP].y

    pinky_tip_y = hand_landmarks.landmark[mp_hands.HandLandmark.PINKY_TIP].y
    pinky_finger_pip_y = hand_landmarks.landmark[mp_hands.HandLandmark.PINKY_PIP].y

    # Coba deteksi "Jempol Ke Atas" (Thumbs Up)
    # Jempol harus di atas dan jari-jari lain ditekuk (y-koordinat tip lebih rendah dari pip/mcp)
    is_thumb_up = (
        thumb_tip_y < thumb_ip_y and
        index_finger_tip_y > index_finger_pip_y and
        middle_finger_tip_y > middle_finger_pip_y and
        ring_finger_tip_y > ring_finger_pip_y and
        pinky_tip_y > pinky_finger_pip_y
    )

    # Coba deteksi "Peace Sign" (Victory)
    # Jari telunjuk dan tengah lurus ke atas, yang lain ditekuk.
    is_peace_sign = (
        index_finger_tip_y < index_finger_pip_y and
        middle_finger_tip_y < middle_finger_pip_y and
        thumb_tip_y > thumb_ip_y and
        ring_finger_tip_y > ring_finger_pip_y and
        pinky_tip_y > pinky_finger_pip_y
    )

    # Coba deteksi "Stop" (Telapak Tangan Terbuka)
    # Semua jari lurus dan terpisah
    is_stop_gesture = (
        thumb_tip_y < thumb_ip_y and
        index_finger_tip_y < index_finger_pip_y and
        middle_finger_tip_y < middle_finger_pip_y and
        ring_finger_tip_y < ring_finger_pip_y and
        pinky_tip_y < pinky_finger_pip_y
    )

    if is_thumb_up:
        return "Jempol Ke Atas"
    elif is_peace_sign:
        return "Peace Sign"
    elif is_stop_gesture:
        return "Stop"
    else:
        return "Gerakan Tidak Dikenal"

# Membuka Webcam
cap = cv2.VideoCapture(0) # 0 untuk webcam default Anda

if not cap.isOpened():
    print("Error: Tidak dapat membuka webcam.")
    exit()

print("Tekan 'q' untuk keluar dari jendela video.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        print("Mengabaikan frame kosong.")
        continue

    # Balik frame secara horizontal untuk tampilan selfie
    frame = cv2.flip(frame, 1)

    # Konversi gambar dari BGR ke RGB
    image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Memproses gambar dengan MediaPipe Hands
    results = hands.process(image)

    # Konversi kembali gambar ke BGR
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

    gesture_text = "Tidak Ada Tangan"

    # Gambar anotasi tangan pada gambar
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(
                image, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Klasifikasikan gerakan
            gesture_text = classify_gesture(hand_landmarks)

    # Tampilkan hasil klasifikasi gerakan
    cv2.putText(image, gesture_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)

    # Tampilkan frame
    cv2.imshow('Deteksi Gerakan Tangan', image)

    # Keluar jika tombol 'q' ditekan
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Melepaskan objek capture dan menutup semua jendela OpenCV
cap.release()
cv2.destroyAllWindows()
hands.close()