import sqlite3
from faker import Faker
import random

fake = Faker()

# Створюємо коннект до бд
conn = sqlite3.connect('tasks.db')
cur = conn.cursor()

def create_tables():
    # Читаем SQL из строки (или можно из файла)
    sql_create_users = """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fullname VARCHAR(100),
        email VARCHAR(100) UNIQUE
    );
    """
    sql_create_status = """
    CREATE TABLE IF NOT EXISTS status (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(50) UNIQUE
    );
    """
    sql_create_tasks = """
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title VARCHAR(100),
        description TEXT,
        status_id INTEGER,
        user_id INTEGER,
        FOREIGN KEY (status_id) REFERENCES status(id),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """
    try:
        cur.execute(sql_create_users)
        cur.execute(sql_create_status)
        cur.execute(sql_create_tasks)
        conn.commit()
        print("Таблицы успешно созданы.")
    except sqlite3.Error as e:
        print(f"Ошибка при создании таблиц: {e}")

def seed_data():
    statuses = [('new',), ('in progress',), ('completed',)]
    try:
        cur.executemany("INSERT OR IGNORE INTO status (name) VALUES (?)", statuses)
        conn.commit()
    except sqlite3.Error as e:
        print(f"Ошибка статусов: {e}")

    users = []
    # Створюємо 10 фейкових користувачів
    for _ in range(10):
        users.append((fake.name(), fake.unique.email()))
    
    try:
        cur.executemany("INSERT INTO users (fullname, email) VALUES (?, ?)", users)
        conn.commit()
    except sqlite3.Error as e:
        print(f"Ошибка юзеров: {e}")
    
    cur.execute("SELECT id FROM users")
    user_ids = [row[0] for row in cur.fetchall()]

    cur.execute("SELECT id FROM status")
    status_ids = [row[0] for row in cur.fetchall()]

    tasks = []
    
    # Створюємо 20 фейкових завдань
    for _ in range(20):
        title = fake.sentence(nb_words=5)
        description = fake.text()
        status_id = random.choice(status_ids)
        user_id = random.choice(user_ids)
        tasks.append((title, description, status_id, user_id))

    try:
        cur.executemany("INSERT INTO tasks (title, description, status_id, user_id) VALUES (?, ?, ?, ?)", tasks)
        conn.commit()
        print("База данных успішно заповнена.")
    except sqlite3.Error as e:
        print(f"Помилка при створенні: {e}")

# Пошук завдання по ид
def quest1(userId):
    cur.execute("SELECT * FROM tasks WHERE user_id = ?", (userId,))
    print(cur.fetchall())
    

# Пошук завдання по статусу
def quest2(statusId):
    cur.execute("SELECT * FROM tasks WHERE status_id IN (SELECT id FROM status WHERE name = ?)" , (statusId,))
    print(cur.fetchall())
    
# Зміна статусу завдання на 'in progress' по ид
def quest3(id):
    cur.execute("UPDATE tasks SET status_id = (SELECT id FROM status WHERE name = 'in progress') WHERE id = ?", (id,))
    conn.commit()
    print(f"Завдання {id} оновлено.")
    
# Пошук користувачів без завдань
def quest4():
    cur.execute("SELECT * FROM users WHERE id NOT IN (SELECT user_id FROM tasks)")
    print(cur.fetchall())
    
# Додаємо нове завдання для користувача
def quest5(userId, title, description, statusId):
    cur.execute("INSERT INTO tasks (title, description, status_id, user_id) VALUES (?, ?, ?, ?)", (title, description, statusId, userId))
    conn.commit()  # <--- ЗБЕРІГАЄМО
    print("Нове завдання додано.")

# Отрімуємо всі завдання які ще не заверщені
def quest6():
    cur.execute("SELECT * FROM tasks WHERE status_id NOT IN (SELECT id FROM status WHERE name = 'completed')")
    print(cur.fetchall())
    
# Відалити завдання за ид
def quest7(id):
    cur.execute("DELETE FROM tasks WHERE id = ?", (id,))
    conn.commit()  # <--- ЗБЕРІГАЄМО
    print(f"Завдання {id} видалено.")

# Пошук за певною электронною поштою, шукаємо по частині ємаіл, типу @google.com або @example.com
def quest8():
    cur.execute("SELECT * FROM users WHERE email LIKE '%@google.com' OR email LIKE '%@example.com'")
    print(cur.fetchall())
    
# Оновлюємо імя користувача за ид
def quest9(id):
    cur.execute("UPDATE users SET fullname = 'John September' WHERE id = ?", (id,))
    conn.commit()  # <--- ЗБЕРІГАЄМО
    print(f"Користувача {id} перейменовано.")
    
# отримуємо кількість завдань для кожного статусу
def quest10():
    cur.execute("SELECT status.name, COUNT(*) FROM tasks JOIN status ON tasks.status_id = status.id GROUP BY status.name")
    print(cur.fetchall())
    
# Отримуємо завдання користувачів з певною доменною частиною пошти
def quest11():
    cur.execute("SELECT * FROM users JOIN tasks ON users.id = tasks.user_id WHERE users.email LIKE '%@example.com'")
    print(cur.fetchall())
    
# Отримуємо список завдань, що не мають опису
def quest12():
    cur.execute("SELECT * FROM tasks WHERE description IS NULL OR description = ''")
    print(cur.fetchall())

# Отримуємо користувачів та іх завдання у стутсі "in progress"
def quest13():
    cur.execute("SELECT u.fullname, t.title FROM users u INNER JOIN tasks t ON u.id = t.user_id INNER JOIN status s ON t.status_id = s.id WHERE s.name = 'in progress'")
    print(cur.fetchall())
    
# Отримуємо користувачів та кількість їх завдань використовуючи LEFT JOIN
def quest14():
    cur.execute("SELECT u.fullname, COUNT(t.id) as total_tasks FROM users u LEFT JOIN tasks t ON u.id = t.user_id GROUP BY u.fullname")
    print(cur.fetchall())


if __name__ == "__main__":
    create_tables()
    seed_data()
    quest1(3)
    quest2('new')
    quest3(3)
    quest4()
    quest5(3, 'new task', 'qweqweqwe', 2)
    quest6()
    quest7(3)
    quest8()
    quest9(3)
    quest10()
    quest11()
    quest12()
    quest13()
    quest14()
    conn.close()
    