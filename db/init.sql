-- init.sql выполняется при первом старте контейнера Postgres

-- 1) Создадим БД redash для метаданных Redash
-- (если уже создана - команда проигнорируется)
CREATE DATABASE redash;

-- 2) Создадим схему приложения fitness в текущей базе (POSTGRES_DB = fitness)
-- Таблица пользователей
CREATE TABLE IF NOT EXISTS users (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  age INT,
  gender TEXT
);

-- Справочник типов активности
CREATE TABLE IF NOT EXISTS activity_types (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL
);

-- Основная таблица с измерениями/событиями
CREATE TABLE IF NOT EXISTS fitness_data (
  id SERIAL PRIMARY KEY,
  timestamp TIMESTAMP NOT NULL DEFAULT NOW(),
  user_id INT REFERENCES users(id),
  activity_type INT REFERENCES activity_types(id),
  steps INT,
  heart_rate INT,
  calories INT
);

-- Начальные данные пользователей и типов активности
INSERT INTO users (name, age, gender)
VALUES
  ('Alice', 30, 'F'),
  ('Bob', 25, 'M')
ON CONFLICT DO NOTHING;

INSERT INTO activity_types (name)
VALUES ('Walking'), ('Running'), ('Cycling')
ON CONFLICT DO NOTHING;
