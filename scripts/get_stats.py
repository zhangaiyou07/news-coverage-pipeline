import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

DATA_PATH = "../data/clean_labeled_dataset.csv"

def get_data():
    df = pd.read_csv(DATA_PATH)

    news_outlets = df['source'].unique()
    sentiments = df['sentiment'].unique()
    topics = df['topic covered'].unique()

    data_object = {
        news_outlet: {
            topic: {
                sentiment: int(
                    np.sum(
                        (df['source'] == news_outlet) &
                        (df['topic covered'] == topic) &
                        (df['sentiment'] == sentiment)
                    )
                )
                for sentiment in sentiments
            }
            for topic in topics
        }
        for news_outlet in news_outlets
    }

    total = 0
    for news_outlet in news_outlets:
        for topic in topics:
            total_count = sum(data_object[news_outlet][topic].values())
            total += total_count

    print(f"Total number of articles analyzed: {total}")

    return data_object

def plot_sentimnent_by_outlet(data_object):
    plottable_data = {
        outlet: {
            sentiment: sum(
                topic_counts.get(sentiment, 0)
                for topic_counts in topics.values()
            )
            for sentiment in ['Positive', 'Neutral', 'Negative']
        }
        for outlet, topics in data_object.items()
    }
    
    outlets = list(plottable_data.keys())
    positive_counts = [plottable_data[outlet]['Positive'] for outlet in outlets]
    neutral_counts = [plottable_data[outlet]['Neutral'] for outlet in outlets]
    negative_counts = [plottable_data[outlet]['Negative'] for outlet in outlets]

    x = np.arange(len(outlets))
    width = 0.25

    _, ax = plt.subplots(figsize=(12, 6))
    ax.yaxis.grid(True, zorder=0)
    ax.bar(x - width, positive_counts, width, label='Positive', color='lime', zorder=3)
    ax.bar(x, neutral_counts, width, label='Neutral', color='blue', zorder=3)
    ax.bar(x + width, negative_counts, width, label='Negative', color='red', zorder=3)

    ax.set_ylabel('Number of Articles')
    ax.set_title('Sentiment Distribution by News Outlet')
    ax.set_xticks(x)
    ax.set_xticklabels(outlets, rotation=0, ha='center')
    ax.legend()

    plt.tight_layout()
    plt.show()

def plot_sentiment_by_topic(data_object):
    all_topics = set()
    for topics in data_object.values():
        all_topics.update(topics.keys())
    all_topics = list(all_topics)

    plottable_data = {
        topic: {
            sentiment: sum(
                outlet_counts.get(topic, {}).get(sentiment, 0)
                for outlet_counts in data_object.values()
            )
            for sentiment in ['Positive', 'Neutral', 'Negative']
        }
        for topic in all_topics
    }

    topics = list(plottable_data.keys())
    positive_counts = [plottable_data[topic]['Positive'] for topic in topics]
    neutral_counts = [plottable_data[topic]['Neutral'] for topic in topics]
    negative_counts = [plottable_data[topic]['Negative'] for topic in topics]

    x = np.arange(len(topics))
    width = 0.25

    _, ax = plt.subplots(figsize=(12, 6))
    ax.yaxis.grid(True, zorder=0)
    ax.bar(x - width, positive_counts, width, label='Positive', color='lime', zorder=3)
    ax.bar(x, neutral_counts, width, label='Neutral', color='blue', zorder=3)
    ax.bar(x + width, negative_counts, width, label='Negative', color='red', zorder=3)

    ax.set_ylabel('Number of Articles')
    ax.set_title('Sentiment Distribution by Topic Covered')
    ax.set_xticks(x)
    ax.set_xticklabels(topics, rotation=0, ha='center')
    ax.legend()

    plt.tight_layout()
    plt.show()

def plot_topic_distribution(data_object):
    topic_totals = {}

    for topics in data_object.values():
        for topic, sentiments in topics.items():
            topic_totals[topic] = topic_totals.get(topic, 0) + sum(sentiments.values())

    labels = list(topic_totals.keys())
    sizes = list(topic_totals.values())

    _, ax = plt.subplots(figsize=(7,7))
    ax.set_aspect('equal')
    wedges, _ = ax.pie(sizes, startangle=90)

    # This is just there so then the pie plot looks nicer and the text is not in the slice itslef
    for wedge, label, value in zip(wedges, labels, sizes):
        angle = (wedge.theta2 + wedge.theta1) / 2
        x = np.cos(np.deg2rad(angle))
        y = np.sin(np.deg2rad(angle))
        
        text_x = 1.5 * x
        text_y = 1.35 * y

        ax.plot([0.9*x, text_x], [0.9*y, text_y *0.95], color='gray', lw=0.8)
        ax.text(text_x, text_y, f"{label} ({value / sum(sizes):.2%})", ha='center', va='center', fontsize=12, weight='semibold')

    plt.show()

def plot_sentiment_distribution(data_object):
    sentiment_totals = {'Positive': 0, 'Neutral': 0, 'Negative': 0}

    for topics in data_object.values():
        for sentiments in topics.values():
            for sentiment, count in sentiments.items():
                sentiment_totals[sentiment] += count

    labels = list(sentiment_totals.keys())
    sizes = list(sentiment_totals.values())

    _, ax = plt.subplots(figsize=(7,7))

    wedges, _ = ax.pie(sizes, startangle=90, colors=['lime', 'blue', 'red'])
    for wedge, label, value in zip(wedges, labels, sizes):
        angle = (wedge.theta2 + wedge.theta1) / 2
        x = np.cos(np.deg2rad(angle))
        y = np.sin(np.deg2rad(angle))
        
        text_x = 1.35 * x
        text_y = 1.25 * y

        ax.plot([0.9*x, text_x], [0.9*y, text_y*0.95], color='gray', lw=0.8)
        ax.text(text_x, text_y, f"{label} ({value / sum(sizes):.2%})", ha='center', va='center', fontsize=12, weight='semibold')

    plt.show()

def plot_topic_by_outlet(data_object):
    all_topics = set()

    for topics in data_object.values():
        all_topics.update(topics.keys())

    all_topics = list(all_topics)
    plottable_data = {
        outlet: {
            topic: sum(
                sentiments.get(sentiment, 0)
                for sentiment in ['Positive', 'Neutral', 'Negative']
            )
            for topic, sentiments in topics.items()
        }
        for outlet, topics in data_object.items()
    }

    outlets = list(plottable_data.keys())
    topic_counts = {
        topic: [plottable_data[outlet].get(topic, 0) for outlet in outlets]
        for topic in all_topics
    }

    x = np.arange(len(outlets))
    width = 0.1

    _, ax = plt.subplots(figsize=(14, 7))
    ax.yaxis.grid(True, zorder=0)
    for i, (topic, counts) in enumerate(topic_counts.items()):
        ax.bar(x + i * width, counts, width, label=topic, zorder=3)

    ax.set_ylabel('Number of Articles')
    ax.set_title('Topic Distribution by News Outlet')
    ax.set_xticks(x + width * (len(all_topics) - 1) / 2)
    ax.set_xticklabels(outlets, rotation=0, ha='center')
    ax.legend()

    plt.tight_layout()
    plt.show()

def main():
    data_object = get_data()

    plot_sentimnent_by_outlet(data_object)
    plot_topic_by_outlet(data_object)
    plot_sentiment_by_topic(data_object)
    plot_topic_distribution(data_object)
    plot_sentiment_distribution(data_object)

if __name__ == "__main__":
    main()