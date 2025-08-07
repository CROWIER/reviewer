"""
Для тестового задания весь код в одном файле.
В продакшн я бы разделил на:
- models/ - модели
- schemas/ - схемы
- services/ - бизнес логика
- repositories/ - работа с БД
- api/routers/ - эндпоинты
"""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
import sqlite3
from contextlib import contextmanager

app = FastAPI(title="Review Sentiment")


class ReviewCreate(BaseModel):
    text: str


class ReviewResponse(BaseModel):
    id: int
    text: str
    sentiment: str
    created_at: str


POSITIVE_KEYWORDS = {'хорош', 'люблю'}
NEGATIVE_KEYWORDS = {'плох', 'ненавиж'}


def init_db():
    conn = sqlite3.connect('reviews.db')
    conn.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            sentiment TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@contextmanager
def get_db():
    conn = sqlite3.connect('reviews.db')
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def analyze_sentiment(text: str) -> str:
    text_lower = text.lower()

    positive_score = sum(1 for word in POSITIVE_KEYWORDS if word in text_lower)
    negative_score = sum(1 for word in NEGATIVE_KEYWORDS if word in text_lower)

    if positive_score > negative_score:
        return 'positive'
    elif negative_score > positive_score:
        return 'negative'
    return 'neutral'


@app.on_event("startup")
async def startup():
    init_db()


def save_review(text: str, sentiment: str, created_at: str) -> int:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO reviews (text, sentiment, created_at) VALUES (?, ?, ?)",
            (text, sentiment, created_at)
        )
        conn.commit()
        return cursor.lastrowid


def fetch_reviews(sentiment: Optional[str] = None) -> List[dict]:
    with get_db() as conn:
        cursor = conn.cursor()

        if sentiment:
            cursor.execute(
                "SELECT * FROM reviews WHERE sentiment = ? ORDER BY created_at DESC",
                (sentiment,)
            )
        else:
            cursor.execute("SELECT * FROM reviews ORDER BY created_at DESC")

        return [dict(row) for row in cursor.fetchall()]


@app.post("/reviews", response_model=ReviewResponse)
async def create_review(review: ReviewCreate):
    sentiment = analyze_sentiment(review.text)
    created_at = datetime.utcnow().isoformat()

    review_id = save_review(review.text, sentiment, created_at)

    return ReviewResponse(
        id=review_id,
        text=review.text,
        sentiment=sentiment,
        created_at=created_at
    )


@app.get("/reviews", response_model=List[ReviewResponse])
async def get_reviews(sentiment: Optional[str] = Query(None)):
    if sentiment and sentiment not in ['positive', 'negative', 'neutral']:
        raise HTTPException(status_code=400, detail="Invalid sentiment value")

    reviews = fetch_reviews(sentiment)

    return [
        ReviewResponse(
            id=review['id'],
            text=review['text'],
            sentiment=review['sentiment'],
            created_at=review['created_at']
        )
        for review in reviews
    ]


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
