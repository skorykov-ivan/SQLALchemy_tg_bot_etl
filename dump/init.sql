-- ============================================================
-- init.sql  —  начальные тестовые данные для ветеринарной БД
-- ============================================================

-- Таблицы создаются автоматически через SQLAlchemy (Base.metadata.create_all)
-- Этот файл вставляет тестовые данные ПОСЛЕ создания схемы.
-- Используется только при первом запуске контейнера БД.

-- Подождём, пока SQLAlchemy создаст таблицы (init-скрипт запускается сразу).
-- Поэтому данные вставляются внутри DO-блока с задержкой.

-- Создание таблиц
CREATE TABLE IF NOT EXISTS owners (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(100),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS pets (
    id SERIAL PRIMARY KEY,
    name VARCHAR(80) NOT NULL,
    species VARCHAR(50) NOT NULL,
    breed VARCHAR(80),
    birth_date DATE,
    owner_id INTEGER NOT NULL REFERENCES owners(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS med_cards (
    id SERIAL PRIMARY KEY,
    pet_id INTEGER UNIQUE NOT NULL REFERENCES pets(id) ON DELETE CASCADE,
    diagnosis TEXT,
    allergies TEXT,
    last_vaccine DATE,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS services (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    price INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS pet_service (
    pet_id INTEGER REFERENCES pets(id) ON DELETE CASCADE,
    service_id INTEGER REFERENCES services(id) ON DELETE CASCADE,
    PRIMARY KEY (pet_id, service_id)
);

CREATE TABLE IF NOT EXISTS visits (
    id SERIAL PRIMARY KEY,
    pet_id INTEGER NOT NULL REFERENCES pets(id) ON DELETE CASCADE,
    service_id INTEGER REFERENCES services(id),
    visit_date TIMESTAMP DEFAULT NOW() NOT NULL,
    notes TEXT
);

-- Тестовые данные
INSERT INTO services (name, description, price) VALUES
    ('Вакцинация', 'Плановая вакцинация', 800),
    ('Осмотр', 'Первичный осмотр', 500),
    ('УЗИ', 'Ультразвуковое исследование', 1200),
    ('Стрижка', 'Груминг и стрижка', 900),
    ('Анализы', 'Лабораторные анализы', 600);

INSERT INTO owners (full_name, phone, email) VALUES
    ('Иванов Пётр Сергеевич', '79161234567', 'ivanov@mail.ru'),
    ('Смирнова Анна Владимировна', '79037654321', 'smirnova@gmail.com'),
    ('Козлов Дмитрий Игоревич', '79261112233', NULL),
    ('Новикова Елена Павловна', '79151239876', 'novikova@yandex.ru'),
    ('Морозов Алексей Николаевич', '79031234567', NULL);

INSERT INTO pets (name, species, breed, birth_date, owner_id) VALUES
    ('Барсик', 'Кот', 'Мейн-кун', '2020-03-15', 1),
    ('Шарик', 'Собака', 'Лабрадор', '2019-07-22', 1),
    ('Мурка', 'Кот', 'Британская', '2021-01-10', 2),
    ('Рекс', 'Собака', 'Немецкая овчарка', '2018-11-05', 3),
    ('Пушок', 'Кролик', 'Вислоухий', '2022-05-20', 4);

INSERT INTO med_cards (pet_id, diagnosis, allergies, last_vaccine, notes) VALUES
    (1, 'Здоров', NULL, '2024-01-15', 'Плановый осмотр'),
    (2, 'Артрит лёгкой степени', 'Курица', '2023-11-20', 'Назначены хондропротекторы'),
    (3, 'Здорова', NULL, '2024-03-10', NULL),
    (4, 'Дисплазия тазобедренного сустава', NULL, '2023-09-15', 'Ограничить нагрузки'),
    (5, 'Здоров', 'Морковь', '2024-02-28', NULL);

INSERT INTO visits (pet_id, service_id, visit_date, notes) VALUES
    (1, 1, '2026-01-10', 'Вакцинация прошла успешно'),
    (2, 2, '2026-01-25', 'Осмотр суставов'),
    (3, 1, '2026-02-05', NULL),
    (4, 3, '2026-02-18', 'УЗИ брюшной полости'),
    (1, 5, '2026-03-01', 'Общий анализ крови'),
    (5, 2, '2026-03-15', NULL),
    (2, 3, '2026-04-10', 'Контрольное УЗИ'),
    (3, 4, '2026-04-22', 'Стрижка'),
    (1, 2, '2026-05-03', 'Плановый осмотр'),
    (4, 5, '2026-05-18', 'Анализы крови');
    