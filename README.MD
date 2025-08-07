# Запуск
pip install fastapi uvicorn

uvicorn main:app --reload

# Создание отзыва:
curl -X POST "http://localhost:8000/reviews" \
  -H "Content-Type: application/json" \
  -d '{"text": "хорошо"}'

# Получение отзыва:
curl "http://localhost:8000/reviews"

# Только негативные
curl "http://localhost:8000/reviews?sentiment=negative"

# Только положительные
curl "http://localhost:8000/reviews?sentiment=positive"

# Только нейтральные
curl "http://localhost:8000/reviews?sentiment=neutral"