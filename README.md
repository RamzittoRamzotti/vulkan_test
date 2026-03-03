## Эндпоинты

- `GET /health` — состояние сервиса: потребляемая память, счётчики запросов
- `GET /generate?w=<int>&h=<int>` — генерирует и стримит PNG изображение `w×h` пикселей

## Зависимости

- fastapi
- uvicorn
- psutil

В файле requirements.txt

## Запуск

```bash
python main.py
```

Сервис доступен на `http://localhost:3000`.

## Проверка

```bash
http://localhost:3000/generate?w=3000&h=3000

curl -o /dev/null "http://localhost:3000/generate?w=3000000&h=3000000"

curl http://localhost:3000/health
```

## Настройки

В [main.py](main.py):
- `MAX_RAM` — максимальный объём реально используемой памяти в байтах (по умолчанию 512 MB).

В [generate.py](generate.py):
- `MAX_CHUNK` — размер чанка при генерации IDAT-данных (по умолчанию 3 MB).
