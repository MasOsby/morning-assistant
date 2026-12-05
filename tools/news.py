
import requests
import feedparser
import time
import logging

from config import NEWS_URL

logger = logging.getLogger(__name__)


def get_news(limit=5, retries=3):
    for attempt in range(retries):
        try:
            response = requests.get(NEWS_URL, timeout=15)
            response.raise_for_status()

            feed = feedparser.parse(response.content)

            if not feed.entries:
                raise ValueError("RSS feed returned no articles")

            headlines = []

            for article in feed.entries[:limit]:
                headlines.append({
                    "title": article.title,
                    "link": article.link
                })

            logger.info(f"Retrieved {len(headlines)} news articles")

            return headlines

        except (requests.RequestException, ValueError) as error:
            logger.warning(
                f"News attempt {attempt + 1}/{retries} "
                f"failed: {error}"
            )

            if attempt < retries - 1:
                time.sleep(5)

    logger.warning("All news retrieval attempts failed")

    return []

