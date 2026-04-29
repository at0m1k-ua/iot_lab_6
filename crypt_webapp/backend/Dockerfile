FROM python:3.11-slim

# Вимикаємо буферизацію та pyc файли
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Робоча директорія
WORKDIR /app

# Системні залежності (мінімум)
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Копіюємо залежності
COPY requirements.txt .

# Встановлюємо залежності
RUN pip install --no-cache-dir -r requirements.txt

# Копіюємо код
COPY . .

# Flask порт
EXPOSE 5000

# Запуск
RUN pip install gunicorn

CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:5000", "app:app"]
