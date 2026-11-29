from sqlalchemy import BigInteger, Column, Index, String, Text, TIMESTAMP
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func

from app.database import Base


class NewsArticle(Base):
    __tablename__ = "news"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False)
    url = Column(String(1000))
    source = Column(String(120))
    published_at = Column(TIMESTAMP(timezone=True), nullable=False)

    raw_text = Column(Text)
    sentiment_label = Column(String(20))
    sentiment_score = Column(String(20))
    finbert_json = Column(JSONB)

    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        Index("idx_news_published_at", "published_at"),
    )

