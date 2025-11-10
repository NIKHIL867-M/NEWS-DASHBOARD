import json
import os

def load_category_keywords(filepath=None):
    """
    Loads category keywords dictionary from a JSON file.
    Args:
        filepath (str): Path to JSON file with category-keywords mapping.
    Returns:
        dict: category keywords mapping, or empty dict on failure.
    """
    if filepath is None:
        filepath = os.path.join("data", "categories.json")
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            category_keywords = json.load(f)
        # Normalize keywords to lowercase for consistent matching
        category_keywords = {cat: [kw.lower() for kw in kws] for cat, kws in category_keywords.items()}
        return category_keywords
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error loading category keywords from {filepath}: {e}")
        return {}

category_keywords = load_category_keywords()

def categorize_headlines(title, summary):
    """
    Categorizes an article based on its title and summary by matching keywords.
    Args:
        title (str): Article title.
        summary (str): Article summary.
    Returns:
        str: Category name matched or "Other" if none found.
    """
    text = (title or "") + " " + (summary or "")
    text = text.lower()
    for category, keywords in category_keywords.items():
        if any(keyword in text for keyword in keywords):
            return category
    return "Other"
