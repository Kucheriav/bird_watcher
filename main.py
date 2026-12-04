import requests
import cv2
import numpy as np
import time
import os
from datetime import datetime
from ultralytics import YOLO

# ====== Настройки ======
ESP32_IP = "10.78.170.212"  # Замените на IP вашей ESP32 (из монитора порта)
CAPTURE_URL = f"http://{ESP32_IP}/capture"
proxies={"http": None, "https": None}
INTERVAL = 5.0  # Как часто опрашивать (сек)
SAVE_DIR = "bird_photos"

# Загружаем модель YOLOv8n (скачается автоматически при первом запуске)
model = YOLO("yolov8n.pt")

# Создаём папку для сохранения
os.makedirs(SAVE_DIR, exist_ok=True)

print(f"Начинаем опрос: {CAPTURE_URL}")

while True:
    try:
        # 1. Забираем картинку
        response = requests.get(CAPTURE_URL, timeout=5, proxies=proxies)
        if response.status_code != 200:
            print(f"Сервер вернул код {response.status_code}, пропускаем...")
            time.sleep(INTERVAL)
            continue

        # 2. Декодируем JPEG в формат OpenCV
        img_array = np.frombuffer(response.content, dtype=np.uint8)
        frame = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        if frame is None:
            print("Не удалось декодировать изображение")
            time.sleep(INTERVAL)
            continue

        # 3. Прогоняем через YOLO (verbose=False отключает лишний лог)
        results = model(frame, verbose=False)

        # 4. Ищем птицу (в COCO датасете класс "bird" имеет ID 14)
        bird_detected = False
        for r in results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                # 14 - это класс 'bird' в YOLO (COCO)
                if cls_id == 14 and conf > 0.5:
                    bird_detected = True
                    break
            if bird_detected:
                break

        # 5. Если птица найдена — сохраняем
        if bird_detected:
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            filename = os.path.join(SAVE_DIR, f"bird_{timestamp}.jpg")
            cv2.imwrite(filename, frame)
            print(f"🐦 Птица обнаружена! Сохранено: {filename}")

            # Можно добавить паузу, чтобы не сохранять 100 фото одной и той же птицы
            # time.sleep(5)
        else:
            print(".", end="", flush=True)  # Точка, чтобы видеть, что скрипт жив

    except requests.exceptions.RequestException as e:
        print(f"\nОшибка сети: {e}")
    except Exception as e:
        print(f"\nОшибка: {e}")

    time.sleep(INTERVAL)