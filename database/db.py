import sqlite3

DB_PATH = 'data/debts.db'


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS debts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            debtor_name TEXT NOT NULL,
            amount REAL NOT NULL,
            currency TEXT NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT (DATETIME('now', 'utc'))
         )
    ''')

    cursor.execute('''
            CREATE TABLE IF NOT EXISTS timezones (
                user_id INTEGER PRIMARY KEY,
                timezone INTEGER NOT NULL,
                FOREIGN KEY(user_id) REFERENCES debts(user_id)
            )
        ''')

    conn.commit()
    conn.close()


def add_debt(user_id, debtor_name, amount, currency, description):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO debts (user_id, debtor_name, amount, currency, description)
        VALUES (?, ?, ?, ?, ?)
    ''', (user_id, debtor_name, amount, currency, description))
    conn.commit()
    conn.close()


def get_debts(user_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM debts WHERE user_id = ?', (user_id,))
    debts = cursor.fetchall()
    conn.close()
    return debts


def get_debt_by_id(debt_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM debts WHERE id = ?', (debt_id,))
    debt = cursor.fetchone()
    conn.close()
    return debt


def update_debt_amount(debt_id, new_amount):
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    query = "UPDATE debts SET amount = ? WHERE id = ?"
    cursor.execute(query, (new_amount, debt_id))

    connection.commit()
    connection.close()


def delete_debt_by_id(debt_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM debts WHERE id = ?", (debt_id,))
    conn.commit()
    conn.close()


# Функция для добавления/обновления часового пояса
def add_or_update_timezone(user_id, timezone):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Проверяем, существует ли уже запись для данного пользователя
    cursor.execute('SELECT * FROM timezones WHERE user_id = ?', (user_id,))
    existing = cursor.fetchone()

    if existing:
        # Обновляем часовой пояс, если запись уже существует
        cursor.execute('UPDATE timezones SET timezone = ? WHERE user_id = ?', (timezone, user_id))
    else:
        # Добавляем новый часовой пояс
        cursor.execute('INSERT INTO timezones (user_id, timezone) VALUES (?, ?)', (user_id, timezone))

    conn.commit()
    conn.close()


# Функция для извлечения часового пояса пользователя
def get_timezone(user_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('SELECT timezone FROM timezones WHERE user_id = ?', (user_id,))
    timezone = cursor.fetchone()

    conn.close()

    if timezone:
        return timezone[0]
    return None  # Если часовой пояс не найден, возвращаем None
