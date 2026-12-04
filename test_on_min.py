import requests
import time

ESP32_IP = "10.78.170.212"  # Замените при необходимости
URL = f"http://{ESP32_IP}/ping"

proxies = {"http": None, "https": None}

print(f"Тестируем соединение с {URL}")

for i in range(20):  # 20 попыток
    start = time.time()
    try:
        # Таймаут 3 секунды - если сервер не отвечает за это время, значит, он занят
        response = requests.get(URL, timeout=3, proxies=proxies)
        elapsed = time.time() - start
        if response.status_code == 200:
            print(f"[{i + 1:02d}] OK ({elapsed:.2f} sec): {response.text}")
        else:
            print(f"[{i + 1:02d}] HTTP {response.status_code}")
    except requests.exceptions.ConnectTimeout:
        print(f"[{i + 1:02d}] CONNECT TIMEOUT (не удалось установить соединение за 3 сек)")
    except requests.exceptions.ReadTimeout:
        print(f"[{i + 1:02d}] READ TIMEOUT (соединение установлено, но ответа нет)")
    except requests.exceptions.RequestException as e:
        print(f"[{i + 1:02d}] ERROR: {e}")

    time.sleep(1)  # Пауза 1 секунда между запросами