import tweepy
import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import time
import os
from collections import Counter
import re
from textblob import TextBlob  # Para análisis de sentimientos

class XDataExtractor:
    def __init__(self, bearer_token):
        """
        Inicializa el extractor de datos de X
        """
        self.bearer_token = bearer_token
        self.client = tweepy.Client(bearer_token=bearer_token, wait_on_rate_limit=True)
        self.data_folder = "x_data"
        if not os.path.exists(self.data_folder):
            os.makedirs(self.data_folder)
        self.verify_credentials()
    
    def verify_credentials(self):
        """Verifica que las credenciales sean válidas"""
        try:
            response = self.client.get_me()
            if response and response.data:
                print(f"✅ Conexión exitosa. Usuario: @{response.data.username}")
                return True
            else:
                print("⚠ Token válido pero sin acceso a información del usuario")
                return True
        except tweepy.Forbidden as e:
            print(f"❌ Error 403 Forbidden: {e}")
            return False
        except tweepy.Unauthorized as e:
            print(f"❌ Error de autorización: {e}")
            return False
        except Exception as e:
            print(f"⚠ No se pudo verificar credenciales: {e}")
            return True

    def search_tweets(self, query, max_results=100, include_lang=True):
        """Busca tweets usando una query específica"""
        try:
            if include_lang and "lang:" not in query:
                final_query = f"{query} lang:es"
            else:
                final_query = query
            
            print(f"🔍 Buscando con query: {final_query}")
            
            tweets = tweepy.Paginator(
                self.client.search_recent_tweets,
                query=final_query,
                tweet_fields=['created_at', 'author_id', 'public_metrics', 'lang'],
                max_results=min(max_results, 100)
            ).flatten(limit=max_results)
            
            tweet_list = []
            for tweet in tweets:
                public_metrics = getattr(tweet, 'public_metrics', {})
                tweet_list.append({
                    'id': str(tweet.id),
                    'text': tweet.text,
                    'created_at': tweet.created_at.isoformat() if tweet.created_at else None,
                    'author_id': str(tweet.author_id) if hasattr(tweet, 'author_id') else None,
                    'retweet_count': public_metrics.get('retweet_count', 0),
                    'like_count': public_metrics.get('like_count', 0),
                    'reply_count': public_metrics.get('reply_count', 0),
                    'quote_count': public_metrics.get('quote_count', 0),
                    'lang': getattr(tweet, 'lang', 'unknown')
                })
            
            print(f"✅ Extraídos {len(tweet_list)} tweets exitosamente")
            return tweet_list
        except Exception as e:
            print(f"❌ Error inesperado: {e}")
            return []

    def search_with_fallback(self, base_query, max_results=100):
        """Busca tweets con estrategia de fallback"""
        queries_to_try = [
            f"{base_query} lang:es -is:retweet",
            f"{base_query} -is:retweet",
            base_query,
            "python -is:retweet",
        ]
        for query in queries_to_try:
            tweets = self.search_tweets(query, max_results, include_lang=False)
            if tweets:
                return tweets
            time.sleep(2)
        return []

    def save_to_json(self, data, filename):
        """Guarda datos en archivo JSON"""
        filepath = os.path.join(self.data_folder, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"💾 Datos guardados en: {filepath}")
        return True

    def analyze_tweet_metrics(self, tweets_data):
        """Analiza métricas de engagement"""
        if not tweets_data:
            return {'error': 'No hay datos para analizar'}
        df = pd.DataFrame(tweets_data)
        numeric_cols = ['like_count', 'retweet_count', 'reply_count', 'quote_count']
        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        analysis = {
            'total_tweets': len(df),
            'avg_likes': float(df['like_count'].mean()),
            'avg_retweets': float(df['retweet_count'].mean()),
            'avg_replies': float(df['reply_count'].mean()),
            'avg_quotes': float(df['quote_count'].mean()),
            'engagement_stats': {
                'total_likes': int(df['like_count'].sum()),
                'total_retweets': int(df['retweet_count'].sum()),
                'total_replies': int(df['reply_count'].sum()),
                'total_quotes': int(df['quote_count'].sum())
            }
        }
        return analysis

    def analyze_sentiment(self, tweets_data):
        """Analiza el sentimiento de los tweets"""
        positive, negative, neutral = 0, 0, 0
        for tweet in tweets_data:
            polarity = TextBlob(tweet['text']).sentiment.polarity
            if polarity > 0.1:
                positive += 1
            elif polarity < -0.1:
                negative += 1
            else:
                neutral += 1
        return {"positivo": positive, "negativo": negative, "neutral": neutral}

    def analyze_temporal_trends(self, tweets_data):
        """Analiza tendencias temporales"""
        df = pd.DataFrame(tweets_data)
        df = df[df['created_at'].notna()]
        if df.empty:
            return {'error': 'No hay tweets con fecha válida'}
        df['created_at'] = pd.to_datetime(df['created_at'])
        df['hour'] = df['created_at'].dt.hour
        return df.groupby('hour').size().to_dict()

    def create_visualizations(self, tweets_data, analysis_data, sentiment_data):
        """Crea visualizaciones mejoradas"""
        if not tweets_data or len(tweets_data) < 5:
            print("⚠ No hay suficientes datos para crear visualizaciones")
            return
        df = pd.DataFrame(tweets_data)
        df['created_at'] = pd.to_datetime(df['created_at'])
        df['hour'] = df['created_at'].dt.hour

        plt.style.use('default')
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Análisis de Datos de X (Twitter)', fontsize=16, fontweight='bold')

        # Gráfico 1: Pie chart de sentimientos
        axes[0, 0].pie(
            sentiment_data.values(),
            labels=sentiment_data.keys(),
            autopct='%1.1f%%',
            colors=['#2ecc71', '#e74c3c', '#95a5a6']
        )
        axes[0, 0].set_title("Distribución de Sentimientos")

        # Gráfico 2: Boxplot de retweets
        sns.boxplot(ax=axes[0, 1], x=df['retweet_count'], color='skyblue')
        axes[0, 1].set_title("Distribución de Retweets")

        # Gráfico 3: Tweets por hora
        hourly_counts = df.groupby('hour').size()
        sns.lineplot(ax=axes[1, 0], x=hourly_counts.index, y=hourly_counts.values, marker='o')
        axes[1, 0].set_title("Tweets por Hora del Día")
        axes[1, 0].set_xlabel("Hora")
        axes[1, 0].set_ylabel("Número de Tweets")

        # Gráfico 4: Top 10 tweets por likes
        top_tweets = df.nlargest(10, 'like_count')
        sns.barplot(ax=axes[1, 1], y=top_tweets['text'].str[:50], x=top_tweets['like_count'], palette="viridis")
        axes[1, 1].set_title("Top 10 Tweets por Likes")
        axes[1, 1].set_xlabel("Número de Likes")
        axes[1, 1].set_ylabel("Tweet (corto)")

        plt.tight_layout()
        output_path = os.path.join(self.data_folder, 'analisis_visual_mejorado.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"📊 Visualizaciones guardadas en: {output_path}")
        plt.show()

def run_complete_analysis():
    print("🚀 EXTRACTOR DE DATOS DE X (TWITTER)")
    print("=" * 50)
    BEARER_TOKEN = "xxxxxxx"  # ⚠ REEMPLAZA POR TU TOKEN
    if BEARER_TOKEN == "TU_BEARER_TOKEN":
        print("❌ ERROR: Debes configurar tu Bearer Token")
        return
    try:
        extractor = XDataExtractor(BEARER_TOKEN)
        queries_to_test = ["guerra ucrania rusia", "ucrania rusia conflicto", "ucrania rusia guerra lang:es"]
        tweets = []
        for query in queries_to_test:
            result = extractor.search_with_fallback(query, 50)
            if result:
                tweets = result
                break
        if not tweets:
            print("❌ No se pudieron extraer tweets")
            return
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        extractor.save_to_json(tweets, f"tweets_{timestamp}.json")
        metrics = extractor.analyze_tweet_metrics(tweets)
        sentiment = extractor.analyze_sentiment(tweets)
        extractor.create_visualizations(tweets, metrics, sentiment)
    except Exception as e:
        print(f"❌ Error general en el análisis: {e}")

if __name__ == "__main__":
    run_complete_analysis()
