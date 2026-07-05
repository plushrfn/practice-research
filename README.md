# Сравнение скорости CRUD-операций СУБД PostgreSQL с FireBird

Набор Python-скриптов для сравнительного тестирования производительности базовых CRUD-операций в СУБД PostgreSQL и Firebird с использованием пакетных транзакций.

## Требования
* [Docker Desktop](https://www.docker.com/products/docker-desktop/) (с включенным WSL 2 для Windows)
* Python 3.x
* Файл `fbclient.dll`

## Инструкция по запуску

### 1. Развертывание баз данных
Откройте терминал и выполните команды для запуска контейнеров (порты и пароли уже настроены под конфигурацию скриптов):

**Запуск PostgreSQL:**
```bash
docker run --name pg_bench -e POSTGRES_PASSWORD=55662346 -p 5433:5432 -d postgres:latest
```

**Запуск Firebird:**

```bash
docker run --name fb_bench -e ISC_PASSWORD=55662346 -p 3050:3050 -d firebirdsql/firebird:latest

```

### 2. Подготовка Python-окружения
Установите необходимые библиотеки командой:

```bash
pip install -r requirements.txt

```

### 3. Запуск тестов

Убедитесь, что контейнеры запущены, и поочередно выполните скрипты:

```bash
python pg_benchmark.py
python fb_benchmark.py

```

### 4. Результаты

В ходе работы скрипты автоматически выведут в консоль итоговые значения математического ожидания и дисперсии. Сырые данные (время выполнения в миллисекундах для каждой итерации) будут сохранены в сгенерированные файлы `pg_results.csv` и `fb_results.csv`.