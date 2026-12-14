import telebot
import requests
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import matplotlib.pyplot as plt
from datetime import datetime
import os
BOT_TOKEN = os.getenv("BOT_TOKEN")
COINGECKO_API_KEY = os.getenv("COINGECKO_API_KEY")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is missing")

if not COINGECKO_API_KEY:
    raise ValueError("COINGECKO_API_KEY is missing")



url = "https://api.coingecko.com/api/v3/simple/price"

headers = {
    "x-cg-demo-api-key":COINGECKO_API_KEY
}

params = {
    "ids": "bitcoin",
    "vs_currencies": "usd",
    "include_24hr_change": "true"
}

response = requests.get(
    url,
    headers=headers,
    params=params,
    timeout=15
)

response.raise_for_status()

data = response.json()

print(data)





bot = telebot.TeleBot(BOT_TOKEN)


@bot.message_handler(commands=['start'])
def start(message):

    markup = InlineKeyboardMarkup()

    markup.row(
        InlineKeyboardButton("Bitcoin", callback_data="BTC"),
        InlineKeyboardButton("Ethereum", callback_data="ETH")
    )

    markup.row(
        InlineKeyboardButton("BNB", callback_data="BNB"),
        InlineKeyboardButton("Solana", callback_data="SOL")
    )

    markup.row(
        InlineKeyboardButton("Dogecoin", callback_data="DOGE")
    )

    bot.send_message(
        message.chat.id,
        "Choose a cryptocurrency:",
        reply_markup=markup
    )

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):

    coin = call.data

    bot.answer_callback_query(call.id)

    message = call.message
    message.text = coin

    get_coin(message)

    coins = {
        "BTC": "bitcoin",
        "ETH": "ethereum",
        "BNB": "binancecoin",
        "SOL": "solana",
        "DOGE": "dogecoin"
    }

    coin_id = coins[coin]

    try:
        chart = get_chart(coin_id)

        with open(chart, "rb") as photo:
            bot.send_photo(
                call.message.chat.id,
                photo,
                caption=f"{coin} - 24 Hour Price Chart"
            )

    except Exception as error:
        print("Chart Error:", error)
        bot.send_message(
            call.message.chat.id,
            "Could not generate chart."
        )



@bot.message_handler(func=lambda message: True)
def get_coin(message):

    coin = message.text.strip().upper()

    coins = {
        "BTC": "bitcoin",
        "ETH": "ethereum",
        "BNB": "binancecoin",
        "SOL": "solana",
        "DOGE": "dogecoin"
    }

    if coin not in coins:
        bot.reply_to(message, "Invalid symbol! Try BTC, ETH, BNB, SOL or DOGE.")
        return

    coin_id = coins[coin]

    url = "https://api.coingecko.com/api/v3/simple/price"

    headers = {
        "x-cg-demo-api-key": COINGECKO_API_KEY
    }

    params = {
        "ids": coin_id,
        "vs_currencies": "usd,eur,gbp",
        "include_24hr_change": "true"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=15
        )

        response.raise_for_status()
        data = response.json()

        
        price_usd = data[coin_id]["usd"]
        price_eur = data[coin_id]["eur"]
        price_gbp = data[coin_id]["gbp"]
        change = data[coin_id]["usd_24h_change"]

        bot.reply_to(
            message,
            f"Coin: {coin}\n"
            f"USD: ${price_usd:,.2f}\n"
            f"EUR: €{price_eur:,.2f}\n"
            f"GBP: £{price_gbp:,.2f}\n"
            f"24h Change: {change:.2f}%"
          
        )

    except requests.RequestException:
        bot.reply_to(message, "API connection error!")

    except (KeyError, TypeError):
        bot.reply_to(message, "Could not retrieve coin information.")





print("Bot is running...")
def get_chart(coin_id):

    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"

    headers = {
        "x-cg-demo-api-key": COINGECKO_API_KEY
    }
    

    params = {
        "vs_currency": "usd",
        "days": "1"
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    prices = data["prices"]

    times = [
        datetime.fromtimestamp(item[0] / 1000)
        for item in prices
    ]

    values = [
        item[1]
        for item in prices
    ]

    plt.figure(figsize=(10, 5))
    plt.plot(times, values)

    plt.title(f"{coin_id.capitalize()} Price - Last 24 Hours")
    plt.xlabel("Time")
    plt.ylabel("Price (USD)")

    plt.xticks(rotation=45)
    plt.tight_layout()

    filename = f"{coin_id}_chart.png"

    plt.savefig(filename)
    plt.close()

    return filename






bot.infinity_polling()




