
import os
import re
import json
import random
import logging
import requests
import feedparser
from datetime import datetime, timezone
from pathlib import Path

# BRAWL STARS NEWS BOT
# Kişisel YouTube Shorts içerik otomasyonu

BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

SOURCES = [
    "https://supercell.com/en/news/",
]

HEADERS = {
    "User-Agent": "BrawlStarsNewsBot/1.0"
}

def clean_text(text):
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", text).strip()

def get_news():
    """RSS kaynaklarından haberleri toplar."""
    news = []

    # RSS kaynakları daha sonra doğrulanmış kaynaklarla genişletilecek.
    rss_sources = [
        "https://www.youtube.com/feeds/videos.xml?channel_id=UCooE9q3d9J7mYx7s7V4u4Jg"
    ]

    for source in rss_sources:
        try:
            feed = feedparser.parse(source)
            for entry in feed.entries[:10]:
                title = clean_text(entry.get("title", ""))
                summary = clean_text(entry.get("summary", ""))

                if title:
                    news.append({
                        "title": title,
                        "summary": summary,
                        "url": entry.get("link", ""),
                        "published": entry.get("published", "")
                    })
        except Exception as error:
            logging.warning("Kaynak okunamadı: %s", error)

    return news

def select_news(news):
    """Başlığı olan haberleri seçer, tekrarları önler."""
    seen = set()
    selected = []

    for item in news:
        key = item["title"].lower()
        if key not in seen and len(item["title"]) > 8:
            seen.add(key)
            selected.append(item)

    return selected[:3]

def create_script(item):
    """Haber için Türkçe Shorts senaryosu oluşturur."""
    title = item["title"]
    summary = item["summary"]

    intro = random.choice([
        "Brawl Stars dünyasında yeni gelişmeler var!",
        "Brawl Stars oyuncularının dikkatine!",
        "Brawl Stars gündeminden önemli bir haberle karşınızdayız!"
    ])

    cta = random.choice([
        "Brawl Stars haberlerini kaçırmamak için beğenmeyi ve abone olmayı unutma!",
        "Bu tarz Brawl Stars içerikleri için videoyu beğen, kanala abone ol!",
        "Güncel Brawl Stars haberleri için bizi takip etmeyi unutma!"
    ])

    script = f"""
{intro}

Bugünün önemli gelişmesi şu:
{title}

{summary}

{cta}
""".strip()

    return script

def save_content(item, script):
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    data = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "title": item["title"],
        "source_url": item["url"],
        "script": script,
        "status": "draft"
    }

    filename = OUTPUT_DIR / f"news_{timestamp}.json"

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

    logging.info("Taslak kaydedildi: %s", filename)

def main():
    logging.info("Brawl Stars News Bot başlatıldı.")

    news = get_news()

    if not news:
        logging.warning("Yeni haber bulunamadı.")
        return

    selected = select_news(news)

    for item in selected:
        script = create_script(item)
        save_content(item, script)

    logging.info("İşlem tamamlandı. Bulunan haber: %s", len(selected))

if __name__ == "__main__":
    main()
