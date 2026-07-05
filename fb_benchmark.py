import time
import statistics
import csv
import os
from firebird.driver import connect, create_database, driver_config

# Путь к конфигу
current_dir = os.path.dirname(os.path.abspath(__file__))
driver_config.fb_client_library.value = os.path.join(
    current_dir, "fbclient.dll")

DSN = "localhost/3050:/tmp/test_practice.fdb"
USER = "SYSDBA"
PASSWORD = "55662346"

ITERATIONS = 1000


def setup_db(cursor, conn):
    """Удаление старых и создание новых таблиц."""
    for table in ["PROGRESS_HISTORY", "USER_PROGRESS", "MEDIA", "MEDIA_TYPE"]:
        try:
            cursor.execute(f"DROP TABLE {table}")
        except Exception:
            pass
    conn.commit()

    cursor.execute(
        "CREATE TABLE MEDIA_TYPE (type_id INT PRIMARY KEY, name VARCHAR(50));")
    cursor.execute("""
        CREATE TABLE media (
            media_id INT PRIMARY KEY, 
            title VARCHAR(150), 
            type_id INT REFERENCES MEDIA_TYPE(type_id), 
            total_parts INT, 
            minutes_per_part INT
        );
    """)
    conn.commit()

    cursor.execute(
        "INSERT INTO MEDIA_TYPE (type_id, name) VALUES (1, 'Anime');")
    cursor.execute(
        "INSERT INTO MEDIA_TYPE (type_id, name) VALUES (2, 'Manga');")
    conn.commit()

    # Добавление начальных 1000-и записей
    for i in range(1, ITERATIONS + 1):
        title = f"Media Title Identifier {i}"
        cursor.execute(
            "INSERT INTO media (media_id, title, type_id, "
            + "total_parts, minutes_per_part) VALUES (?, ?, ?, ?, ?)",
            (i, title, 1 if i % 2 == 0 else 2, 24, 25)
        )
    conn.commit()


def run():
    """Основная функция для выполнения CRUD-операций и измерения времени."""
    print("Запуск бенчмарка для Firebird...")

    # Подключение и создание БД
    try:
        conn = connect(DSN, user=USER, password=PASSWORD)
        print(" Подключение к существующей базе прошло успешно.")
    except Exception as e:
        if ("No such file" in str(e) or "335544344"
                in str(e) or "not found" in str(e).lower()):
            print(" База данных не найдена. Создаем новую...")
            try:
                create_database(
                    DSN, user=USER, password=PASSWORD)
                conn = connect(DSN, user=USER, password=PASSWORD)
                print(" Новая база данных успешно создана.")
            except Exception as create_error:
                print(f" Ошибка при создании базы: {create_error}")
                return
        else:
            print(f" Неожиданная ошибка подключения: {e}")
            return

    cursor = conn.cursor()
    setup_db(cursor, conn)

    results = {"Create": [], "Read": [], "Update": [], "Delete": []}

    # 1 CREATE
    for i in range(ITERATIONS + 1, 2*ITERATIONS + 1):
        title = f"Media Title Identifier {i}"
        start = time.perf_counter()
        cursor.execute(
            "INSERT INTO media (media_id, title, type_id, "
            + "total_parts, minutes_per_part) VALUES (?, ?, ?, ?, ?)",
            (i, title, 1 if i % 2 == 0 else 2, 24, 25)
        )
        results["Create"].append((time.perf_counter() - start) * 1000)
    conn.commit()

    # 2 READ
    for i in range(1, ITERATIONS + 1):
        start = time.perf_counter()
        cursor.execute("SELECT * FROM media WHERE media_id = ?", (i,))
        cursor.fetchone()
        results["Read"].append((time.perf_counter() - start) * 1000)

    # 3 UPDATE
    for i in range(1, ITERATIONS + 1):
        start = time.perf_counter()
        cursor.execute(
            "UPDATE media SET total_parts = 50 WHERE media_id = ?", (i,))
        results["Update"].append((time.perf_counter() - start) * 1000)
    conn.commit()

    # 4 DELETE
    for i in range(1, ITERATIONS + 1):
        start = time.perf_counter()
        cursor.execute("DELETE FROM media WHERE media_id = ?", (i,))
        results["Delete"].append((time.perf_counter() - start) * 1000)
    conn.commit()

    cursor.close()
    conn.close()

    print("\nРезультаты Firebird:")
    with open("fb_results.csv", "w", newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Operation", "Time_ms"])
        for op, timings in results.items():
            mean_val = statistics.mean(timings)
            variance_val = statistics.variance(
                timings) if len(timings) > 1 else 0
            print(
                f" {op:6}: Мат. ожидание = {mean_val:.6f} мс, " +
                f"Дисперсия = {variance_val:.6f} мс²")
            for t in timings:
                writer.writerow([op, f"{t:.6f}"])
    print("Сырые данные сохранены в fb_results.csv")


if __name__ == "__main__":
    run()
