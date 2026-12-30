"""Rank cited sites using the team's transparent scoring heuristic."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
RISKS = {"apteka.ru": 2, "ozon.ru": 2, "woman.ru": 4, "health.mail.ru": 3,
         "irecommend.ru": 1, "detmir.ru": 2}
TOPICS = ("apteka", "zdrav", "health", "med", "deti", "baby", "mama")


def rank(domains, keywords):
    counts = domains.str.split().explode().dropna().value_counts()
    rows = []
    for site, count in counts.items():
        reach = round(1 + 4 * count / counts.max())
        relevance = 5 if any(k in site for k in TOPICS) else 3
        for word in keywords[:15]:
            if word[:4] in site:
                relevance = min(relevance + 1, 5)
        risk = RISKS.get(site, 3)
        rows.append([site, count, reach, relevance, risk, reach + relevance - risk])
    return pd.DataFrame(rows, columns=["Site", "Links", "Reach", "Relevance", "Risk", "Score"]
                        ).sort_values(["Score", "Links", "Site"], ascending=[False, False, True])


if __name__ == "__main__":
    data = pd.read_csv(ROOT / "data/responses.csv", keep_default_na=False)
    words = pd.read_csv(ROOT / "results/words.csv")
    matrix = rank(data.domains, words.word.tolist())
    matrix.to_excel(ROOT / "results/priority.xlsx", index=False)
    print(matrix.head(10))
