import json
import os
import glob
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv

# Загружаем переменные из .env файла
load_dotenv()

# Параметры подключения из переменных окружения
DB_CONFIG = {
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT")
}

def clean_value(val):
    """Очистка значений от лишних пробелов"""
    if isinstance(val, str):
        cleaned = val.strip()
        return cleaned if cleaned != "" else None
    return val

def load_json_files(data_dir):
    """Чтение всех JSON файлов"""
    all_companies = []
    json_files = sorted(glob.glob(os.path.join(data_dir, "page_*.json")))
    
    print(f"Найдено файлов: {len(json_files)}")
    
    for filepath in json_files:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        for item in data.get("items", []):
            # Очищаем ключи и значения от пробелов
            cleaned = {k.strip(): clean_value(v) for k, v in item.items()}
            all_companies.append(cleaned)
    
    print(f"Всего записей: {len(all_companies)}")
    return all_companies

def insert_to_db(companies):
    """Вставка данных в PostgreSQL с дедупликацией"""
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    query = """
        INSERT INTO companies (id, name, category, city, address, rating, reviews_count, site, phone)
        VALUES %s
        ON CONFLICT (id) DO NOTHING
    """
    
    values = [
        (
            c.get("id"),
            c.get("name"),
            c.get("category"),
            c.get("city"),
            c.get("address"),
            c.get("rating"),
            c.get("reviews_count"),
            c.get("site"),
            c.get("phone")
        )
        for c in companies
    ]
    
    execute_values(cursor, query, values, page_size=1000)
    conn.commit()
    
    cursor.execute("SELECT COUNT(*) FROM companies")
    count = cursor.fetchone()[0]
    print(f"Загружено в БД: {count} компаний")
    
    cursor.close()
    conn.close()

if __name__ == "__main__":
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    companies = load_json_files(data_dir)
    insert_to_db(companies)