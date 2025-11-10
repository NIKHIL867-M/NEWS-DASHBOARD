from apscheduler.schedulers.background import BackgroundScheduler
from feeds import fetch_all_feeds
import config
import threading
import traceback

latest_articles = []

def update_articles():
    """
    Fetches latest articles from configured feeds and updates the global cache.
    Drops all errors and logs exceptions.
    """
    global latest_articles
    try:
        print("Fetching latest news feeds...")
        latest_articles = fetch_all_feeds(config.FEED_URLS)
        print(f"Fetched {len(latest_articles)} articles.")
    except Exception:
        print("Exception occurred during news fetching:")
        traceback.print_exc()

def start_scheduler():
    """
    Starts the BackgroundScheduler to run update_articles every 10 minutes,
    and triggers an immediate fetch on a separate daemon thread.
    """
    scheduler = BackgroundScheduler()
    scheduler.add_job(update_articles, 'interval', minutes=10)
    # Run update_articles once immediately in another thread to avoid blocking startup
    threading.Thread(target=update_articles, daemon=True).start()
    scheduler.start()
