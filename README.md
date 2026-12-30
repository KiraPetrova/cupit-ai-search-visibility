# Brand visibility in AI search

[Русская версия](README.ru.md) · [Team presentation (PDF, Russian)](docs/team-presentation.pdf)

**Cup IT 2026 · P&G case · Team Байт · Top 25%**

Which brands appear in Russian-language AI answers about everyday products? Which websites do those answers cite? Our team studied three product categories and used the cited sources to shortlist sites for a content strategy.

| Category | Answered queries | Target brand | Answers mentioning it |
| --- | ---: | --- | ---: |
| Oral care | 50 of 50 | Oral-B | 20 (40%) |
| Baby care | 50 of 50 | Pampers | 19 (38%) |
| Hair care | 30 of 50 | Head & Shoulders | 2 (6.7%) |

![Ten most frequently mentioned brands across 130 answers](results/visibility.png)

A mention counts once per answer, including when a brand appears in a comparison. It does not imply endorsement. The 20 unanswered hair care queries are excluded from the denominator. Identical answers to different queries are counted separately.

## From answers to a shortlist

1. [Analyze answers](analyze.py) matches brand variants, lemmatizes Russian text with pymorphy3 and produces [brand counts](results/brands.csv), [word frequencies](results/words.csv) and a [word cloud](results/words.png).
2. [Rank sources](prioritize.py) counts 1,540 links across 172 hostnames. The [ranking](results/priority.xlsx) uses **reach + relevance − risk**. Reach scales link counts to 1–5. Relevance uses domain keywords and frequent word prefixes. Risk uses team ratings with a default of 3.

For example, kp.ru had 110 links, while health.mail.ru had 79. The latter scored higher because the heuristic favors health-related domains. These scores reflect editorial assumptions. Actual traffic and campaign impact were not measured.

## Reproduce the analysis

Tested with Python 3.12. Run from the repository root in a virtual environment.

```bash
python -m pip install -r requirements.txt
python analyze.py
python prioritize.py
python -m unittest
```

The [dataset](data/responses.csv) combines three team spreadsheets. It retains queries, responses and source hostnames. No API key is needed. The scripts overwrite generated files in `results/`.

## Original submission

The [original ranking](docs/original-ranking.xlsx) and [financial model](docs/financial-model.xlsx) preserve the competition estimates. This edition handles nonbreaking hyphens, counts each brand once per answer and parses every link in multi-link cells. Recomputed results can therefore differ from the slides.

**Team** · Kira Petrova (captain), Diana Petrova, Ekaterina Selezneva and Polina Kondratyeva.
