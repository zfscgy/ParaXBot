from typing import Callable

from textwrap import dedent

from typing import List

from pathlib import Path
import json
from datetime import datetime
import time
import logging
logger = logging.getLogger(__name__)
import asyncio

from agents.important import important
from agents.summary import summary
from scrapers.browser import get_x_page
from scrapers.x.get_latest_following_updates import get_recent_tweets, scrape_new_tweets

from agents.base import ChatAgent


send: Callable[[str, int], None] = None

chat_agent = ChatAgent()

summary_rule = json.load(open("rules/summary.json", "r", encoding="utf-8"))
summary_times: List[datetime] = [datetime.strptime(time, "%H:%M") for time in summary_rule["triggers"]]
important_rule = json.load(open("rules/important.json", "r", encoding="utf-8"))
    

async def send_summary(n: int = 50, user_id: str = None, prefix: str = None):
    logger.info(f"Sending summary for the last {n} tweets")
    recent_tweets = get_recent_tweets(n)
    summary_result = summary(chat_agent,summary_rule["prompt"], recent_tweets)
    logger.info(f"Summary result: {summary_result}. Start sending")
    send(dedent(f"""
        {prefix or "这是我给您总结的最近的{n}条推文的重要内容："}
        {summary_result}
    """), user_id)

async def send_important(summary: str):
    send(dedent(f"""
        我发现了一些重要的推文，请注意：
        {summary}
    """))


last_update_time = datetime.now()
async def background_loop():
    global last_update_time
    logger.info("Background loop started")
    while True:
        try:
            now = datetime.now()

            new_tweets = await scrape_new_tweets(await get_x_page())
            logger.info(f"Found {len(new_tweets)} new tweets")
            # Also, all the tweets are stored

            if len(new_tweets) > 0:
                important_result = important(chat_agent, important_rule["prompt"], new_tweets)
                if important_result["important"]:
                    asyncio.create_task(send_important(important_result["summary"]))

            for summary_time in summary_times:
                summary_time = summary_time.replace(year=now.year, month=now.month, day=now.day)
                if (now >= summary_time) and (last_update_time < summary_time): # Time to send the summary!
                    logger.info("Time to push summary")
                    asyncio.create_task(send_summary(prefix="【自动推送】"))
        except Exception as e:
            logger.error(f"Error in background loop: {e}")
        last_update_time = now
        time.sleep(60)
