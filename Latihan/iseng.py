import cv2
import mediapipe as mp
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
import os
import time

class SignLanguageDetector:
    def __init__(self, model_path=None):
        """
        Inisialisasi pendeteksi bahasa isyarat.
        
        Args:
            model_path (str, optional): Path ke model Keras yang sudah dilatih. 
                                        Jika None, model akan dibuat dan dilatih sementara.
        """
        # Inisialisasi MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1, # Fokus pada satu tangan dulu untuk kesederhanaan
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Kelas gestur yang akan dideteksi (Contoh sederhana)
        self.classes = ['A', 'B', 'C', 'L', 'OK', 'V']
        
        # Memuat atau membuat model
        if model_path and os.path.exists(model_path):
            print(f"Memuat model dari {model_path}...")
            self.model = tf.keras.models.load_model(model_path)
        else:
            print("Membuat model klasifikasi baru...")
            self.model = self._build_model()
            # Catatan: Dalam skenario nyata, Anda harus melatih model ini 
            # dengan dataset yang Anda miliki sebelum menggunakannya.
            # Di sini kita hanya menginisialisasi model kosong untuk demonstrasi.
            
    def _build_model(self):
        """
        Membangun model neural network sederhana untuk klasifikasi gestur.
        Inputnya adalah koordinat (x, y) dari 21 landmark tangan (total 42 fitur).
        """
        model = Sequential([
            Dense(128, activation='relu', input_shape=(42,)),
            Dropout(0.2),
            Dense(64, activation='relu'),
            Dropout(0.2),
            Dense(32, activation='relu'),
            Dense(len(self.classes), activation='softmax')
        ])
        
        model.compile(
            optimizer='adam',
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        return model

    def _extract_landmarks(self, hand_landmarks):
        """
        Mengekstrak koordinat (x, y) dari landmark tangan menjadi array 1D.
        
        Args:
            hand_landmarks: Obyek landmark dari MediaPipe.
            
        Returns:
            numpy array: Berisi 42 koordinat (x1, y1, x2, y2, ...).
        """
        landmarks = []
        for lm in hand_landmarks.landmark:
            # Menggunakan koordinat relatif terhadap bounding box bisa meningkatkan 
            # keakuratan model agar tidak bergantung pada posisi tangan di layar.
            # Namun untuk kesederhanaan, kita gunakan koordinat x, y asli (ternormalisasi 0-1).
            landmarks.extend([lm.x, lm.y])
            
        return np.array(landmarks)

    def process_frame(self, frame):
        """
        Memproses satu frame gambar, mendeteksi tangan, dan memprediksi gestur.
        
        Args:
            frame: Gambar (numpy array) dari OpenCV.
            
        Returns:
            frame: Gambar dengan visualisasi (landmark dan prediksi).
            predicted_class: Kelas gestur yang diprediksi (atau None).
        """
        # Konversi warna dari BGR ke RGB karena MediaPipe membutuhkan RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Proses gambar menggunakan MediaPipe
        results = self.hands.process(frame_rgb)
        
        predicted_class = None
        
        # Jika tangan terdeteksi
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Gambar landmark di layar
                self.mp_drawing.draw_landmarks(
                    frame, 
                    hand_landmarks, 
                    self.mp_hands.HAND_CONNECTIONS
                )
                
                # Ekstrak fitur landmark
                features = self._extract_landmarks(hand_landmarks)
                
                # Ubah bentuk array agar sesuai dengan input model (1, 42)
                features = features.reshape(1, -1)
                
                try:
                    # Lakukan prediksi
                    predictions = self.model.predict(features, verbose=0)
                    
                    # Dapatkan indeks kelas dengan probabilitas tertinggi
                    class_idx = np.argmax(predictions[0])
                    confidence = predictions[0][class_idx]
                    
                    # Tentukan batas kepercayaan (confidence threshold)
                    if confidence > 0.7:
                        predicted_class = self.classes[class_idx]
                        
                        # Tampilkan teks prediksi di layar
                        cv2.putText(
                            frame, 
                            f'Gestur: {predicted_class} ({confidence:.2f})', 
                            (10, 50), 
                            cv2.FONT_HERSHEY_SIMPLEX, 
                            1, 
                            (0, 255, 0), 
                            2, 
                            cv2.LINE_AA
                        )
                    else:
                         cv2.putText(
                            frame, 
                            'Tidak Dikenali', 
                            (10, 50), 
                            cv2.FONT_HERSHEY_SIMPLEX, 
                            1, 
                            (0, 0, 255), 
                            2, 
                            cv2.LINE_AA
                        )
                except Exception as e:
                    # Menangkap kemungkinan error jika model belum diinisialisasi 
                    # atau dilatih dengan benar.
                    print(f"Error saat prediksi: {e}")
                    pass
                
        return frame, predicted_class

def main():
    print("Memulai Aplikasi Deteksi Bahasa Isyarat...")
    print("Tekan 'q' untuk keluar.")
    
    # Inisialisasi detektor
    # Anda bisa memberikan path model H5 jika Anda sudah melatihnya.
    # Misalnya: detector = SignLanguageDetector(model_path='my_model.h5')
    detector = SignLanguageDetector()
    
    # Buka webcam (0 biasanya adalah kamera bawaan)
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Tidak dapat membuka webcam.")
        return
        
    # Variabel untuk menghitung FPS
    p_time = 0
    
    while True:
        # Baca frame dari webcam
        success, frame = cap.read()
        
        if not success:
            print("Gagal membaca frame dari webcam.")
            break
            
        # Flip frame secara horizontal agar seperti cermin
        frame = cv2.flip(frame, 1)
        
        # Proses frame
        processed_frame, prediction = detector.process_frame(frame)
        
        # Hitung dan tampilkan FPS
        c_time = time.time()
        fps = 1 / (c_time - p_time) if (c_time - p_time) > 0 else 0
        p_time = c_time
        
        cv2.putText(
            processed_frame, 
            f'FPS: {int(fps)}', 
            (processed_frame.shape[1] - 120, 30), 
            cv2.FONT_HERSHEY_SIMPLEX, 
            0.7, 
            (255, 0, 0), 
            2
        )
        
        # Tampilkan frame hasil
        cv2.imshow('Deteksi Bahasa Isyarat', processed_frame)
        
        # Tunggu tombol 'q' untuk keluar
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    # Bersihkan resource
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()