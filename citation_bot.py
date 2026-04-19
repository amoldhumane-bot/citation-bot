#!/usr/bin/env python
# coding: utf-8

# In[ ]:


from serpapi import GoogleSearch
from telegram import Bot, Update
from telegram.ext import Updater, MessageHandler, Filters, CallbackContext

import pandas as pd
from datetime import datetime
import time


# -----------------------------------
# CONFIGURATION
# -----------------------------------

SCHOLAR_ID = "2PW7kHEAAAAJ"

BOT_TOKEN = "8448704749:AAEmATczQfiAa1_JqVHT2uNLKDZb6CqfjW8"
CHAT_ID = "7951269940"

SERP_API_KEY = "7af6ef59be6e0ae04672d160a2f905b9de247fe0eac84eaa4707a64eef818a2b"

CHECK_INTERVAL = 86400   # check once per day
# for testing use 60 seconds


# -----------------------------------
# TELEGRAM BOT
# -----------------------------------

bot = Bot(token=BOT_TOKEN)


# -----------------------------------
# AUTO REPLY WHEN USER SENDS MESSAGE
# -----------------------------------

def auto_reply(update: Update, context: CallbackContext):

    update.message.reply_text(
        "Hello Dr.Amol Dhumane 👋\n\n"
        "Your Google Scholar Citation Tracker Active 📊\n\n"
        "You will receive alert when citation count changes."
    )


updater = Updater(BOT_TOKEN, use_context=True)

dispatcher = updater.dispatcher

dispatcher.add_handler(MessageHandler(Filters.text, auto_reply))

updater.start_polling()


# -----------------------------------
# GET ALL PAPERS
# -----------------------------------

def get_all_papers():

    params = {
        "engine": "google_scholar_author",
        "author_id": SCHOLAR_ID,
        "api_key": SERP_API_KEY
    }

    search = GoogleSearch(params)

    results = search.get_dict()

    papers = results["articles"]

    paper_dict = {}

    for paper in papers:

        title = paper["title"]

        citations = 0

        if "cited_by" in paper:

            citations = paper["cited_by"]["value"]

        paper_dict[title] = citations

    return paper_dict


# -----------------------------------
# SAVE CITATION CHANGE HISTORY
# -----------------------------------

def save_change(paper, old_cit, new_cit):

    row = {
        "Date": datetime.now(),
        "Paper": paper,
        "Old Citations": old_cit,
        "New Citations": new_cit,
        "Increase": new_cit - old_cit
    }

    df = pd.DataFrame([row])

    try:

        old_df = pd.read_excel("citation_changes.xlsx")

        df = pd.concat([old_df, df])

    except:

        pass

    df.to_excel("citation_changes.xlsx", index=False)


# -----------------------------------
# INITIAL DATA
# -----------------------------------

old_data = get_all_papers()

print("Tracking", len(old_data), "papers")


# -----------------------------------
# CONTINUOUS MONITORING
# -----------------------------------

while True:

    time.sleep(CHECK_INTERVAL)

    new_data = get_all_papers()

    print("Checking citation updates...")

    for paper in new_data:

        old_citations = old_data.get(paper, 0)

        new_citations = new_data[paper]

        if new_citations != old_citations:

            message = f"""
📄 Citation Updated

Paper:
{paper}

Old Citations: {old_citations}

New Citations: {new_citations}

Increase: {new_citations - old_citations}

Time:
{datetime.now()}
"""

            bot.send_message(chat_id=CHAT_ID, text=message)

            save_change(paper, old_citations, new_citations)

            print("Updated:", paper)

    old_data = new_data


# In[ ]:




