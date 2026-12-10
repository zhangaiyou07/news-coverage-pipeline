import pandas as pd
import os
import sys
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

current_script_dir = os.path.dirname(os.path.abspath(__file__))

csv_filename = 'clean_labeled_dataset.csv' 
data_path = os.path.join(current_script_dir, '..', 'data', csv_filename)
output_csv_path = os.path.join(current_script_dir, 'tfidf_results.csv')

try:
    df = pd.read_csv(data_path, on_bad_lines='skip', engine='python')
    
    df.columns = [c.lower().strip() for c in df.columns]
    
    possible_topic_cols = ['topic', 'topic covered', 'clean_topic']
    topic_col = next((c for c in possible_topic_cols if c in df.columns), None)

    target_topics = [
        'Institutional Relations', 'Media', 'Campaign', 
        'Ideology', 'Political opposition', 'Culture', 'Policy'
    ]
    
    df['clean_topic'] = df[topic_col].astype(str).str.strip()
    df = df[df['clean_topic'].str.lower().isin([t.lower() for t in target_topics])]
    
    df['text_content'] = df['title'].fillna('') + " " + df['description'].fillna('')

    grouped_text = df.groupby('clean_topic')['text_content'].apply(lambda x: " ".join(x)).reset_index()

    custom_stop_words = list(ENGLISH_STOP_WORDS) + [
        'mamdani', 'zohran', 'mayor', 'nyc', 'donald', 'president','house',"wants",
        'elect', 'election','mayoral', 'said', 'says', 'win', 'wins', 'new', 'york', 'city', 'meet'
    ]

    tfidf_vectorizer = TfidfVectorizer(stop_words=custom_stop_words)
    tfidf_matrix = tfidf_vectorizer.fit_transform(grouped_text['text_content'])
    feature_names = tfidf_vectorizer.get_feature_names_out()

    results_list = []

    for i, row in grouped_text.iterrows():
        topic = row['clean_topic']
        tfidf_scores = tfidf_matrix[i]
        
        sorted_indices = tfidf_scores.toarray()[0].argsort()[::-1]
        
        top_words = [feature_names[idx] for idx in sorted_indices[:10]]
        keywords_string = ", ".join(top_words)
        
        results_list.append({
            'Topic': topic,
            'Top_10_Keywords': keywords_string
        })
    
    results_df = pd.DataFrame(results_list)
    results_df.to_csv(output_csv_path, index=False, encoding='utf-8')


except Exception as e:
    print(f"\n An unexpected error occurred: {e}")