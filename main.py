from pymongo import MongoClient
from pymongo.server_api import ServerApi
from pymongo.errors import PyMongoError, ConnectionFailure

URI = "mongodb+srv://denis_go_it:<password>@cluster0.qwo6l4s.mongodb.net/?appName=Cluster0"

try:
    client = MongoClient(URI, server_api=ServerApi('1'))
    db = client.book
    collection = db.cats  
    
    client.admin.command('ping')
    print("Успішно підключено до Бази Даних")
except ConnectionFailure:
    print("Не вдалося підключитися до сервера!")
    exit()
except Exception as e:
    print(f"Виникла помилка: {e}")
    exit()

def read_all():
    try:
        cats = list(collection.find()) 
        if not cats:
            print("\nКолекція порожня.")
            return

        print("\nСписок усіх котів:")
        for cat in cats:
            print(cat)
    except PyMongoError as e:
        print(f"Помилка при читанні даних: {e}")

def read_by_name(name):
    try:
        cat = collection.find_one({"name": name})
        if cat:
            print(f"\n Знайдено кота: {cat}")
        else:
            print(f"\n Кота з ім'ям {name} не знайдено")
    except PyMongoError as e:
        print(f"Помилка пошуку: {e}")

def update_age(name, new_age):
    try:
        result = collection.update_one({"name": name}, {"$set": {"age": int(new_age)}})
        if result.modified_count > 0:
            print(f"\nВік кота {name} оновлено на {new_age}")
        else:
            print(f"\nКота {name} не знайдено або вік не змінився")
    except PyMongoError as e:
        print(f"Помилка оновлення: {e}")
    except ValueError:
        print("Помилка: вік має бути числом!")

def add_feature(name, feature):
    try:
        result = collection.update_one({"name": name}, {"$push": {"features": feature}})
        if result.modified_count > 0:
            print(f"\n Характеристику '{feature}' додано до кота {name}")
        else:
            print(f"\n Кота {name} не знайдено")
    except PyMongoError as e:
        print(f"Помилка додавання характеристики: {e}")

def delete_by_name(name): 
    try:
        result = collection.delete_one({"name": name})
        if result.deleted_count > 0:
            print(f"\n Кота {name} видалено")
        else:
            print(f"\n Кота {name} не знайдено")
    except PyMongoError as e:
        print(f"Помилка видалення: {e}")
        
def delete_all():
    try:
        result = collection.delete_many({})
        print(f"\n Видалено записів: {result.deleted_count}")
    except PyMongoError as e:
        print(f"Помилка очищення бази: {e}")

def create_cat(name, age, features):
    try:
        cat_doc = {
            "name": name,
            "age": int(age),
            "features": features.split(',')
        }
        collection.insert_one(cat_doc)
        print(f"\n Кота {name} успішно створено")
    except ValueError:
        print("Помилка: вік має бути числом!")
    except PyMongoError as e:
        print(f"Помилка створення: {e}")

if __name__ == "__main__":
    while True:
        print("\n--- МЕНЮ ---")
        print("1. Показати всіх котів")
        print("2. Знайти кота за ім'ям")
        print("3. Оновити вік кота")
        print("4. Додати характеристику")
        print("5. Видалити кота")
        print("6. Видалити всіх котів")
        print("7. Додати нового кота")
        print("0. Вихід")

        choice = input("Обери дію: ")

        if choice == "1":
            read_all() 
        elif choice == "2":
            name = input("Введи ім'я: ")
            read_by_name(name)
        elif choice == "3":
            name = input("Введи ім'я: ")
            age = input("Введи новий вік: ") 
            update_age(name, age)
        elif choice == "4":
            name = input("Введи ім'я: ")
            feature = input("Введи характеристику: ")
            add_feature(name, feature)
        elif choice == "5":
            name = input("Введи ім'я: ")
            delete_by_name(name)
        elif choice == "6":
            confirm = input("Ти впевнений? (y/n): ")
            if confirm.lower() == 'y':
                delete_all()
        elif choice == "7":
            name = input("Ім'я: ")
            age = input("Вік: ")
            features = input("Характеристики (через кому): ")
            create_cat(name, age, features)
        elif choice == "0":
            break
        else:
            print("Неправильний вибір!")