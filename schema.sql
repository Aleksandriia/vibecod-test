-- Удаление таблицы если она есть (для повторного запуска)
DROP TABLE IF EXISTS companies CASCADE;

-- Основная таблица компаний
CREATE TABLE companies (
    id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL,
    address TEXT,
    rating NUMERIC(3, 2) CHECK (rating >= 0 AND rating <= 5),
    reviews_count INTEGER DEFAULT 0,
    site VARCHAR(500),
    phone VARCHAR(50)
);

-- Индексы для ускорения запросов
CREATE INDEX idx_companies_category ON companies(category);
CREATE INDEX idx_companies_city ON companies(city);
CREATE INDEX idx_companies_rating ON companies(rating);

COMMENT ON TABLE companies IS 'База компаний из внутреннего API';