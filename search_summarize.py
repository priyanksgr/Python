import requests
from bs4 import BeautifulSoup
from transformers import pipeline

def search_articles(query, num_results=5):
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}&num={num_results}"
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")
    links = []
    for g in soup.find_all('div', class_='g'):
        a_tag = g.find('a')
        if a_tag and a_tag['href'].startswith('http'):
            links.append(a_tag['href'])
    return links

def fetch_article_text(url):
    response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
    soup = BeautifulSoup(response.text, "html.parser")
    paragraphs = soup.find_all('p')
    text = ' '.join([p.get_text() for p in paragraphs])
    return text

def summarize_text(text):
    summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
    summary = summarizer(text[:1024], max_length=130, min_length=30, do_sample=False)
    return summary[0]['summary_text']

if __name__ == "__main__":
    query = "affiliate marketing articles"
    print("Searching for articles...")
    articles = search_articles(query)
    if not articles:
        print("No articles found.")
    else:
        print(f"Summarizing article: {articles[0]}")
        article_text = fetch_article_text(articles[0])
        if article_text:
            summary = summarize_text(article_text)
            print("Summary:")
            print(summary)
        else:
            print("Could not fetch article text.")