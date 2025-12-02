"""
Configurações do sistema de web scraping
"""

# Configurações de scraping
SCRAPING_CONFIG = {
    'base_url': 'https://quotes.toscrape.com',
    'max_pages': 10,
    'request_delay': 1.0,  # segundos entre requests
    'timeout': 10,  # segundos
    'max_retries': 3,
    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
}

# Configurações de exportação
EXPORT_CONFIG = {
    'formats': ['csv', 'json', 'excel'],
    'output_dir': 'exports/',
    'encoding': 'utf-8',
    'include_timestamp': True,
}

# Configurações de análise
ANALYSIS_CONFIG = {
    'min_text_length': 10,
    'max_text_length': 500,
    'excluded_tags': ['test', 'debug'],
    'sample_size': 5,
}

# Palavras-chave para análise
KEYWORDS = {
    'positive': ['love', 'happy', 'success', 'hope', 'joy'],
    'negative': ['death', 'sad', 'pain', 'fear', 'anger'],
    'topics': ['life', 'philosophy', 'science', 'art', 'nature'],
}