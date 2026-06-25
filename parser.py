import re
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}


def normalize(text):
    text = text.lower()
    vowels = "аеёиоуыэюя"

    result = ""

    for ch in text:
        if ch not in vowels:
            result += ch

    return result


def is_match(artist, title):

    artist_words = artist.split()
    title_words = re.findall(r"[а-яёa-z]+", title.lower())

    artist_words = [normalize(word) for word in artist_words]
    title_words = [normalize(word) for word in title_words]

    return all(word in title_words for word in artist_words)


def find_concerts(artists):

    concerts = []
    found_urls = set()

    for page in range(1, 12):

        print(f"Проверяю страницу {page}")

        if page == 1:
            url = "https://www.ticketpro.by/bilety-na-koncert/"
        else:
            url = f"https://www.ticketpro.by/bilety-na-koncert/?page={page}"

        response = requests.get(url, headers=HEADERS)

        if response.status_code != 200:
            continue

        soup = BeautifulSoup(response.text, "lxml")

        cards = soup.find_all("div", class_="event-box")

        for card in cards:

            title_div = card.find("div", class_="event-box__title")

            if title_div is None:
                continue

            title = title_div.get_text(strip=True)

            for artist in artists:

                if is_match(artist, title):

                    link_tag = card.find("a", class_="event-box__img")

                    if link_tag is None:
                        continue

                    href = link_tag.get("href")

                    if href.startswith("/"):
                        href = "https://www.ticketpro.by" + href

                    if href in found_urls:
                        continue

                    found_urls.add(href)

                    date_div = card.find("div", class_="event-box__date")
                    place_div = card.find("div", class_="event-box__place")

                    date = ""
                    place = ""

                    if date_div:
                        date = date_div.get_text(" ", strip=True)

                    if place_div:
                        place = place_div.get_text(" ", strip=True)

                    concerts.append({
                        "artist": artist,
                        "title": title,
                        "date": date,
                        "place": place,
                        "url": href
                    })

    return concerts