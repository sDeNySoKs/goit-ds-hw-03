import json
import requests
from bs4 import BeautifulSoup
from pymongo import MongoClient
from pymongo.server_api import ServerApi

BASE_URL = "http://quotes.toscrape.com"
# Видалив свій пароль
MONGO_URI = "mongodb+srv://denis_go_it:<password>@cluster0.qwo6l4s.mongodb.net/?appName=Cluster0"

def get_quotes_and_authors():
    quotes_data = []
    authors_urls = set()

    page = 1
    while True:
        print(f"Скрапінг сторінки {page}...")
        response = requests.get(f"{BASE_URL}/page/{page}/")
        soup = BeautifulSoup(response.text, "html.parser")

        quotes = soup.find_all("div", class_="quote")

        for quote in quotes:
            text = quote.find("span", class_="text").get_text()
            author = quote.find("small", class_="author").get_text()
            tags = [tag.get_text() for tag in quote.find_all("a", class_="tag")]

            quotes_data.append({
                "tags": tags,
                "author": author,
                "quote": text
            })

            author_link = quote.find("a")["href"]
            authors_urls.add(author_link)

        next_btn = soup.find("li", class_="next")
        if not next_btn:
            break
        page += 1

    return quotes_data, list(authors_urls)

def get_authors_details(authors_urls):
    authors_data = []
    print(f"Знайдено унікальних авторів: {len(authors_urls)}. Починаємо збір біографій")

    for url in authors_urls:
        full_url = BASE_URL + url
        response = requests.get(full_url)
        soup = BeautifulSoup(response.text, "html.parser")

        fullname = soup.find("h3", class_="author-title").get_text().strip()
        born_date = soup.find("span", class_="author-born-date").get_text().strip()
        born_location = soup.find("span", class_="author-born-location").get_text().strip()
        description = soup.find("div", class_="author-description").get_text().strip()

        authors_data.append({
            "fullname": fullname,
            "born_date": born_date,
            "born_location": born_location,
            "description": description
        })

        print(f"Оброблено автора: {fullname}")

    return authors_data

def save_to_json(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Дані збережено у файл {filename}")

def upload_to_mongo(quotes, authors):
    try:
        client = MongoClient(MONGO_URI, server_api=ServerApi('1'))
        db = client.homework

        if quotes:
            db.quotes.drop()
            db.quotes.insert_many(quotes)
            print(f"Успішно завантажено {len(quotes)} цитат у колекцію 'quotes'")

        if authors:
            db.authors.drop()
            db.authors.insert_many(authors)
            print(f"Успішно завантажено {len(authors)} авторів у колецію 'authors'")

    except Exception as e:
        print(f"Помилка при роботі з MongoDB: {e}")

if __name__ == "__main__":
    quotes, authors_links = get_quotes_and_authors()

    authors = get_authors_details(authors_links)

    save_to_json("quotes.json", quotes)
    save_to_json("authors.json", authors)

    upload_to_mongo(quotes, authors)