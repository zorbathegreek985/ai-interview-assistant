from transformers import pipeline

class SentimentAnalyzer:
    def __init__(self):
        # Using a lightweight model for efficiency
        self.sentiment_pipeline = pipeline(
            "sentiment-analysis", 
            model="distilbert-base-uncased-finetuned-sst-2-english"
        )

    def analyze(self, text):
        if not text or len(text.strip()) == 0:
            return {"label": "NEUTRAL", "score": 0.0}
        
        try:
            result = self.sentiment_pipeline(text[:512])[0]
            return result
        except Exception as e:
            print(f"Sentiment Analysis error: {e}")
            return {"label": "UNKNOWN", "score": 0.0}

    def get_sentiment_score(self, text):
        result = self.analyze(text)
        if result['label'] == 'POSITIVE':
            return result['score']
        elif result['label'] == 'NEGATIVE':
            return -result['score']
        return 0.0
