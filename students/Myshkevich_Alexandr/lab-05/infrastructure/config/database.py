"""Настройка подключения к PostgreSQL"""

import psycopg2
from psycopg2.extras import RealDictCursor


class Database:
    """Подключение к PostgreSQL"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init()
        return cls._instance

    def _init(self):
        self.connection = None

    def connect(self):
        """Установить соединение с БД"""
        self.connection = psycopg2.connect(
            host="localhost",
            port=5432,
            database="roadmap_db",
            user="postgres",
            password="123456789"  # Если пароль другой, поменяй
        )
        return self.connection

    def get_connection(self):
        """Вернуть соединение"""
        if self.connection is None or self.connection.closed:
            self.connect()
        return self.connection

    def execute_query(self, query: str, params=None):
        """Выполнить SQL запрос"""
        conn = self.get_connection()
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, params)
            if query.strip().upper().startswith('SELECT'):
                return cursor.fetchall()
            conn.commit()
            return None

    def close(self):
        """Закрыть соединение"""
        if self.connection and not self.connection.closed:
            self.connection.close()


db = Database()