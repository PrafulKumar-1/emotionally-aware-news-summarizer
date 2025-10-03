import newspaper
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from transformers import pipeline
import torch
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Download necessary NLTK data (only needs to be done once)
try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('sentiment/vader_lexicon')
except LookupError:
    nltk.download('vader_lexicon')

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

def fetch_article(url):
    """Fetches and parses an article from a given URL."""
    try:
        article = newspaper.Article(url)
        article.download()
        article.parse()
        return article.text
    except Exception as e:
        print(f"Error fetching article: {e}")
        return None

def analyze_sentiment(text):
    """Analyzes the sentiment of a given text using NLTK's VADER."""
    sid = SentimentIntensityAnalyzer()
    scores = sid.polarity_scores(text)
    return scores

def summarize_text(text, num_sentences=3):
    """Summarizes the text using TF-IDF and cosine similarity."""
    sentences = nltk.sent_tokenize(text)
    vectorizer = TfidfVectorizer(stop_words='english')
    sentence_vectors = vectorizer.fit_transform(sentences)
    similarity_matrix = cosine_similarity(sentence_vectors)
    sentence_scores = sum(similarity_matrix)
    ranked_sentences = sorted(((sentence_scores[i],s) for i,s in enumerate(sentences)), reverse=True)
    summary = " ".join([s for _,s in ranked_sentences[:num_sentences]])
    return summary

def highlight_relevant_sentiment(summary, user_emotion):
    """Highlights sentences in the summary that align with the user's emotion."""
    sid = SentimentIntensityAnalyzer()
    highlighted_summary = ""
    for sentence in nltk.sent_tokenize(summary):
        scores = sid.polarity_scores(sentence)
        if user_emotion == "positive" and scores['compound'] > 0.2:
            highlighted_summary += f"\033[92m{sentence}\033[0m "  # Green highlight
        elif user_emotion == "negative" and scores['compound'] < -0.2:
            highlighted_summary += f"\033[91m{sentence}\033[0m "  # Red highlight
        else:
            highlighted_summary += sentence + " "
    return highlighted_summary

# Example Usage (replace with a real news URL)
article_url = "https://www.bbc.com/news/world-us-canada-67950482"
article_text = fetch_article(article_url)

if article_text:
    article_sentiment = analyze_sentiment(article_text)
    print("Article Sentiment:", article_sentiment)

    summary = summarize_text(article_text)
    print("\nSummary:", summary)

    # Simulate user emotion (replace with actual emotion detection)
    user_emotion = "positive"  # or "negative" or "neutral"
    highlighted_summary = highlight_relevant_sentiment(summary, user_emotion)
    print("\nHighlighted Summary (based on user emotion):", highlighted_summary)
else:
    print("Could not fetch and process the article.")