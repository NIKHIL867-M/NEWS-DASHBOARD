import feedparser
from bs4 import BeautifulSoup
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from datetime import datetime

og_image_cache = {}

session = requests.Session()
retry_strategy = Retry(
    total=3,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"],
    backoff_factor=1
)
adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("https://", adapter)
session.mount("http://", adapter)

def extract_og_image(url):
    if url in og_image_cache:
        return og_image_cache[url]
    try:
        resp = session.get(url, timeout=15, verify=True)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, 'html.parser')
            og_image = soup.find('meta', property='og:image')
            if og_image and og_image.get('content'):
                og_image_cache[url] = og_image['content']
                return og_image['content']
    except Exception as e:
        print(f"OG image error for {url}: {e}")
    og_image_cache[url] = ""
    return ""

def parse_pub_date(pub_date):
    for fmt in ["%a, %d %b %Y %H:%M:%S %z", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d %H:%M:%S"]:
        try:
            return datetime.strptime(pub_date, fmt)
        except Exception:
            continue
    return None

def fetch_all_feeds(feed_urls, target_date=None):
    articles = []
    for url in feed_urls:
        try:
            feed = feedparser.parse(url)
        except Exception as e:
            print(f"Failed to fetch or parse feed {url}: {e}")
            continue
        for entry in feed.entries:
            image_url = ""
            video_url = ""
            pub_date = entry.get("published", entry.get("pubDate", ""))

            # Extract image/video media
            if 'media_content' in entry and len(entry.media_content) > 0:
                for media in entry.media_content:
                    if media.get('type', '').startswith('image'):
                        image_url = media.get('url', "") or image_url
                    elif media.get('type', '').startswith('video'):
                        video_url = media.get('url', "") or video_url
            if not image_url and 'enclosures' in entry and len(entry.enclosures) > 0:
                for enclosure in entry.enclosures:
                    if enclosure.get('type', '').startswith('image'):
                        image_url = enclosure.get('url', "") or image_url
                    elif enclosure.get('type', '').startswith('video'):
                        video_url = enclosure.get('url', "") or video_url
            if not image_url and 'image' in entry:
                image_url = entry.image.get('href', "")

            raw_summary = entry.get("summary", "")
            soup = BeautifulSoup(raw_summary, "html.parser")
            clean_summary = soup.get_text()
            if len(clean_summary) > 300:
                clean_summary = clean_summary[:300].rsplit(' ', 1)[0] + "..."

            # Extract video from embedded iframe/video tags
            if not video_url:
                iframe = soup.find("iframe")
                if iframe and iframe.has_attr("src"):
                    video_url = iframe["src"]
                    if "youtube.com/embed/" in video_url:
                        video_url = video_url.replace("youtube.com/embed/", "youtube.com/watch?v=")
            if not video_url:
                video_tag = soup.find("video")
                if video_tag:
                    source = video_tag.find("source")
                    if source and source.has_attr("src"):
                        video_url = source["src"]
                    elif video_tag.has_attr("src"):
                        video_url = video_tag["src"]

            # Open Graph fallback
            if not image_url and entry.get("link"):
                image_url = extract_og_image(entry.get("link"))

            # Final fallback
            if not image_url:
                image_url = "https://via.placeholder.com/400x225?text=No+Image"

            # Date filtering if target_date is specified
            if target_date and pub_date:
                art_date = parse_pub_date(pub_date)
                if art_date is None or art_date.date() != target_date.date():
                    continue

            title = entry.get("title", "No Title")
            link = entry.get("link", "#")
            user = entry.get("source", {}).get("title", "RSS News") if "source" in entry else "RSS News"

            articles.append({
                "title": title,
                "user": user,
                "image": image_url,
                "video": video_url,
                "url": link,
                "likes": 0,
                "comments": 0,
                "caption": clean_summary,
                "summary": clean_summary,
                "type": "video" if video_url else "image",
                "pubDate": pub_date
            })

    return articles
