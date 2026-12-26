"""Recalculates the numbers in the graphic "The LLM language tax" and in the methodology report from the raw results.
Needs Python 3 and nothing else. Run it in the folder with the CSV files:  python3 recalculate.py
The margins are drawn at random, so their last digit can differ from the report."""
import csv, os, random, re
from collections import defaultdict
from statistics import mean, median

HERE = os.path.dirname(os.path.abspath(__file__))
# Output price per million tokens in euro, without VAT, on 25 December 2026. One euro was 1.0695 dollar.
MODELS = {"gemma-4-31b": ("Gemma 4 31B", 0.313), "glm-5.3-flash": ("GLM 5.3 Flash", 0.392), "mistral-small-4-119b": ("Mistral Small 4", 0.47),
          "deepseek-v4.1-flash": ("DeepSeek V4.1 Flash", 0.47), "qwen3.8-27b": ("Qwen 3.8 27B", 2.00),
          "claude-opus-5-6": ("Claude Opus 5.6", 20 / 1.0695), "gpt-6.3-astra": ("GPT-6.3 Astra", 40 / 1.0695)}
OPEN = list(MODELS)[:5]
OTHER = {"nl": "Dutch", "fr": "French", "zh": "Chinese"}
ENGLISH_WORDS = 2736      # words in the English version of the twelve texts together
PAGE = 500                # English words on a page
DRAWS = 2000
rnd = random.Random(2026)


def read(name):
    csv.field_size_limit(10 ** 7)
    with open(os.path.join(HERE, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def margin(items, result):
    """Draw the texts or questions again at random; 95% of the results lie between these two."""
    drawn = sorted(result(rnd.choices(items, k=len(items))) for _ in range(DRAWS))
    return drawn[int(DRAWS * 0.025)], drawn[int(DRAWS * 0.975) - 1]


texts, questions = read("texts.csv"), read("questions.csv")
writing_time = lambda r: float(r["last_word_seconds"]) - float(r["first_word_seconds"])
written_tokens = lambda r: int(r["tokens_out"]) - int(r["thinking_tokens"])
print(f"{len(texts) + len(questions):,} answers\n")

# Tests 1 and 2: the graphic
seconds, tokens = defaultdict(list), defaultdict(list)
for r in texts:
    if r["test"] == "1":
        seconds[r["model"], r["answer_asked_in"], r["text"]].append(writing_time(r))
        tokens[r["model"], r["answer_asked_in"], r["text"]].append(written_tokens(r))
right = defaultdict(dict)
for r in questions:
    right[r["test"], r["model"], r["asked_in"], r["answer_asked_in"]][r["question_id"]] = r["given_answer"] == r["right_answer"]
twelve = sorted({r["text"] for r in texts if r["test"] == "1"}, key=int)
average = defaultdict(list)
print("Each model against itself in English, with the 95% margin")
for model, (name, price) in MODELS.items():
    cost = lambda lang: sum(mean(tokens[model, lang, t]) for t in twelve) / ENGLISH_WORDS * PAGE * 1000 * price / 1e6
    english = right["2", model, "en", "en"]
    average["right", "en"].append(100 * mean(english.values()))
    print(f"\n{name}: in English {average['right', 'en'][-1]:.1f}% right, 1,000 pages for €{cost('en'):.2f}")
    for lang, language in OTHER.items():
        longer = lambda ts: 100 * (sum(median(seconds[model, lang, t]) for t in ts) / sum(median(seconds[model, "en", t]) for t in ts) - 1)
        extra = lambda ts: 100 * (sum(mean(tokens[model, lang, t]) for t in ts) / sum(mean(tokens[model, "en", t]) for t in ts) - 1)
        score = right["2", model, lang, lang]
        difference = [100 * (score[q] - english[q]) for q in english]
        a, b, c = margin(twelve, longer), margin(twelve, extra), margin(difference, mean)
        average["cost", lang].append(extra(twelve))
        average["right", lang].append(100 * mean(score.values()))
        print(f"  {language:8} time {longer(twelve):+4.0f}% ({a[0]:.0f} to {a[1]:.0f})   cost {extra(twelve):+4.0f}% ({b[0]:.0f} to {b[1]:.0f}), €{cost(lang):.2f}"
              f"   right {average['right', lang][-1]:.1f}%, {mean(difference):+.1f} points ({c[0]:.1f} to {c[1]:.1f})")
print("\nAverage of the seven models")
print(f"  English  {mean(average['right', 'en']):.1f}% right")
for lang, language in OTHER.items():
    print(f"  {language:8} {mean(average['right', lang]):.1f}% right, {mean(average['cost', lang]):+.0f}% extra cost")

# Test 3: knowledge questions
print("\nTest 3, knowledge questions in Dutch, right answers")
print("  " + ", ".join(f"{name} {100 * mean(right['3', model, 'nl', 'nl'].values()):.1f}%" for model, (name, _) in MODELS.items()))

# Test 4: asked in English or in the language of the explanation
print("\nTest 4, what asking in English adds, average of the five open models")
for lang, language in OTHER.items():
    ids = list(right["4", OPEN[0], lang, lang])
    gain = [100 * mean(right["4", m, "en", lang][q] - right["4", m, lang, lang][q] for m in OPEN) for q in ids]
    low, high = margin(gain, mean)
    print(f"  explanation in {language:8} {mean(gain):+.1f} points ({low:.1f} to {high:.1f})")

# Test 5: does the first word of the thought, after a letter such as "C." or a number, start with a Chinese character?
in_chinese = lambda thought: "一" <= re.sub(r"^[ABCD\W\d]+", "", thought)[:1] <= "鿿"
print("\nTest 5, thoughts on Chinese questions that are in Chinese")
for group in (("glm-5.3-flash", "deepseek-v4.1-flash"), ("qwen3.8-27b",)):
    thoughts = [r["thought_start"] for r in questions if r["test"] == "5" and r["asked_in"] == "zh" and r["model"] in group and r["thought_first"] == "yes"]
    print(f"  {' and '.join(MODELS[m][0] for m in group)}: {sum(map(in_chinese, thoughts))} of {len(thoughts)}")

# Test 6: writing speed on everyday prompts, converted to the same amount of text
needed = {(r["model"], r["language"]): float(r["tokens_for_300_sentences"]) for r in read("token_counts.csv")}


def speed(model, asked, answered):
    rows = [r for r in texts if r["test"] == "6" and r["model"] == model and r["asked_in"] == asked and r["answer_asked_in"] == answered == r["written_in"]]
    after_first = lambda r: 1 - 1 / int(r["pieces"]) if model in OPEN else 1 - int(r["first_piece_characters"]) / int(r["characters"])
    return sum(written_tokens(r) * after_first(r) for r in rows) / sum(writing_time(r) for r in rows)


longer = [100 * (needed[m, "nl"] / speed(m, "nl", "nl") / (needed[m, "en"] / speed(m, "en", "en")) - 1) for m in MODELS]
print(f"\nTest 6, extra writing time in Dutch: {min(longer):.0f} to {max(longer):.0f}%")
print("  speed when asked in English, against asked in that language: " + ", ".join(f"{language} {mean(speed(m, 'en', l) / speed(m, l, l) for m in MODELS):.2f}" for l, language in OTHER.items()))
