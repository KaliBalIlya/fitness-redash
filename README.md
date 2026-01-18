
ВАЖНО!!! ИНСТРУКЦИЯ В КОНЦЕ!!! 

-------------------------------------------------------------
Fitness-Redash — система генерации, хранения и визуализации данных (фитнес-трекер)

Кратко: репозиторий содержит простую end-to-end систему: Python-генератор данных → PostgreSQL → Redash (дашборды). Вся система разворачивается одной командой docker-compose up -d. Данные логичны (шаги, пульс, калории, тип активности), БД содержит минимум 3 таблицы, Redash подключается к БД и показывает 4+ визуализаций.

Содержание репозитория
fitness-redash/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── db/
│   └── init.sql
├── generator/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── generator.py
├── README.md

--------------------------------------------------------------
Предметная область (Fitness tracker)

Описание: симулируются события от фитнес-устройства для нескольких пользователей. События описывают кратковременные замеры/сессии активности.
Основные сущности / таблицы:

users — пользователи устройства
id SERIAL PRIMARY KEY, name TEXT, age INT, gender TEXT
activity_types — справочник типов активности
id SERIAL PRIMARY KEY, name TEXT (например: Walking, Running, Cycling)
fitness_data — основные события/измерения
id SERIAL PRIMARY KEY
timestamp TIMESTAMP DEFAULT NOW() — время события
user_id INT REFERENCES users(id)
activity_type INT REFERENCES activity_types(id)
steps INT
heart_rate INT
calories INT

Логика генератора: один раз в секунду генерируется запись для случайного пользователя и типа активности. Значения (steps, heart_rate, calories) генерируются реалистично в зависимости от типа активности (напр., для бега — больше шагов и пульс выше).

-----------------------------------------------------------------
Первичный вход в Redash и подключение источника данных

Откройте в браузере: http://localhost:5000
Зарегистрируйте администратора (signup при первом запуске).
В Redash: Settings → Data Sources → New Data Source:

Type: PostgreSQL
Name: FitnessDB
Host: db
Port: 5432
User: fitness_user
Password: fitness_pass
Database: fitness
Test Connection → Save.

------------------------------------------------------------------
SQL-запросы и визуализации

1) Количество шагов по времени (Line chart)
SELECT
  date_trunc('minute', timestamp) AS minute,
  SUM(steps) AS total_steps
FROM fitness_data
GROUP BY minute
ORDER BY minute;

Тип визуализации: Line (X = minute, Y = total_steps).

2) Средний пульс по типу активности (Bar chart)
SELECT
  a.name AS activity,
  AVG(f.heart_rate)::numeric(10,2) AS avg_hr
FROM fitness_data f
JOIN activity_types a ON f.activity_type = a.id
GROUP BY a.name
ORDER BY avg_hr DESC;
SELECT
  a.name AS activity,
  AVG(f.heart_rate)::numeric(10,2) AS avg_hr
FROM fitness_data f
JOIN activity_types a ON f.activity_type = a.id
GROUP BY a.name
ORDER BY avg_hr DESC;

Тип визуализации: Bar.

3) Калорий по пользователям (Bar / Table)
SELECT
  u.name,
  SUM(f.calories) AS calories
FROM fitness_data f
JOIN users u ON f.user_id = u.id
GROUP BY u.name;

Тип: Bar / Table.

4) Последние 10 событий (Table)
SELECT
  timestamp,
  steps,
  heart_rate,
  calories
FROM fitness_data
ORDER BY timestamp DESC
LIMIT 10;

Тип: Bar / Table.

![alt text](image-2.png)

-----------------------------------------------------------------
Как собрать дашборд

В Redash: Create → Dashboard → имя (например Fitness Overview).
Открой дашборд → Edit Layout → Add Widget → выбери визуализации, расположи и сохрани.
При необходимости добавь авто-обновление (Schedule / Cache settings) для более частого обновления результатов.

![alt text](image-3.png)
![alt text](image-4.png)

----------------------------------------------------------------
УСТАНОВКА!!!

git clone https://github.com/KaliBalIlya/fitness-redash.git
cd fitness-redash
cp .env.example .env
docker-compose up

