import requests
import time
import os
from datetime import datetime

# ====== Настройки ======
ESP32_IP = "10.78.170.212"  # IP вашей ESP32
CAPTURE_URL = f"http://{ESP32_IP}/capture"
INTERVAL = 3.0  # Опрашивать каждые 3 секунды
SAVE_DIR = "all_photos"  # Папка для сохранения

proxies = {"http": None, "https": None}

# Создаём папку
os.makedirs(SAVE_DIR, exist_ok=True)

print(f"Начинаем сохранение всех кадров с {CAPTURE_URL}")
print(f"Папка: {SAVE_DIR}")

count = 0
while True:
    try:
        response = requests.get(CAPTURE_URL, timeout=10, proxies=proxies)

        if response.status_code == 200:
            # Проверяем, что это действительно JPEG (начинается с маркера FFD8)
            if response.content[:2] == b'\xff\xd8':
                timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                filename = os.path.join(SAVE_DIR, f"frame_{timestamp}_{count:04d}.jpg")

                with open(filename, "wb") as f:
                    f.write(response.content)

                count += 1
                print(f"[{count}] Сохранено: {filename} ({len(response.content)} байт)")
            else:
                print(f"Получены данные, но это не JPEG (первые байты: {response.content[:4].hex()})")
        else:
            print(f"HTTP {response.status_code}")

    except requests.exceptions.RequestException as e:
        print(f"Ошибка сети: {e}")

    time.sleep(INTERVAL)