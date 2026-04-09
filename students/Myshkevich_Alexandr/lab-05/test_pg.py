from infrastructure.config.database import db

try:
    db.connect()
    result = db.execute_query("SELECT 1 as test")
    print("Подключение успешно!", result)
    db.close()
except Exception as e:
    print(f"Ошибка: {e}")
    print("Проверь пароль в database.py")