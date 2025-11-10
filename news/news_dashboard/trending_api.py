from flask import Blueprint, jsonify, request, render_template, current_app as app
import requests
import feedparser
from bs4 import BeautifulSoup
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta

load_dotenv()
trending_bp = Blueprint('trending', __name__)

PAGE_SIZE = 10

# Define your RSS_FEEDS per category (can move to config)
RSS_FEEDS = {
    "worldnews": "https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en",
    "technology": "https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml",
    "sports": "https://www.espn.com/espn/rss/news",
    "politics": "http://feeds.bbci.co.uk/news/politics/rss.xml",
    "science": "https://www.sciencedaily.com/rss/top/science.xml",
    "finance": "https://www.investing.com/rss/news_25.rss",
    "entertainment": "https://www.etonline.com/news/rss"
}

PLACEHOLDER_IMAGE = "https://via.placeholder.com/400x225?text=No+Image"

# User preference data store (simple in-memory for now)
user_data = {}


def fetch_rss_news(category=None, page=1):
    if not category or category not in RSS_FEEDS:
        return []
    feed_url = RSS_FEEDS[category]
    parsed_feed = feedparser.parse(feed_url)
    articles = []
    start = (page - 1) * PAGE_SIZE
    end = start + PAGE_SIZE
    entries = parsed_feed.entries[start:end]
    for entry in entries:
        # Similar extraction logic as in feeds.py can be added here
        image, video = extract_media_from_entry(entry)
        raw_summary = entry.get("summary", "")
        clean_summary = BeautifulSoup(raw_summary, "html.parser").get_text()
        if len(clean_summary) > 300:
            clean_summary = clean_summary[:300].rsplit(' ', 1)[0] + "..."

        articles.append({
            "title": entry.get("title", "No Title"),
            "user": entry.get("source", "RSS News"),
            "image": image or PLACEHOLDER_IMAGE,
            "video": video or "",
            "url": entry.get("link", "#"),
            "likes": 0,
            "comments": 0,
            "caption": clean_summary,
            "type": "video" if video else "image",
            "source": "RSS"
        })
    return articles


def extract_media_from_entry(entry):
    image = None
    video = None
    if 'media_content' in entry and entry.media_content:
        for media in entry.media_content:
            if 'image' in media.get('type', ''):
                image = media.get('url') or image
            elif 'video' in media.get('type', ''):
                video = media.get('url') or video
    if not image and 'enclosures' in entry and entry.enclosures:
        for enc in entry.enclosures:
            if 'image' in enc.get('type', ''):
                image = enc.get('url') or image
            elif 'video' in enc.get('type', ''):
                video = enc.get('url') or video
    if not image and 'image' in entry:
        image = getattr(entry.image, 'href', None)
    if not image and entry.get("link", ""):
        image = PLACEHOLDER_IMAGE  # Optional: more OG fallback can be done here
    return image, video


@trending_bp.route("/")
def home():
    return render_template("trending.html")


@trending_bp.route("/api/trending", methods=["GET"])
def api_trending():
    user_id = request.args.get("user_id")
    page = request.args.get("page", 1, type=int)
    category = request.args.get("category")
    articles = fetch_rss_news(category, page)
    if user_id:
        articles = personalize_feed(user_id, articles)
    app.logger.info(f"Returning {len(articles)} articles for page {page} and category '{category}'")
    return jsonify(articles=articles, page=page)


@trending_bp.route("/api/user/like", methods=["POST"])
def api_user_like():
    data = request.json
    user_id = data.get("user_id")
    source = data.get("source")
    if not user_id or not source:
        return jsonify({"error": "user_id and source required"}), 400
    prefs = user_data.setdefault(user_id, {}).setdefault("source_preference", {})
    prefs[source] = prefs.get(source, 0) + 1
    return jsonify({"message": "Preference updated", "preferences": prefs})


@trending_bp.route("/api/user/view", methods=["POST"])
def api_user_view():
    data = request.json
    user_id = data.get("user_id")
    article_url = data.get("article_url")
    if not user_id or not article_url:
        return jsonify({"error": "user_id and article_url required"}), 400
    viewed = user_data.setdefault(user_id, {}).setdefault("viewed", set())
    viewed.add(article_url)
    return jsonify({"message": "View recorded", "viewed_count": len(viewed)})


def personalize_feed(user_id, articles):
    prefs = user_data.get(user_id, {}).get("source_preference", {})
    if not prefs:
        return articles
    scored = [(prefs.get(article.get("user", ""), 0), article) for article in articles]
    scored.sort(key=lambda x: x[0], reverse=True)
    return [a for _, a in scored]
