import json
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime
import re

# Configurar matplotlib para mostrar caracteres especiales
plt.rcParams['font.family'] = ['DejaVu Sans']
plt.style.use('seaborn-v0_8')

class SentimentAnalyzer:
    def __init__(self):
        # Palabras positivas adaptadas al contexto de guerra (paz, acuerdos, alto al fuego)
        self.positive_words = [
            'paz', 'alto el fuego', 'acuerdo', 'negociación', 'reconciliación', 'esperanza',
            'victoria', 'diplomacia', 'progreso', 'reconstrucción', 'solidaridad',
            'liberación', 'ayuda', 'cooperación', 'humanitario', 'justicia', 'unidad'
        ]
        # Palabras negativas adaptadas al contexto de guerra (conflicto, muerte, violencia)
        self.negative_words = [
            'guerra', 'bombardeo', 'ataque', 'misil', 'invasión', 'muerte', 'masacre',
            'destrucción', 'ocupación', 'terror', 'odio', 'represalia', 'sanción',
            'muertos', 'heridos', 'conflicto', 'crisis', 'horror', 'violencia'
        ]
        # Emojis positivos y negativos para este contexto
        self.positive_emojis = ['🕊️', '🤝', '✌️', '🌍', '🙏', '💙', '💛']
        self.negative_emojis = ['💣', '💥', '🩸', '😢', '⚰️', '🔥', '😡', '😨']

    def analyze_sentiment(self, text):
        """Analiza el sentimiento de un texto"""
        text_lower = text.lower()
        positive_score = 0
        negative_score = 0
        
        for word in self.positive_words:
            positive_score += len(re.findall(r'\b' + word + r'\b', text_lower))
        for word in self.negative_words:
            negative_score += len(re.findall(r'\b' + word + r'\b', text_lower))
        for emoji in self.positive_emojis:
            positive_score += text.count(emoji) * 2
        for emoji in self.negative_emojis:
            negative_score += text.count(emoji) * 2
        
        if positive_score > negative_score and positive_score > 0:
            if positive_score >= 3:
                return {'sentiment': 'muy_positivo', 'score': positive_score, 'emotion': 'Esperanzador'}
            return {'sentiment': 'positivo', 'score': positive_score, 'emotion': 'Optimista'}
        elif negative_score > positive_score and negative_score > 0:
            if negative_score >= 3:
                return {'sentiment': 'muy_negativo', 'score': negative_score, 'emotion': 'Alarmante'}
            return {'sentiment': 'negativo', 'score': negative_score, 'emotion': 'Preocupante'}
        else:
            return {'sentiment': 'neutral', 'score': max(positive_score, negative_score, 1), 'emotion': 'Neutral'}

def load_tweets_from_file(file_name):
    """Carga los tweets desde un archivo JSON"""
    try:
        with open(file_name, 'r', encoding='utf-8') as f:
            tweets = json.load(f)
        return tweets
    except FileNotFoundError:
        print(f"❌ ERROR: No se encontró el archivo {file_name}")
        return []
    except json.JSONDecodeError:
        print(f"❌ ERROR: El archivo {file_name} no contiene un JSON válido")
        return []

def main():
    # Ruta fija del archivo (puedes cambiarla por el JSON de tu interés)
    file_name = "Direccion del archivo json"

    tweets = load_tweets_from_file(file_name)
    
    if not tweets:
        print("⚠️ No hay datos para analizar.")
        return
    
    analyzer = SentimentAnalyzer()
    
    analyzed_tweets = []
    for tweet in tweets:
        analysis = analyzer.analyze_sentiment(tweet['text'])
        tweet['analysis'] = analysis
        analyzed_tweets.append(tweet)
    
    df = pd.DataFrame(analyzed_tweets)
    
    sentiment_counts = df['analysis'].apply(lambda x: x['sentiment']).value_counts()
    emotion_counts = df['analysis'].apply(lambda x: x['emotion']).value_counts()
    
    print("="*60)
    print("📊 ANÁLISIS DE SENTIMIENTOS - GUERRA UCRANIA/RUSIA")
    print("="*60)
    print(f"Total de tweets analizados: {len(analyzed_tweets)}")
    print(f"Fecha de análisis: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    for emotion, count in emotion_counts.items():
        print(f"• {emotion}: {count} tweets ({count/len(analyzed_tweets)*100:.1f}%)")
    
    plt.figure(figsize=(8,6))
    colors = ['#10B981' if 'positivo' in s else '#EF4444' if 'negativo' in s else '#6B7280' for s in sentiment_counts.index]
    plt.bar(sentiment_counts.index, sentiment_counts.values, color=colors)
    plt.title("Distribución de Sentimientos")
    plt.ylabel("Número de Tweets")
    plt.show()

if __name__ == "__main__":
    main()
