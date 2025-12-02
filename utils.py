"""
Funções utilitárias para web scraping
"""

import re
import hashlib
from datetime import datetime
from typing import Any, Dict, List, Optional
import unicodedata

def clean_text(text: str) -> str:
    """
    Limpa e normaliza texto
    
    Args:
        text (str): Texto para limpar
        
    Returns:
        str: Texto limpo
    """
    if not text:
        return ""
    
    # Remover caracteres especiais e normalizar
    text = unicodedata.normalize('NFKD', text)
    text = re.sub(r'\s+', ' ', text)  # Múltiplos espaços para um
    text = text.strip()
    
    return text

def generate_id(text: str, author: str) -> str:
    """
    Gera um ID único para uma citação
    
    Args:
        text (str): Texto da citação
        author (str): Autor da citação
        
    Returns:
        str: ID único
    """
    content = f"{text[:50]}{author}".encode('utf-8')
    return hashlib.md5(content).hexdigest()[:10]

def validate_quote(quote_data: Dict) -> bool:
    """
    Valida se uma citação tem dados mínimos
    
    Args:
        quote_data (Dict): Dados da citação
        
    Returns:
        bool: True se válido
    """
    required_fields = ['text', 'author']
    
    for field in required_fields:
        if field not in quote_data or not quote_data[field]:
            return False
    
    # Validar comprimento mínimo
    if len(quote_data.get('text', '')) < 10:
        return False
    
    return True

def format_tags(tags: List[str]) -> str:
    """
    Formata lista de tags para string
    
    Args:
        tags (List[str]): Lista de tags
        
    Returns:
        str: Tags formatadas
    """
    if not tags:
        return ""
    
    # Ordenar e remover duplicatas
    unique_tags = sorted(set(tags))
    return ', '.join(unique_tags)

def calculate_reading_time(word_count: int) -> float:
    """
    Calcula tempo estimado de leitura
    
    Args:
        word_count (int): Número de palavras
        
    Returns:
        float: Tempo em segundos
    """
    words_per_minute = 200
    minutes = word_count / words_per_minute
    return minutes * 60

def extract_hashtags(text: str) -> List[str]:
    """
    Extrai hashtags do texto
    
    Args:
        text (str): Texto para analisar
        
    Returns:
        List[str]: Lista de hashtags
    """
    hashtags = re.findall(r'#(\w+)', text)
    return hashtags

def get_current_timestamp() -> str:
    """
    Retorna timestamp atual formatado
    
    Returns:
        str: Timestamp
    """
    return datetime.now().isoformat()