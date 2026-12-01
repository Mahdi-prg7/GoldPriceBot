
import os
import re
import requests
import jdatetime
from datetime import datetime
from zoneinfo import ZoneInfo

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = "@abshodenoroozi"

TELEGRAM_URL = (
    f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    if TOKEN else None
)

HEADERS = {"User-Agent": "Mozilla/5.0"}

PRICE_PATTERN = (
    r'<span[^>]*data-col="info.last_trade.PDrCotVal"'
    r'[^>]*>(.*?)</span>'
)

URLS = {
    "دلار": "https://www.tgju.org/profile/price_dollar_rl",
    "یورو": "https://www.tgju.org/profile/price_eur",
    "درهم": "https://www.tgju.org/profile/price_aed",
    "پوند": "https://www.tgju.org/profile/price_gbp",
    "طلای ۱۸ عیار": "https://www.tgju.org/profile/geram18",
    "طلای ۲۴ عیار": "https://www.tgju.org/profile/geram24",
    "سکه امامی": "https://www.tgju.org/profile/sekeb",
    "سکه بهار آزادی": "https://www.tgju.org/profile/sekee",
    "نیم سکه": "https://www.tgju.org/profile/nim",
    "ربع سکه": "https://www.tgju.org/profile/rob",
    "سکه گرمی": "https://www.tgju.org/profile/gerami",
    "مظنه": "https://www.tgju.org/profile/mesghal",
}


def get_prices():
    prices = {}
    session = requests.Session()
    session.headers.update(HEADERS)

    for name, url in URLS.items():
        try:
            response = session.get(url, timeout=25)
            response.raise_for_status()

            match = re.search(
                PRICE_PATTERN, response.text, re.S
            )

            if not match:
                print(f"{name}: قیمت پیدا نشد")
                continue

            raw_price = re.sub(
                r"<[^>]+>", "", match.group(1)
            ).strip()

            raw_price = raw_price.replace(",", "")

            prices[name] = float(raw_price)
            print(f"{name}: {raw_price}")

        except Exception as e:
            print(f"خطا در دریافت {name}: {e}")

    return prices


def format_price(value):
    if value is None:
        return "ناموجود"

    # تبدیل ریال به تومان
    toman = value / 10

    return f"{toman:,.0f}"


def build_message(prices):
    now = datetime.now(ZoneInfo("Asia/Tehran"))
    jalali_now = jdatetime.datetime.fromgregorian(
        datetime=now
    )

    date_text = jalali_now.strftime("%Y/%m/%d")
    time_text = now.strftime("%H:%M")

    message = [
        "📊 <b>گزارش لحظه‌ای بازار</b>",
        f"📅 {date_text}  |  🕒 {time_text}",
        "",
        "━━━━━━━━━━━━━━",
        "🥇 <b>بازار طلا</b>",
        "━━━━━━━━━━━━━━",
    ]

    gold_items = [
        "طلای ۱۸ عیار",
        "طلای ۲۴ عیار",
        "مظنه",
    ]

    for name in gold_items:
        if name in prices:
            message.append(
                f"{name}: <b>{format_price(prices[name])} تومان</b>"
            )

    message.extend([
        "",
        "━━━━━━━━━━━━━━",
        "🪙 <b>بازار سکه</b>",
        "━━━━━━━━━━━━━━",
    ])

    coin_items = [
        "سکه امامی",
        "سکه بهار آزادی",
        "نیم سکه",
        "ربع سکه",
        "سکه گرمی",
    ]

    for name in coin_items:
        if name in prices:
            message.append(
                f"{name}: <b>{format_price(prices[name])} تومان</b>"
            )

    message.extend([
        "",
        "━━━━━━━━━━━━━━",
        "💱 <b>بازار ارز</b>",
        "━━━━━━━━━━━━━━",
    ])

    currency_items = ["دلار", "یورو", "درهم", "پوند"]

    for name in currency_items:
        if name in prices:
            message.append(
                f"{name}: <b>{format_price(prices[name])} تومان</b>"
            )

    message.extend([
        "",
        "━━━━━━━━━━━━━━",
        "⚠️ <i>قیمت‌ها حدودی بوده و ملاک معاملات نیستند.</i>",
        "",
        "🛠️ <b>پشتیبانی و ارتباط با ما</b>",
        "@abshodenoroozi",
    ])

    return "\n".join(message)


def send_to_telegram(text):
    response = requests.post(
        TELEGRAM_URL,
        data={
            "chat_id": CHANNEL,
            "text": text,
            "parse_mode": "HTML",
        },
        timeout=30,
    )

    response.raise_for_status()
    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(result)

    print("Telegram message sent successfully!")


def main():
    if not TOKEN:
        raise RuntimeError(
            "BOT_TOKEN environment variable is missing!"
        )

    prices = get_prices()

    if len(prices) < 8:
        raise RuntimeError(
            f"Only {len(prices)} prices received. Message not sent."
        )

    message = build_message(prices)
    send_to_telegram(message)


if __name__ == "__main__":
    main()
