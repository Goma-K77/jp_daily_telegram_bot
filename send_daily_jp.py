
import csv, datetime, os, requests, sys
from datetime import timedelta

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

def load_csv(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))

def seoul_today():
    # GitHub Actions runs in UTC. Convert to KST by +9h.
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
    meaning = r.get("meaning_ko","").strip()
    if kanji and reading:
        head = f"{kanji}({reading})"
    else:
        head = kana
    return f"{head}: {meaning}+({level})"

def main():
    n4 = load_csv("n4_words.csv")
    n5 = load_csv("n5_words.csv")
    sents = load_csv("sentences.csv")
    kata = load_csv("katakana_examples.csv")

    # Allow manual override: STUDY_DATE=YYYY-MM-DD
    target = os.environ.get("STUDY_DATE") or seoul_today()

    n4_today = pick_by_date(n4, target)
    n5_today = pick_by_date(n5, target)
    s_today = pick_by_date(sents, target)
    k_today = pick_by_date(kata, target)

    # Fallback: pick the nearest future date if today not found
    if not (n4_today and n5_today and s_today and k_today):
        # gather unique dates from sentences as the driving set
        all_dates = sorted(set(r["date"] for r in sents))
        for d in all_dates:
            n4d = pick_by_date(n4, d); n5d = pick_by_date(n5, d)
            sd = pick_by_date(sents, d); kd = pick_by_date(kata, d)
            if n4d and n5d and sd and kd and d >= target:
                n4_today, n5_today, s_today, k_today = n4d, n5d, sd, kd
                target = d
                break
        # if still empty, just take the first available
        if not (n4_today and n5_today and s_today and k_today):
            for d in all_dates:
                n4d = pick_by_date(n4, d); n5d = pick_by_date(n5, d)
                sd = pick_by_date(sents, d); kd = pick_by_date(kata, d)
                if n4d and n5d and sd and kd:
                    n4_today, n5_today, s_today, k_today = n4d, n5d, sd, kd
                    target = d
                    break

    if not (n4_today and n5_today and s_today and k_today):
        print("No data found for any date.", file=sys.stderr)
        sys.exit(1)

    # Format message
    words = n4_today + n5_today
    # Ensure exactly 10 lines (6 N4 + 4 N5 expected); if more due to duplicates, slice
    words = words[:10]

    lines = ["📚 今日のN5/N4 単語 + 文 + カタカナ", f"🗓 {target}", ""]
    for w in words:
        lines.append("・ " + fmt_word(w))

    s = s_today[0]
    sent_line = f"文장: {s['sentence_kana']} / {s['sentence_katakana']}"
    trans_line = f"뜻: {s['translation_ko']}"
    lines += ["", sent_line, trans_line, ""]

    lines.append("🧩 カタカナ 5")
    for k in k_today[:5]:
        lines.append(f"- {k['katakana']} — {k['meaning_ko']}")

    msg = "\n".join(lines)

    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    r = requests.post(url, data={"chat_id": CHAT_ID, "text": msg})
    if r.status_code != 200:
        print("Send failed:", r.text, file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
