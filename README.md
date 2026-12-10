# News Coverage Pipeline: How the Media Covers Zohran Mamdani

A small end-to-end data project: collect news articles from a REST API, clean them, annotate them by hand, and
analyze how different outlets cover New York City's mayor-elect Zohran Mamdani.

**528 annotated articles · 7 topics · 3 sentiment classes · TF-IDF keyword analysis**

![Sentiment by news outlet](figures/sentiment_by_outlet.png)

---

## Key findings

- **Most coverage is neutral (61.4%)**, but negative articles outnumber positive ones about 2 to 1
  (24.8% vs 13.8%).
- **Political opposition (24.1%), campaign (18.9%) and institutional relations (18.8%)** make up over 60% of
  the coverage.
- **The New York Post and Fox News** published most of the articles and most of the negative ones.

## Pipeline

```
TheNewsAPI (REST)  →  collect_data.py  →  raw CSV  →  data_cleaning.ipynb  →  manual annotation
                                                                               (topic + sentiment)
   →  formatting_labeled_dataset.ipynb  →  clean_labeled_dataset.csv  →  get_stats.py (charts)
                                                                        →  tf_idf_generate.py (keywords)
```

| Step | Script | What it does |
|---|---|---|
| Collect | `scripts/collect_data.py` | Pages through TheNewsAPI for articles mentioning "Zohran Mamdani" from 11 target outlets published after Nov 1, 2025; rotates API tokens when a free-tier daily limit is hit (HTTP 402/429) and resumes from the last saved page |
| Clean | `scripts/data_cleaning.ipynb` | Checks duplicates, missing values and encoding; keeps title, description, source and URL |
| Annotate | manual | Open coding on 200 articles to define 7 topics, then each team member labeled a third of the rest |
| Validate labels | `scripts/formatting_labeled_dataset.ipynb` | Fixes label typos and whitespace, checks every label is in the allowed set |
| Analyze | `scripts/get_stats.py` | Sentiment and topic counts by outlet, with charts |
| Keywords | `scripts/tf_idf_generate.py` | TF-IDF per topic with a custom stop-word list, top 10 distinctive words for each topic |

## Topics (typology)

Campaign · Institutional Relations · Media · Ideology · Political Opposition · Culture · Policy

Top TF-IDF keywords for two of them:

| Topic | Most distinctive words |
|---|---|
| Policy | housing, socialist, trump, touts, estate, tax… |
| Institutional Relations | trump, tisch, commissioner, nypd, meeting, jeffries… |

<p float="left">
  <img src="figures/sentiment_overall.png" width="38%" />
  <img src="figures/topic_distribution.png" width="58%" />
</p>

## How to run

```bash
pip install -r requirements.txt

# 1. Collect articles (needs a free token from thenewsapi.com)
export THENEWSAPI_TOKENS="your_token"        # several tokens: "token1,token2"
python scripts/collect_data.py               # writes data/mamdani_whitelist_data.csv

# 2. Re-run the analysis on the annotated data included in this repo
cd scripts
python get_stats.py
python tf_idf_generate.py                    # writes scripts/tfidf_results.csv
```

The raw API export is not included (it contains article snippets); run step 1 to regenerate it. The annotated
dataset in `data/` keeps only each article's title, short description, outlet and link.

## Repository structure

```
├── scripts/      collection, cleaning, analysis and TF-IDF code
├── data/         clean_labeled_dataset.csv (528 annotated articles)
├── figures/      charts from the analysis
├── .env.example  where the API token goes
└── requirements.txt
```

## Team and my role

Final project for COMP 370 (Introduction to Data Science), McGill University, Fall 2025.
Team: Alessandro Castorani, Zijia Zhang, Mikaël D'Agostino.

**My part:** the data collection pipeline (`collect_data.py`), the TF-IDF analysis (`tf_idf_generate.py`),
and annotating a third of the articles.

Author: Zijia Zhang · [LinkedIn](https://www.linkedin.com/in/zijia-zhang04/) · [Portfolio](https://zhangaiyou07.github.io)
