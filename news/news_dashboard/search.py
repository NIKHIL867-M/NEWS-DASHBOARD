def filter_articles(articles, keyword):
    """
    Filter articles by keyword in title, summary or caption.
    Args:
        articles (list): List of article dicts.
        keyword (str): Search keyword.
    Returns:
        list: Filtered list of articles.
    """
    if not keyword:
        return articles

    keyword = keyword.strip().lower()
    filtered = []
    for article in articles:
        title = article.get('title', '').lower()
        summary = article.get('summary', '') or article.get('caption', '')
        summary = summary.lower()
        if keyword in title or keyword in summary:
            filtered.append(article)
    return filtered
