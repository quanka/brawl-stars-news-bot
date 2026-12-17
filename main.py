
import os
import json
import hashlib
import requests
import feedparser
from datetime import datetime, timezone

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Brawl Stars haber kaynakları
FEEDS = [
    "https://supercell.com/en/games/brawlstars/blog/feed/",
    "https://www.youtube.com/feeds/videos.xml?channel_id=UCooVYzDxdwTtGYAkcPmOgOw",
    "https://www.reddit.com/r/Brawlstars/new/.rss"
]

HEADERS = {
    "User-Agent": "BrawlStarsShortsBot/1.0"
}

def get_news():
    news = []

    for url in FEEDS:
        try:
            response = requests.get(
                url,
                headers=HEADERS,
                timeout=20
            )
            response.raise_for_status()

            feed = feedparser.parse(response.content)

            for entry in feed.entries[:8]:
                title = entry.get("title", "").strip()
                summary = entry.get("summary", "").strip()
                link = entry.get("link", "")

                if not title:
                    continue

                news.append({
                    "title": title,
                    "summary": summary[:1200],
                    "link": link,
                    "source": url
                })

        except Exception as error:
            print(f"Kaynak okunamadı: {url}")
            print(error)

    unique = {}
    for item in news:
        key = hashlib.md5(
            item["title"].lower().encode("utf-8")
        ).hexdigest()
        unique[key] = item

    return list(unique.values())


def make_script(item):
    title = item["title"]
    summary = item["summary"]
    link = item["link"]

    return {
        "title": title,
        "source_link": link,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "scenes": [
            {
                "duration": 4,
                "visual": "Brawl Stars evreninde hareketli, renkli bir arena. Kamera hızla sahneye yaklaşır.",
                "narration": "Brawl Stars dünyasında yeni bir gelişme var!"
            },
            {
                "duration": 5,
                "visual": "Karakterler büyük bir haber ekranına bakıyor. Ekranda haber başlığı beliriyor.",
                "narration": title
            },
            {
                "duration": 6,
                "visual": "Haberle ilgili çizgi film tarzında bir olay sahnesi. Karakterlerin tepkileri ve kamera hareketleri.",
                "narration": summary[:350] if summary else "Bu gelişmenin ayrıntıları merak uyandırıyor."
            },
            {
                "duration": 4,
                "visual": "Brawl Stars temalı kapanış sahnesi. Karakterler kameraya dönüyor.",
                "narration": "Böyle haberlerin devamı için videoyu beğenmeyi ve abone olmayı unutma!"
            }
        ]
    }


def main():
    print("Brawl Stars haberleri taranıyor...")

    news = get_news()

    if not news:
        print("Yeni haber bulunamadı.")
        return

    scripts = []

    for item in news[:5]:
        print("Haber:", item["title"])
        scripts.append(make_script(item))

    output_file = os.path.join(
        OUTPUT_DIR,
        "scripts.json"
    )

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            scripts,
            file,
            ensure_ascii=False,
            indent=2
        )

    print(f"{len(scripts)} senaryo hazırlandı.")


if __name__ == "__main__":
    main()
