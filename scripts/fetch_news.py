
import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

FEEDS = [
    {
        "name": "LiveLaw",
        "url": "https://www.livelaw.in/google_feeds.xml",
        "category": "Courts"
    },
    {
        "name": "Bar & Bench",
        "url": "https://www.barandbench.com/feed",
        "category": "Legal News"
    },
    {
        "name": "SEBI",
        "url": "https://www.sebi.gov.in/sebirss.xml",
        "category": "Corporate Law"
    },
    {
        "name": "RBI",
        "url": "https://rbi.org.in/pressreleases_rss.xml",
        "category": "Finance & Regulation"
    }
]

def get_text(element, names):
    for name in names:
        found = element.find(name)
        if found is not None and found.text:
            return found.text.strip()

    return ""

def fetch_feed(feed):
    articles = []

    request = urllib.request.Request(
        feed["url"],
        headers={"User-Agent": "NewsDogLegalNews/1.0"}
    )

    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            xml_data = response.read()

        root = ET.fromstring(xml_data)

        for item in root.iter():
            if item.tag.split("}")[-1] not in ("item", "entry"):
                continue

            title = get_text(item, ["title"])
            link = get_text(item, ["link", "guid"])
            description = get_text(
                item,
                ["description", "summary", "content"]
            )

            if not link:
                for child in item:
                    if child.tag.split("}")[-1] == "link":
                        link = child.attrib.get("href", "")
                        if link:
                            break

            if not title or not link:
                continue

            published = get_text(
                item,
                ["pubDate", "published", "updated"]
            )

            try:
                date = parsedate_to_datetime(published)
                published = date.isoformat()
            except Exception:
                published = published or ""

            articles.append({
                "title": title,
                "description": description[:500],
                "link": link,
                "source": feed["name"],
                "category": feed["category"],
                "published": published
            })

    except Exception as error:
        print("Feed error:", feed["name"], str(error))

    return articles

all_news = []

for feed in FEEDS:
    print("Checking:", feed["name"])
    all_news.extend(fetch_feed(feed))

# Remove duplicate links
unique = {}
for article in all_news:
    unique[article["link"]] = article

all_news = list(unique.values())

# Newest articles first
all_news.sort(
    key=lambda x: x["published"],
    reverse=True
)

all_news = all_news[:100]

output = {
    "updated": datetime.now(timezone.utc).isoformat(),
    "count": len(all_news),
    "articles": all_news
}

with open("news.json", "w", encoding="utf-8") as file:
    json.dump(output, file, ensure_ascii=False, indent=2)

print("NewsDog updated:", len(all_news), "articles")
