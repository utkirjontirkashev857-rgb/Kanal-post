import json, os, random, subprocess, sys, datetime, urllib.request, urllib.error

TOKEN = os.environ["BOT_TOKEN"]
CHANNEL = os.environ["CHANNEL_ID"]

# GitHub jadvali (UTC) -> post raqami
SCHEDULE = {"0 2 * * *": 1, "0 4 * * *": 3, "0 6 * * *": 2,
            "0 9 * * *": 4, "0 12 * * *": 5, "30 10 * * *": 6}


def call(method, data):
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/{method}",
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=30)
    except urllib.error.HTTPError as e:
        sys.exit(f"Telegram xatosi: {e.read().decode()}")


def main():
    num = SCHEDULE.get(os.environ.get("SCHEDULE", "")) or int(os.environ.get("POST") or 1)
    with open("postlar.json", encoding="utf-8") as f:
        days = json.load(f)
    today = (datetime.datetime.utcnow() + datetime.timedelta(hours=5)).date()
    day = days[today.toordinal() % len(days)]

    if today.weekday() == 6:
        return  # yakshanba kuni post yo‘q
    if num == 1:
        base = f"saralangan/{today:%Y-%m}/{today:%m-%d}"
        if not os.path.exists(base + ".jpg"):
            return  # muddat tugagan
        with open("matnlar.json", encoding="utf-8") as f:
            caption = json.load(f).get(str(today), "#Xayrli_tong")
        subprocess.run(["curl", "-sS", "--fail-with-body",
                        "--form-string", f"chat_id={CHANNEL}", "-F", f"photo=@{base}.jpg",
                        "--form-string", f"caption={caption}",
                        f"https://api.telegram.org/bot{TOKEN}/sendPhoto"], check=True)
    elif num == 6:
        with open("qiziqarli.json", encoding="utf-8") as f:
            text = json.load(f).get(str(today))
        if text:
            call("sendMessage", {"chat_id": CHANNEL, "text": text, "parse_mode": "HTML"})
    elif num == 2:
        with open("talimlar.json", encoding="utf-8") as f:
            text = json.load(f).get(str(today))
        if not text:
            return  # muddat tugagan
        call("sendMessage", {"chat_id": CHANNEL, "text": text})
    else:
        with open("testlar.json", encoding="utf-8") as f:
            tests = json.load(f).get(str(today))
        if not tests:
            return  # yakshanba yoki muddat tugagan
        q = tests[num - 3]
        # variantlar[0] doim to'g'ri javob; bot ularni aralashtiradi
        options = q["variantlar"]
        mixed = random.sample(options, len(options))  # tasodifiy tartib
        call("sendPoll", {
            "chat_id": CHANNEL,
            "question": f'{q["fan"]}: {q["savol"]}',
            "options": [{"text": o} for o in mixed],
            "type": "quiz",
            "correct_option_ids": [mixed.index(options[0])],
        })


main()
