import psycopg2



# ============================================================
# ФУНКЦИЯ 1: Создать таблицы в базе данных
# ============================================================
def create_db(conn):
    with conn.cursor() as cur:
        # Удаляем старые таблицы ф(если есть)
        cur.execute("DROP TABLE IF EXISTS phone CASCADE;")
        cur.execute("DROP TABLE IF EXISTS client CASCADE;")

        # Создаём таблицу клиентов
        # id - уникальный номер (создаётся автоматически)
        # first_name - имя
        # last_name - фамилия
        # email - почта (уникальная)
        cur.execute("""
            CREATE TABLE client (
                id SERIAL PRIMARY KEY,
                first_name VARCHAR(60) NOT NULL,
                last_name VARCHAR(60) NOT NULL,
                email VARCHAR(80) UNIQUE NOT NULL
            );
        """)

        # Создаём таблицу телефонов
        # client_id - ссылка на клиента из таблицы client
        # phone - номер телефона
        cur.execute("""
            CREATE TABLE phone (
                id SERIAL PRIMARY KEY,
                client_id INTEGER NOT NULL REFERENCES client(id),
                phone VARCHAR(20) NOT NULL
            );
        """)

        conn.commit()  # Сохраняем изменения
        print("✅ Таблицы созданы!")


# ============================================================
# ФУНКЦИЯ 2: Добавить нового клиента
# ============================================================
def add_client(conn, first_name, last_name, email, phones=None):
    with conn.cursor() as cur:
        # Добавляем клиента в таблицу
        cur.execute("""
            INSERT INTO client (first_name, last_name, email)
            VALUES (%s, %s, %s)
            RETURNING id;
        """, (first_name, last_name, email))

        # Получаем ID нового клиента
        client_id = cur.fetchone()[0]

        # Если есть телефоны - добавляем
        if phones:
            for phone in phones:
                cur.execute("""
                    INSERT INTO phone (client_id, phone)
                    VALUES (%s, %s);
                """, (client_id, phone))

        conn.commit()
        print(f"✅ Клиент {first_name} {last_name} добавлен (ID: {client_id})")
        return client_id


# ============================================================
# ФУНКЦИЯ 3: Добавить телефон клиенту
# ============================================================
def add_phone(conn, client_id, phone):
    with conn.cursor() as cur:
        # Добавляем телефон
        cur.execute("""
            INSERT INTO phone (client_id, phone)
            VALUES (%s, %s);
        """, (client_id, phone))

        conn.commit()
        print(f"✅ Телефон {phone} добавлен клиенту {client_id}")


# ============================================================
# ФУНКЦИЯ 4: Изменить данные клиента
# ============================================================
def change_client(conn, client_id, first_name=None, last_name=None, email=None):
    with conn.cursor() as cur:
        # Если нужно изменить имя
        if first_name:
            cur.execute("""
                UPDATE client SET first_name = %s WHERE id = %s;
            """, (first_name, client_id))

        # Если нужно изменить фамилию
        if last_name:
            cur.execute("""
                UPDATE client SET last_name = %s WHERE id = %s;
            """, (last_name, client_id))

        # Если нужно изменить email
        if email:
            cur.execute("""
                UPDATE client SET email = %s WHERE id = %s;
            """, (email, client_id))

        conn.commit()
        print(f"✅ Данные клиента {client_id} обновлены")


# ============================================================
# ФУНКЦИЯ 5: Удалить телефон
# ============================================================
def delete_phone(conn, client_id, phone):
    with conn.cursor() as cur:
        cur.execute("""
            DELETE FROM phone 
            WHERE client_id = %s AND phone = %s;
        """, (client_id, phone))

        conn.commit()
        print(f"✅ Телефон {phone} удалён")


# ============================================================
# ФУНКЦИЯ 6: Удалить клиента
# ============================================================
def delete_client(conn, client_id):
    with conn.cursor() as cur:
        # CASCADE - автоматически удалит все телефоны клиента
        cur.execute("""
            DELETE FROM client WHERE id = %s CASCADE;
        """, (client_id,))

        conn.commit()
        print(f"✅ Клиент {client_id} удалён")


# ============================================================
# ФУНКЦИЯ 7: Найти клиента
# ============================================================
def find_client(conn, first_name=None, last_name=None, email=None, phone=None):
    with conn.cursor() as cur:
        # Базовый запрос
        query = """
            SELECT c.id, c.first_name, c.last_name, c.email, p.phone
            FROM client c
            LEFT JOIN phone p ON c.id = p.client_id
            WHERE 1=1
        """

        # Добавляем условия поиска
        if first_name:
            query += f" AND c.first_name ILIKE '%{first_name}%'"
        if last_name:
            query += f" AND c.last_name ILIKE '%{last_name}%'"
        if email:
            query += f" AND c.email ILIKE '%{email}%'"
        if phone:
            query += f" AND p.phone ILIKE '%{phone}%'"

        cur.execute(query)
        results = cur.fetchall()

        # Показываем результаты
        if results:
            print(f"\n🔍 Найдено: {len(results)} записей")
            for row in results:
                print(f"ID: {row[0]}, Имя: {row[1]} {row[2]}, Email: {row[3]}, Телефон: {row[4]}")
        else:
            print("❌ Ничего не найдено")

        return results


# ============================================================
# ГЛАВНАЯ ПРОГРАММА (здесь тестируем все функции)
# ============================================================
if __name__ == '__main__':

    # Подключаемся к базе данных
    conn = psycopg2.connect(
        database="postgres",
        user="postgres",
        password="29062008",
        host="localhost",
        port="5432"
    )

    print(" Подключение к БД успешно!\n")

    try:
        # 1. Создаём таблицы
        create_db(conn)

        # 2. Добавляем клиентов
        print("\n--- ДОБАВЛЕНИЕ КЛИЕНТОВ ---")
        id1 = add_client(conn, "Иван", "Иванов", "ivan@mail.ru", ["+79991112233"])
        id2 = add_client(conn, "Петр", "Петров", "petr@mail.ru", ["+79994445566", "+79997778899"])
        id3 = add_client(conn, "Мария", "Сидорова", "maria@mail.ru")  # без телефона

        # 3. Добавляем телефон Марии
        print("\n--- ДОБАВЛЕНИЕ ТЕЛЕФОНА ---")
        add_phone(conn, id3, "+79990001122")

        # 4. Меняем данные Ивана
        print("\n--- ИЗМЕНЕНИЕ ДАННЫХ ---")
        change_client(conn, id1, first_name="ИванНовый", email="ivannew@mail.ru")

        # 5. Ищем клиентов
        print("\n--- ПОИСК ---")
        find_client(conn, first_name="Иван")
        find_client(conn, phone="+79994445566")

        # 6. Удаляем телефон
        print("\n--- УДАЛЕНИЕ ТЕЛЕФОНА ---")
        delete_phone(conn, id2, "+79997778899")

        # 7. Удаляем клиента
        print("\n--- УДАЛЕНИЕ КЛИЕНТА ---")
        delete_client(conn, id2)

        print("\n🎉 ВСЕ ОПЕРАЦИИ ВЫПОЛНЕНЫ!")

    except Exception as e:
        print(f"❌ Ошибка: {e}")

    finally:
        conn.close()
        print("\n🔌 Отключение от БД")

