import pytest
import os
import sqlite3

# 1. Функция возвращающая длину строки
def get_string_length(s):
    return len(s)

# 2. Функция сохраняющая строку в файл
def save_string_to_file(content, file_path):
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)

# 3. Функции для работы с БД 
def save_strings_to_db(strings_list, db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS strings (id INTEGER PRIMARY KEY, content TEXT)")
    for s in strings_list:
        cursor.execute("INSERT INTO strings (content) VALUES (?)", (s,))
    conn.commit()
    conn.close()

def get_all_strings_from_db(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT content FROM strings")
    result = [row[0] for row in cursor.fetchall()]
    conn.close()
    return result


#Тесты с фикстурами 

# 1. Тесты на длину строки 
@pytest.mark.parametrize("text, expected", [
    ("", 0),
    ("hello", 5),
    ("привет мир", 10), 
    ("   ", 3),
    ("\n\t\r", 3),
    ("многострочная\nстрока с пробелами   ", 27),
])
def test_string_length(text, expected):
    assert get_string_length(text) == expected


# 2. Тесты на сохранение в файл (использую встроенную фикстуру tmp_path)
def test_save_to_file(tmp_path):
    # tmp_path — это временная папка, pytest сам её очистит
    file = tmp_path / "myfile.txt"
    
    content = "какой то текст\nс переносами и пробелами   "
    save_string_to_file(content, str(file))
    
    assert file.read_text(encoding="utf-8") == content

def test_save_empty_file(tmp_path):
    file = tmp_path / "empty.txt"
    save_string_to_file("", str(file))
    assert file.read_text() == ""

def test_save_in_subfolder(tmp_path):
    file = tmp_path / "папка" / "вложенная" / "file.txt"  # кириллица в пути по приколу
    save_string_to_file("работает", str(file))
    assert file.exists()


# 3. Фикстура для SQLite (новая чистая БД для каждого теста)
@pytest.fixture(scope="function")
def temp_db(tmp_path):
    db_file = tmp_path / "test.db"
    db_path = str(db_file)
    
    # создаёт пустую БД с таблицей
    conn = sqlite3.connect(db_path)
    conn.execute("CREATE TABLE strings (id INTEGER PRIMARY KEY, content TEXT)")
    conn.commit()
    conn.close()
    
    yield db_path  # отдаём путь тесту
    
    # после теста файл удалится сам вместе с tmp_path, но на всякий
    if os.path.exists(db_path):
        os.remove(db_path)


def test_save_and_read_db(temp_db):
    data = ["первая строка", "", "   пробелы   ", "многострочка\nс кириллицей"]
    
    save_strings_to_db(data, temp_db)
    
    result = get_all_strings_from_db(temp_db)
    assert result == data


def test_db_clean_between_tests(temp_db):
    # в начале должно быть пусто
    assert get_all_strings_from_db(temp_db) == []
    
    # добавляем что-то
    save_strings_to_db(["временная запись"], temp_db)
    assert get_all_strings_from_db(temp_db) == ["временная запись"]
    
    # следующий тест увидит чистую БД благодаря фикстуре 



    
# КТ-3 API Petstore 

import requests

# Базовый класс для всех запросов
class BaseRequest:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")

    def get(self, endpoint):
        return requests.get(f"{self.base_url}{endpoint}")

    def post(self, endpoint, json=None):
        return requests.post(f"{self.base_url}{endpoint}", json=json)

    def put(self, endpoint, json=None):
        return requests.put(f"{self.base_url}{endpoint}", json=json)

    def delete(self, endpoint):
        return requests.delete(f"{self.base_url}{endpoint}")


# Работа с пользователями 
class UserRequests(BaseRequest):
    def __init__(self):
        super().__init__("https://petstore.swagger.io/v2")

    def create_user(self, data):        # создать
        return self.post("/user", json=data)

    def get_user(self, username):       # получить
        return self.get(f"/user/{username}")

    def update_user(self, username, data):  # обновить
        return self.put(f"/user/{username}", json=data)

    def delete_user(self, username):    # удалить
        return self.delete(f"/user/{username}")


# Работа с магазином 
class StoreRequests(BaseRequest):
    def __init__(self):
        super().__init__("https://petstore.swagger.io/v2")

    def place_order(self, data):        # создать заказ
        return self.post("/store/order", json=data)

    def get_order(self, order_id):      # получить заказ
        return self.get(f"/store/order/{order_id}")

    def delete_order(self, order_id):   # удалить заказ
        return self.delete(f"/store/order/{order_id}")

    def get_inventory(self):            # получить инвентарь
        return self.get("/store/inventory")


# Пример, как это работает 
if __name__ == "__main__":
    user = UserRequests()
    store = StoreRequests()

    # тестовый юзер
    new_user = {
        "id": 777,
        "username": "student2025",
        "firstName": "Студент",
        "email": "student@test.ru",
        "password": "123",
        "phone": "89111111111",
        "userStatus": 0
    }

    print("Создаю юзера...")
    print(user.create_user(new_user).status_code)

    print("Получаю юзера...")
    print(user.get_user("student2025").json())

    print("Обновляю юзера...")
    user.update_user("student2025", {**new_user, "firstName": "НовыйСтудент"})
    print("Готово")

    print("Удаляю юзера...")
    print(user.delete_user("student2025").status_code)

    # тестовый заказ
    order = {
        "id": 555,
        "petId": 1,
        "quantity": 5,
        "shipDate": "2025-12-17T12:00:00.000Z",
        "status": "placed",
        "complete": True
    }

    print("Создаю заказ...")
    print(store.place_order(order).status_code)

    print("Получаю заказ...")
    print(store.get_order(555).json())

    print("Инвентарь:")
    print(store.get_inventory().json())

    print("Удаляю заказ...")
    print(store.delete_order(555).status_code)