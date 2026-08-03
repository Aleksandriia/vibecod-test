# Тестовое задание на позицию "Технический специалист"

## Задача 1
Для загрузки данных:
```
# Установка зависимостей
pip install pandas psycopg2-binary sqlalchemy python-dotenv

# Скопируйте переменные окружения
cp .env.example .env
# Отредактируй .env и вставь реальные параметры подключения к БД

# Создание схемы БД (выполните в DBeaver или через psql)
psql -h your_host -U your_user -d your_name_db -f schema.sql

# Запуск скрипта загрузки
cd scripts
python load_data.py
```

Для SQL-запросов:
```
# Выполнение SQL-запросов через psql
psql -h your_host -U your_user -d your_name_db -f queries.sql
```

## Задача 2
Для Next.js:
```
# Установка зависимостей
cd frontend
npm install

# Скопируйте переменные окружения
cp .env.example .env.local
# Отредактируйте .env.local и вставь реальные параметры подключения к БД

# Запуск сервера разработки
npm run dev

# Сборка для продакшена
npm run build
npm start
```

## Задача 3
Для анализа CSV:
```
# Запуск скрипта анализа
python scripts/analyze_csv.py
```