import time
import statistics
import psycopg2
import csv

CONFIG = {
    "host": "localhost",
    "port": 5433,
    "database": "postgres",
    "user": "postgres",
    "password": "55662346"
}

ITERATIONS = 1000


def setup_db(cursor, conn):
    """Удаление старых и создание новых таблиц."""
    cursor.execute("DROP TABLE IF EXISTS progress_history CASCADE;")
    cursor.execute("DROP TABLE IF EXISTS user_progress CASCADE;")
    cursor.execute("DROP TABLE IF EXISTS media CASCADE;")
    cursor.execute("DROP TABLE IF EXISTS media_type CASCADE;")

    cursor.execute(
        "CREATE TABLE media_type (type_id INT PRIMARY KEY, name VARCHAR(50));")
    cursor.execute("""
        CREATE TABLE media (
            media_id INT PRIMARY KEY, 
            title VARCHAR(150), 
            type_id INT REFERENCES media_type(type_id), 
            total_parts INT, 
            minutes_per_part INT
        );
    """)
    cursor.execute(
        "INSERT INTO media_type (type_id, name) "
        + "VALUES (1, 'Anime'), (2, 'Manga');")

    # Добавление начальных 1000-и записей
    for i in range(1, ITERATIONS + 1):
        title = f"Media Title Identifier {i}"
        cursor.execute(
            "INSERT INTO media (media_id, title, type_id, "
            + "total_parts, minutes_per_part) VALUES (%s, %s, %s, %s, %s);",
            (i, title, 1 if i % 2 == 0 else 2, 24, 25)
        )
    conn.commit()


def run():
    """Основная функция для выполнения CRUD-операций и измерения времени."""
    print("Запуск бенчмарка для PostgreSQL...")
    conn = psycopg2.connect(**CONFIG)
    conn.autocommit = False
    cursor = conn.cursor()

    setup_db(cursor, conn)
    conn.commit()

    results = {"Create": [], "Read": [], "Update": [], "Delete": []}

    # 1 CREATE
    for i in range(ITERATIONS + 1, 2*ITERATIONS + 1):
        title = f"Media Title Identifier {i}"
        start = time.perf_counter()
        cursor.execute(
            "INSERT INTO media (media_id, title, type_id, "
            + "total_parts, minutes_per_part) VALUES (%s, %s, %s, %s, %s);",
            (i, title, 1 if i % 2 == 0 else 2, 24, 25)
        )
        results["Create"].append((time.perf_counter() - start) * 1000)
    conn.commit()

    # 2 READ
    for i in range(1, ITERATIONS + 1):
        start = time.perf_counter()
        cursor.execute("SELECT * FROM media WHERE media_id = %s;", (i,))
        cursor.fetchone()
        results["Read"].append((time.perf_counter() - start) * 1000)

    # 3 UPDATE
    for i in range(1, ITERATIONS + 1):
        start = time.perf_counter()
        cursor.execute(
            "UPDATE media SET total_parts = 50 WHERE media_id = %s;", (i,))
        results["Update"].append((time.perf_counter() - start) * 1000)
    conn.commit()

    # 4 DELETE
    for i in range(1, ITERATIONS + 1):
        start = time.perf_counter()
        cursor.execute("DELETE FROM media WHERE media_id = %s;", (i,))
        results["Delete"].append((time.perf_counter() - start) * 1000)
    conn.commit()

    cursor.close()
    conn.close()

    print("\nРезультаты PostgreSQL:")
    with open("pg_results.csv", "w", newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Operation", "Time_ms"])
        for op, timings in results.items():
            mean_val = statistics.mean(timings)
            variance_val = statistics.variance(
                timings) if len(timings) > 1 else 0
            print(
                f" {op:6}: Мат. ожидание = {mean_val:.6f} мс, "
                + f"Дисперсия = {variance_val:.6f} мс²")
            for t in timings:
                writer.writerow([op, f"{t:.6f}"])
    print("Сырые данные сохранены в pg_results.csv")


if __name__ == "__main__":
    run()
