
import csv, datetime, os, requests, sys

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

def load_csv(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))

def seoul_today():
    now_utc = datetime.datetime.utcnow()
    kst = now_utc + datetime.timedelta(hours=9)
    return kst.date().isoformat()

def pick_by_date(rows, key_date):
    return [r for r in rows if r.get("date")==key_date]

def fmt_word(r):
    kanji = (r.get("word_kanji") or "").strip()
    reading = (r.get("reading") or "").strip()
    kana = (r.get("word_kana") or "").strip()
    level = r.get("level","").strip()
    meaning = (r.get("meaning_ko") or "").strip()
    head = f"{kanji}({reading})" if kanji and reading else kana
    return f"{head}: {meaning}+({level})"

def main():
    try:
        n4 = load_csv("n4_words.csv")
        n5 = load_csv("n5_words.csv")
        sents = load_csv("sentences.csv")  # columns: order,date,sentence,translation_ko
        kata = load_csv("katakana_examples.csv")
    except FileNotFoundError as e:
        print("Missing file:", e, file=sys.stderr); sys.exit(1)

    target = os.environ.get("STUDY_DATE") or seoul_today()

    n4_today = pick_by_date(n4, target)
    n5_today = pick_by_date(n5, target)
    s_today = pick_by_date(sents, target)
    k_today = pick_by_date(kata, target)

    if not (n4_today and n5_today and s_today and k_today):
        print("Missing data for date:", target, file=sys.stderr); sys.exit(1)

    lines = []
    lines.append("📚 今日のN5/N4 単語 + 文 + カタカナ")
    lines.append(f"🗓 {target}")
    lines.append("")

    # 10 words (6 N4 + 4 N5 expected)
    words = n4_today + n5_today
    words = words[:10]
    for w in words:
        lines.append("・ " + fmt_word(w))

    # Sentence block (furigana already embedded in CSV)
    s = s_today[0]
    lines += ["", "◎ 오늘의 문장 ◎", ""]
    lines.append(s['sentence'])           # e.g., 今日(きょう)は天気(てんき)がいいです。
    lines.append("뜻 풀이: " + s['translation_ko'])
    lines.append("")

    # Katakana 5
    lines.append("🧩 カタカナ 5")
    for k in k_today[:5]:
        lines.append(f"- {k['katakana']} — {k['meaning_ko']}")

    msg = "\n".join(lines)

    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    r = requests.post(url, data={"chat_id": CHAT_ID, "text": msg})
    if r.status_code != 200:
        print("Send failed:", r.text, file=sys.stderr); sys.exit(1)

if __name__ == "__main__":
    main()
