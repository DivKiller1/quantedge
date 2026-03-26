import sqlite3
from datetime import datetime


class Database:
    def __init__(self, db_path="trading_bot.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self._create_tables()

    def _create_tables(self):
        # Users table
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS users 
                            (id INTEGER PRIMARY KEY AUTOINCREMENT,
                             username TEXT UNIQUE NOT NULL,
                             email TEXT UNIQUE NOT NULL,
                             created_at DATETIME DEFAULT CURRENT_TIMESTAMP)"""
        )

        # News table
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS news 
                            (id INTEGER PRIMARY KEY AUTOINCREMENT,
                             title TEXT NOT NULL,
                             content TEXT NOT NULL,
                             source TEXT NOT NULL,
                             published_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                             sentiment REAL,
                             sentiment_label TEXT)"""
        )

        # Market_data table
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS market_data 
                            (id INTEGER PRIMARY KEY AUTOINCREMENT,
                             symbol TEXT NOT NULL,
                             price REAL,
                             volume INTEGER,
                             timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)"""
        )

        # Predictions table
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS predictions 
                            (id INTEGER PRIMARY KEY AUTOINCREMENT,
                             symbol TEXT NOT NULL,
                             prediction REAL,
                             confidence REAL,
                             created_at DATETIME DEFAULT CURRENT_TIMESTAMP)"""
        )

        # Chat_history table
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS chat_history 
                            (id INTEGER PRIMARY KEY AUTOINCREMENT,
                             user_id INTEGER,
                             message TEXT NOT NULL,
                             response TEXT NOT NULL,
                             timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                             FOREIGN KEY (user_id) REFERENCES users (id))"""
        )

        # News_sentiment table
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS news_sentiment 
                            (id INTEGER PRIMARY KEY AUTOINCREMENT,
                             news_id INTEGER,
                             ticker TEXT,
                             relevance_score REAL,
                             ticker_sentiment_score REAL,
                             ticker_sentiment_label TEXT,
                             FOREIGN KEY (news_id) REFERENCES news (id))"""
        )

        self.conn.commit()

    def save_user(self, username, email):
        # Save user to database
        pass

    def save_news(self, title, content, source, sentiment, sentiment_label):
        # Save news article to database
        pass

    def save_news_sentiment(
        self, news_id, ticker, relevance_score, ticker_sentiment_score, ticker_sentiment_label
    ):
        # Save news sentiment data
        pass

    def get_news_sentiment(self, ticker):
        # Get news sentiment data for a specific ticker
        pass

