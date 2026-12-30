"""Analyze Russian-language answers collected for Cup IT 2026."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import pymorphy3
from wordcloud import WordCloud

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
russian_stopwords = set("""
и в во не что он на я с со как а то все она так его но да ты к у же вы за бы по только ее мне было вот от меня еще нет о из ему теперь когда даже ну вдруг ли если уже или ни быть был него до вас нибудь опять уж вам ведь там потом себя ничего ей может они тут где есть надо ней для мы тебя их чем была сам чтоб без будто чего раз тоже себе под будет тогда кто этот того потому этого какой совсем ним здесь этом один почти мой тем чтобы нее сейчас были куда зачем всех никогда можно при наконец два об другой хоть после над больше тот через эти нас про всего них какая много разве три эту моя впрочем хорошо свою этой перед иногда лучше чуть том нельзя такой им более всегда конечно всю между
""".split())
custom_stopwords = set([
    'это', 'который', 'также', 'может', 'быть', 'очень', 'еще',
    'год', 'цена', 'купить', 'выбор', 'помочь', 'использовать',
    'например', 'свой', 'наш', 'весь', 'время', 'человек', 'день',
    'model', 'plus', 'pro', 'smart', 'новый', 'хороший', 'лучший',
])

# Инициализируем морфологический анализатор
morph = pymorphy3.MorphAnalyzer()



def preprocess_russian_text(text):
    return " ".join(re.findall(r"[а-яa-z]+", text.lower().replace("ё", "е")))


@lru_cache(maxsize=50000)
def lemma_of(word):
    return morph.parse(word)[0].normal_form


def smart_lemmatize(text):
    """Умная лемматизация"""
    words = text.split()
    lemmatized = []

    # Простой словарь для частых слов
    common_words = {
        'щетка': 'щетка', 'щетки': 'щетка',
        'памперс': 'памперс', 'памперсы': 'памперс',
        'подгузник': 'подгузник', 'подгузники': 'подгузник',
        'шампунь': 'шампунь', 'шампуни': 'шампунь',
        'волосы': 'волосы', 'волос': 'волосы',
        'перхоть': 'перхоть', 'перхоти': 'перхоть',
        'зубной': 'зубной', 'зубная': 'зубной',
        'электрический': 'электрический', 'электрическая': 'электрический'
    }

    for word in words:
        if word in russian_stopwords or word in custom_stopwords or len(word) <= 2:
            continue

        if word in common_words:
            lemmatized.append(common_words[word])
        else:
            lemma = lemma_of(word)
            if len(lemma) > 2 and lemma not in russian_stopwords:
                lemmatized.append(lemma)
    return ' '.join(lemmatized)


brands_to_analyze = {
    # Наши P&G бренды (3 категории)
    'Oral-B': [r'oral[-\s]?b', r'oralb', r'орал[-\s]?би'],
    'Pampers': [r'pampers', r'памперс'],
    'Head & Shoulders': [r'head[\s&-]*(?:and\s+)?shoulders', r'хед[-\s]?энд[-\s]?шолдерс', r'хед шолдерс'],

    # Конкуренты
    'Philips': [r'philips', r'филипс'],
    'Revyline': [r'revyline', r'ревайн'],
    'Curaprox': [r'curaprox', r'курапрокс'],
    'Splat': [r'splat', r'сплат'],
    'Huggies': [r'huggies', r'хаггис'],
    'Merries': [r'merries', r'меррис'],
    'Pantene': [r'pantene', r'пантен'],
    'Elseve': [r'elseve', r'эльсев'],
    'Clear': [r'clear', r'клиар'],
    'Always': [r'always', r'олвейс'],
    'Tampax': [r'tampax', r'тампакс'],
    'Gillette': [r'gillette', r'жиллет']
}

# Считаем упоминания
def mentions(texts, patterns):
    texts = texts.str.replace("[‐‑‒–—−]", "-", regex=True)
    return texts.str.contains(r"(?<!\w)(?:" + "|".join(patterns) + r")(?!\w)", case=False)


def main():
    OUT.mkdir(exist_ok=True)
    data = pd.read_csv(ROOT / "data/responses.csv", keep_default_na=False)
    data = data.loc[data.response.str.strip().ne("")]
    flags = pd.DataFrame({name: mentions(data.response, patterns)
                          for name, patterns in brands_to_analyze.items()})
    table = flags.groupby(data.category).sum().T
    table["Total"] = table.sum(axis=1)
    table.sort_values("Total", ascending=False, inplace=True)
    table.to_csv(OUT / "brands.csv", index_label="Brand")
    print(table)
    ax = table.Total.head(10).sort_values().plot.barh(figsize=(9, 5), color="#126c71")
    ax.bar_label(ax.containers[0], padding=5)
    ax.set_xlim(0, table.Total.max() * 1.15)
    ax.set_title(f"Answers mentioning each brand  /  {len(data)} answers", loc="left", pad=15)
    ax.spines[["right", "top", "left"]].set_visible(False)
    plt.tight_layout()
    plt.savefig(OUT / "visibility.png", dpi=150)
    plt.close()

    counts = Counter()
    for answer in data.response:
        counts.update(w for w in smart_lemmatize(preprocess_russian_text(answer)).split()
                      if len(w) > 3 and w not in custom_stopwords)
    pd.DataFrame(counts.most_common(50), columns=["word", "count"]).to_csv(
        OUT / "words.csv", index=False)
    WordCloud(width=1200, height=600, background_color="white", max_words=50,
              random_state=42, colormap="viridis").generate_from_frequencies(
                  counts).to_file(str(OUT / "words.png"))


if __name__ == "__main__":
    main()
