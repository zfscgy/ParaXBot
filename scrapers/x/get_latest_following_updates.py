from typing import Any, List, Dict, Tuple
import logging
logger = logging.getLogger(__name__)

from pathlib import Path
from datetime import datetime, timedelta
import time
import json
from playwright.async_api import Page, Locator


async def scrape_new_tweets(page: Page) -> List[Dict[str, str]]:
    default_timeout = 3000
    page.set_default_timeout(default_timeout)
    await page.locator("div[role='tablist']").nth(0).locator("a[href='/home']").nth(1).click()
    time.sleep(1)
    # Scroll the page to get more tweets

    scraped_time = datetime.now()

    current_tweets = []    

    async def extract_user_info(user_info_locator: Locator) -> Tuple[str, str]:
        user_info_text = await user_info_locator.text_content()
        time_tag = user_info_locator.locator("time").first
        time_str = await time_tag.get_attribute("datetime")
        name, _ = user_info_text.split("·")
        name, username = name.split("@")
        return name, username, time_str[:-5]


    timeline = page.locator("div[aria-label='Timeline: Your Home Timeline']").first
    tweets: List[Locator] = await timeline.locator("article[data-testid='tweet']").all()

    for tweet in tweets:
        tweet_data = dict()
        try:
            # Fetch basic user information
            user_info = tweet.locator("div[data-testid='User-Name']").first
            name, username, time_str = await extract_user_info(user_info)

            tweet_content = tweet.locator("div[data-testid='tweetText']").first
            tweet_content_text = await tweet_content.text_content()
            tweet_data.update({
                "name": name,
                "username": username,
                "time": datetime.strptime(time_str, "%Y-%m-%dT%H:%M:%S"),  # Time will be in format "2025-02-05T10:00:00"
                "content": tweet_content_text,
                "scraped_time": scraped_time
            })
        except Exception as e:
            logger.error(f"Error extracting main part of tweet: {e}")
            continue


        # If it is a retweet:
        try:
            retweet_tags = await tweet.locator("div[class='css-175oi2r r-1habvwh r-1wbh5a2 r-1777fci']").all()
            if len(retweet_tags) > 0:
                retweet_tag = retweet_tags[0]
                retweet_username = await retweet_tag.locator("a").get_attribute("href")
                retweet_username = retweet_username.removeprefix("/")
                tweet_data.update({
                    "reposted_by": retweet_username
                })
        except Exception as e:
            logger.error(f"Error extracting repost information for tweet: {e}")

        # If it is reposted
        try:
            reference_tweets = await tweet.locator("div[class='r-adacv']").all()
            if len(reference_tweets) > 0:
                ref_tweet = reference_tweets[0]
                ref_user_info = ref_tweet.locator("div[data-testid='User-Info']").first
                ref_name, ref_username, ref_time_str = await extract_user_info(ref_user_info)
                ref_tweet_content = ref_tweet.locator("div[data-testid='tweetText']").first
                ref_tweet_content_text = await ref_tweet_content.text_content()
                tweet_data.update({
                    "reference_tweet": {
                        "name": ref_name,
                        "username": ref_username,
                        "time": ref_time_str,
                        "content": ref_tweet_content_text
                    }
                })
        except Exception as e:
            logger.error(f"Error extracting reference tweet information for tweet: {e}")
        
        current_tweets.append(tweet_data)

    # This is the list of new tweets (those not scraped before)
    new_tweets = []

    # Store the tweets to local directory
    store_path = Path(".data/x")
    store_path.mkdir(parents=True, exist_ok=True)
    perday_tweets: Dict[str, List[Dict]] = dict()
    # It is a cache to store the tweets by day
    # Structure
    # Day => (username | time => tweet_data)

    for tweet in current_tweets:
        tweet_day = tweet["time"].strftime("%Y-%m-%d")

        # If tweets of this day is not in the cache, read the day file
        if tweet_day not in perday_tweets:
            perday_tweets[tweet_day] = dict()
            if (store_path / f"{tweet_day}.jsonl").is_file():
                with open(store_path / f"{tweet_day}.jsonl", encoding="utf-8") as day_file:
                    for line in day_file:
                        tweet_obj = json.loads(line)
                        tweet_obj["time"] = datetime.strptime(tweet_obj["time"], "%Y-%m-%dT%H:%M:%S")
                        tweet_obj["scraped_time"] = datetime.strptime(tweet_obj["scraped_time"], "%Y-%m-%dT%H:%M:%S")
                        perday_tweets[tweet_day][f"{tweet_obj["username"]}|{tweet_obj["time"].strftime("%Y-%m-%dT%H:%M:%S")}"] = tweet_obj
            if f"{tweet["username"]}|{tweet["time"].strftime("%Y-%m-%dT%H:%M:%S")}" not in perday_tweets[tweet_day]:
                perday_tweets[tweet_day][f"{tweet["username"]}|{tweet["time"].strftime("%Y-%m-%dT%H:%M:%S")}"] = tweet
                new_tweets.append(tweet)
            else:
                if perday_tweets[tweet_day][f"{tweet["username"]}|{tweet["time"].strftime("%Y-%m-%dT%H:%M:%S")}"]["scraped_time"] < tweet["scraped_time"]:
                    perday_tweets[tweet_day][f"{tweet["username"]}|{tweet["time"].strftime("%Y-%m-%dT%H:%M:%S")}"] = tweet

    
    # Delete the duplicates
    for day in perday_tweets:
        day_tweets = list(perday_tweets[day].values())
        day_tweets = sorted(day_tweets, key=lambda x: x["time"])

        for tweet in day_tweets:
            tweet["time"] = datetime.strftime(tweet["time"], "%Y-%m-%dT%H:%M:%S")
            tweet["scraped_time"] = datetime.strftime(tweet["scraped_time"], "%Y-%m-%dT%H:%M:%S")
        
        with open(store_path / f"{day}.jsonl", "w", encoding="utf-8") as day_file:
            for tweet in day_tweets:
                day_file.write(json.dumps(tweet, ensure_ascii=False) + "\n")
        
        new_tweets = sorted(new_tweets, key=lambda x: x["time"])
    return new_tweets[::-1]  # Newest first


def get_recent_tweets(n: int=50):
    store_path = Path(".data/x")
    now_time = datetime.now()
    day = now_time.strftime("%Y-%m-%d")
    yesterday = (now_time - timedelta(days=1)).strftime("%Y-%m-%d")
    tweets = []
    for name in [yesterday, day]:
        if (store_path / f"{name}.jsonl").is_file():
            with open(store_path / f"{name}.jsonl", encoding="utf-8") as day_file:
                for line in day_file:
                    tweets.append(json.loads(line))
    
    return tweets[::-1][:n]  # Recent n tweets



if __name__ == "__main__":
    import asyncio
    from scrapers.browser import get_x_page
    from pprint import pprint

    async def async_main():
        x_page = await get_x_page()
        tweets = await scrape_new_tweets(x_page)
        pprint(tweets)

    asyncio.run(async_main())