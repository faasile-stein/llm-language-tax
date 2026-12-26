# The LLM language tax: raw results

All 71,856 answers behind the graphic "The LLM language tax" and its methodology report. Ten AI models got the same work in English, Dutch, French and Chinese on 25 December 2026.

## Files

| File | Contents |
|---|---|
| `methodology-llm-language-tax.pdf` | The tests, prompts, settings, calculations and limits |
| `texts.csv` | Tests 1 and 6: one line for each of the 4,176 texts, with times and tokens |
| `questions.csv` | Tests 2 to 5: one line for each of the 67,680 answers, with the right and the given letter |
| `token_counts.csv` | Tokens for the same 300 sentences, per model and language (only used for test 6) |
| `prompts.json` | All prompts, in the four languages |
| `recalculate.py` | Recalculates the results in the graphic and the report from these files |

To check the numbers, run `python3 recalculate.py` in this folder. It needs nothing besides Python 3. The margins are drawn at random, so their last digit can differ from the report.

The CSV files are UTF-8, with commas between the columns and a point in decimal numbers. In Excel, open them with Data > From Text/CSV.

## Columns in both tables

| Column | Meaning |
|---|---|
| `test` | Number of the test in the methodology report |
| `model` | Exact name of the model |
| `asked_in`, `answer_asked_in` | Language of the prompt, and the language we asked the answer in: en, nl, fr or zh |
| `tokens_in`, `tokens_out` | As counted by the provider. For Opus and GPT, `tokens_in` includes the text that Claude Code and Codex add themselves. `tokens_out` includes thinking |
| `finished` | `no` if the answer hit the maximum length |
| `answer` | What the model wrote, see "Left out" |

## Only in texts.csv

| Column | Meaning |
|---|---|
| `text` | Test 1: number of the text, 1 to 12. Test 6: name of the prompt in `prompts.json` |
| `round` | 1, 2 or 3 |
| `first_word_seconds`, `last_word_seconds` | Seconds between sending the prompt and the first and last piece of text. The writing time is the difference. For Opus the first one includes starting Claude Code |
| `thinking_tokens` | Part of `tokens_out` that was thinking |
| `pieces`, `first_piece_characters` | Number of pieces the text arrived in, and the length of the first one |
| `characters` | Length of the text |
| `written_in` | Language of the text according to a script |

## Only in questions.csv

| Column | Meaning |
|---|---|
| `question_id` | Test 2: address and question number in Belebele. Tests 3 to 5: sample in Global-MMLU |
| `right_answer`, `given_answer` | The letter in the answer key, and the letter the model gave (empty if there was none) |
| `group_of_20` | Opus and GPT got twenty questions per request. Lines with the same test, model and group belong to one request, and share its tokens and thinking |
| `thought_first`, `thought_characters` | Whether the model thought before it answered, and how long that thought was. Opus and GPT don't show their thoughts |
| `thought_start` | Test 5: the first 160 characters of the thought |

In tests 2, 3 and 5 `answer` has the last 40 characters of the answer, in test 4 the first 400. Names, addresses and phone numbers in the texts of test 6 were made up by the models.

## Left out

- **The translations of test 1.** They are close to the texts in FLORES-200, and its maintainers ask people not to put those where web crawlers can find them. Times, tokens and lengths are all here.
- **The texts that Opus and GPT wrote in test 6.** Anthropic and OpenAI don't allow their output to be used to build competing models, and we can't guard that in a public file. Times, tokens and lengths are all here.
- **The questions.** The IDs point to the public question sets.

## Who made this

Stein Van Stichel, who had this test done, is a director at EUown, which hosts the open models in the test. Claude Opus 5.6 built the test, ran it and calculated the results, and is also one of the models tested.

## Licence

The data is available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), and `recalculate.py` under the [MIT licence](https://opensource.org/license/mit).

Sources: [FLORES-200](https://github.com/facebookresearch/flores) and [Belebele](https://huggingface.co/datasets/facebook/belebele) by Meta AI (CC BY-SA 4.0), and [Global-MMLU](https://huggingface.co/datasets/CohereLabs/Global-MMLU) by Cohere Labs (Apache 2.0).
