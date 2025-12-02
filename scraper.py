"""
Web Scraping Básico - Versão Melhorada
Coleta citações do Quotes to Scrape com funcionalidades adicionais
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime

def main():
    """Função principal do scraping básico"""
    print("🌐 Iniciando scraping de citações...")
    
    url = "https://quotes.toscrape.com/"
    
    try:
        # Fazer requisição com headers
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  # Verificar erros HTTP
        
        # Parsear HTML
        soup = BeautifulSoup(response.text, "html.parser")
        
        quotes = []
        print(f"📖 Analisando página: {url}")
        
        # Coletar citações
        for quote_element in soup.select(".quote"):
            try:
                # Texto da citação
                text_element = quote_element.select_one(".text")
                text = text_element.text.strip() if text_element else "N/A"
                
                # Autor
                author_element = quote_element.select_one(".author")
                author = author_element.text.strip() if author_element else "Desconhecido"
                
                # Tags
                tags_element = quote_element.select_one(".tags")
                tags = []
                if tags_element:
                    tag_elements = tags_element.select(".tag")
                    tags = [tag.text.strip() for tag in tag_elements]
                
                # Adicionar à lista
                quotes.append({
                    "text": text,
                    "author": author,
                    "tags": tags,
                    "tag_count": len(tags),
                    "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
                
            except Exception as e:
                print(f"⚠️ Erro ao processar citação: {e}")
                continue
        
        # Mostrar resultados
        print(f"\n✅ Scraping concluído! {len(quotes)} citações coletadas.")
        
        # Exibir algumas citações
        print("\n📝 Exemplos de citações:")
        for i, quote in enumerate(quotes[:3], 1):
            print(f"\n{i}. \"{quote['text'][:80]}...\"")
            print(f"   👤 {quote['author']}")
            print(f"   🏷️  Tags: {', '.join(quote['tags'][:3])}")
        
        # Estatísticas básicas
        if quotes:
            df = pd.DataFrame(quotes)
            print(f"\n📊 Estatísticas:")
            print(f"   • Autores únicos: {df['author'].nunique()}")
            print(f"   • Total de tags: {df['tag_count'].sum()}")
            print(f"   • Média de tags por citação: {df['tag_count'].mean():.1f}")
            
            # Salvar em CSV
            csv_filename = f"quotes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            df.to_csv(csv_filename, index=False, encoding='utf-8')
            print(f"💾 Dados salvos em: {csv_filename}")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro de conexão: {e}")
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")

if __name__ == "__main__":
    main()