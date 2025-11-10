from flask import Flask, render_template, request
from models import db
from feeds import fetch_all_feeds
from categorize import categorize_headlines
from search import filter_articles
import config
from scheduler import start_scheduler, latest_articles
from trending_api import trending_bp
import traceback

app = Flask(__name__)
app.secret_key = "your_secret_key_here"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Register the trending blueprint for category/trending APIs
app.register_blueprint(trending_bp, url_prefix='/trending')

def safe_fetch_articles():
    global latest_articles
    if not latest_articles:
        try:
            latest_articles = fetch_all_feeds(config.FEED_URLS)
        except Exception:
            print("Exception occurred fetching articles:")
            traceback.print_exc()
    use_articles = latest_articles
    for article in use_articles:
        if 'category' not in article:
            article['category'] = categorize_headlines(
                article.get('title', ''), 
                article.get('summary', article.get('caption', ''))
            )
    return use_articles

@app.route("/", methods=['GET', 'POST'])
def dashboard():
    keyword = request.form.get("keyword", "")
    selected_category = request.args.get("category", None)

    articles = safe_fetch_articles()
    if keyword:
        articles = filter_articles(articles, keyword)
    if selected_category:
        articles = [a for a in articles if a.get('category', '').lower() == selected_category.lower()]
    all_categories = sorted({art.get('category', 'Other').title() for art in articles})
    return render_template(
        "dashboard.html",
        articles=articles,
        keyword=keyword,
        categories=all_categories,
        selected_category=selected_category
    )

@app.route("/category/<category_name>")
def category_page(category_name):
    articles = safe_fetch_articles()
    category_articles = [a for a in articles if a.get('category', '').lower() == category_name.lower()]
    return render_template("category.html", articles=category_articles, category=category_name.title())

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    start_scheduler()
    app.run(debug=True)
