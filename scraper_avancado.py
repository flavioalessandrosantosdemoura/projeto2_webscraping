"""
Sistema Avançado de Web Scraping para Coleta de Dados Estruturados
Autor: [Seu Nome] - Analista de Dados
Descrição: Coleta, processa e analisa citações do site Quotes to Scrape
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
from datetime import datetime
import time
import json
import csv
import os
import logging
from typing import List, Dict, Optional, Tuple
import re
from tqdm import tqdm
import random
from pathlib import Path
import sys

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/scraping.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class QuoteScraper:
    """
    Classe principal para scraping avançado de citações
    """
    
    def __init__(self, base_url: str = "https://quotes.toscrape.com"):
        """
        Inicializa o scraper com configurações básicas
        
        Args:
            base_url (str): URL base do site
        """
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
        })
        
        # Configurações
        self.max_retries = 3
        self.delay_between_requests = 1  # segundo
        self.timeout = 10  # segundos
        
        # Criar diretórios necessários
        self._setup_directories()
        
        logger.info(f"Scraper inicializado para: {base_url}")
    
    def _setup_directories(self):
        """Cria os diretórios necessários para armazenamento"""
        directories = ['data/raw', 'data/processed', 'logs', 'reports', 'exports']
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def _make_request(self, url: str, retry_count: int = 0) -> Optional[requests.Response]:
        """
        Faz uma requisição HTTP com tratamento de erros e retry
        
        Args:
            url (str): URL para requisição
            retry_count (int): Contador de tentativas
            
        Returns:
            Optional[requests.Response]: Resposta da requisição ou None
        """
        try:
            response = self.session.get(
                url, 
                timeout=self.timeout,
                allow_redirects=True
            )
            response.raise_for_status()
            
            # Verificar conteúdo
            if not response.text or len(response.text) < 100:
                logger.warning(f"Resposta muito curta para {url}")
                return None
                
            logger.debug(f"Requisição bem-sucedida: {url} - Status: {response.status_code}")
            return response
            
        except requests.exceptions.RequestException as e:
            if retry_count < self.max_retries:
                wait_time = self.delay_between_requests * (2 ** retry_count)
                logger.warning(f"Tentativa {retry_count + 1} falhou para {url}. Aguardando {wait_time}s... Erro: {e}")
                time.sleep(wait_time)
                return self._make_request(url, retry_count + 1)
            else:
                logger.error(f"Falha após {self.max_retries} tentativas para {url}: {e}")
                return None
    
    def scrape_quotes_page(self, page_num: int = 1) -> List[Dict]:
        """
        Coleta citações de uma página específica
        
        Args:
            page_num (int): Número da página
            
        Returns:
            List[Dict]: Lista de dicionários com citações
        """
        if page_num == 1:
            url = self.base_url
        else:
            url = f"{self.base_url}/page/{page_num}/"
        
        logger.info(f"Coletando página {page_num}: {url}")
        
        response = self._make_request(url)
        if not response:
            return []
        
        soup = BeautifulSoup(response.text, 'html.parser')
        quotes = []
        
        # Encontrar todas as citações
        quote_elements = soup.find_all('div', class_='quote')
        
        if not quote_elements:
            logger.warning(f"Nenhuma citação encontrada na página {page_num}")
            return []
        
        for quote_element in quote_elements:
            try:
                quote_data = self._extract_quote_data(quote_element)
                if quote_data:
                    quotes.append(quote_data)
            except Exception as e:
                logger.error(f"Erro ao extrair citação: {e}")
                continue
        
        logger.info(f"Coletadas {len(quotes)} citações da página {page_num}")
        return quotes
    
    def _extract_quote_data(self, quote_element) -> Optional[Dict]:
        """
        Extrai dados estruturados de um elemento de citação
        
        Args:
            quote_element: Elemento BeautifulSoup da citação
            
        Returns:
            Optional[Dict]: Dados estruturados da citação
        """
        try:
            # Texto da citação
            text_elem = quote_element.find('span', class_='text')
            text = text_elem.get_text(strip=True) if text_elem else None
            
            # Autor
            author_elem = quote_element.find('small', class_='author')
            author = author_elem.get_text(strip=True) if author_elem else None
            
            # Tags
            tags_elem = quote_element.find('div', class_='tags')
            tags = []
            if tags_elem:
                tag_links = tags_elem.find_all('a', class_='tag')
                tags = [tag.get_text(strip=True) for tag in tag_links]
            
            # Link do autor
            author_link_elem = quote_element.find('a')
            author_link = None
            if author_link_elem and 'href' in author_link_elem.attrs:
                author_link = self.base_url + author_link_elem['href']
            
            # Data de extração
            extraction_date = datetime.now().isoformat()
            
            # Processamento adicional do texto
            text_length = len(text) if text else 0
            word_count = len(text.split()) if text else 0
            
            # Verificar se tem aspas especiais
            has_special_quotes = '“' in text if text else False
            
            # Popularidade baseada em tags
            popularity_score = len(tags) * 10
            
            if not text or not author:
                logger.warning("Citação sem texto ou autor")
                return None
            
            return {
                'text': text,
                'author': author,
                'author_link': author_link,
                'tags': tags,
                'tag_count': len(tags),
                'tags_str': ', '.join(tags),
                'text_length': text_length,
                'word_count': word_count,
                'has_special_quotes': has_special_quotes,
                'popularity_score': popularity_score,
                'extraction_date': extraction_date,
                'extraction_timestamp': datetime.now().timestamp()
            }
            
        except Exception as e:
            logger.error(f"Erro na extração de dados: {e}")
            return None
    
    def scrape_all_pages(self, max_pages: int = 10) -> List[Dict]:
        """
        Coleta citações de todas as páginas disponíveis
        
        Args:
            max_pages (int): Número máximo de páginas para coletar
            
        Returns:
            List[Dict]: Todas as citações coletadas
        """
        all_quotes = []
        page_num = 1
        
        logger.info(f"Iniciando coleta de até {max_pages} páginas")
        
        with tqdm(total=max_pages, desc="Coletando páginas", unit="página") as pbar:
            while page_num <= max_pages:
                page_quotes = self.scrape_quotes_page(page_num)
                
                if not page_quotes:
                    logger.info(f"Nenhuma citação na página {page_num}. Encerrando.")
                    break
                
                all_quotes.extend(page_quotes)
                
                # Verificar se há próxima página
                if page_num == 1:
                    # Verificar na primeira página quantas páginas existem
                    try:
                        response = self._make_request(self.base_url)
                        if response:
                            soup = BeautifulSoup(response.text, 'html.parser')
                            pager = soup.find('ul', class_='pager')
                            if pager:
                                page_links = pager.find_all('a')
                                last_page = max([int(link.text) for link in page_links if link.text.isdigit()], default=1)
                                max_pages = min(max_pages, last_page)
                                pbar.total = max_pages
                    except:
                        pass
                
                # Delay entre páginas para não sobrecarregar o servidor
                time.sleep(self.delay_between_requests + random.uniform(0, 0.5))
                
                page_num += 1
                pbar.update(1)
        
        logger.info(f"Coleta concluída! Total de {len(all_quotes)} citações coletadas de {page_num-1} páginas")
        return all_quotes
    
    def scrape_author_details(self, author_url: str) -> Optional[Dict]:
        """
        Coleta detalhes adicionais de um autor
        
        Args:
            author_url (str): URL da página do autor
            
        Returns:
            Optional[Dict]: Detalhes do autor
        """
        logger.info(f"Coletando detalhes do autor: {author_url}")
        
        response = self._make_request(author_url)
        if not response:
            return None
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        try:
            # Nome do autor
            name_elem = soup.find('h3', class_='author-title')
            name = name_elem.get_text(strip=True) if name_elem else None
            
            # Data de nascimento
            birth_elem = soup.find('span', class_='author-born-date')
            birth_date = birth_elem.get_text(strip=True) if birth_elem else None
            
            # Local de nascimento
            location_elem = soup.find('span', class_='author-born-location')
            birth_location = location_elem.get_text(strip=True) if location_elem else None
            
            # Descrição
            description_elem = soup.find('div', class_='author-description')
            description = description_elem.get_text(strip=True) if description_elem else None
            description_length = len(description) if description else 0
            
            return {
                'name': name,
                'birth_date': birth_date,
                'birth_location': birth_location,
                'description': description,
                'description_length': description_length,
                'author_url': author_url,
                'extraction_date': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Erro ao coletar detalhes do autor: {e}")
            return None
    
    def enrich_quotes_with_authors(self, quotes: List[Dict]) -> List[Dict]:
        """
        Enriquece as citações com dados dos autores
        
        Args:
            quotes (List[Dict]): Lista de citações
            
        Returns:
            List[Dict]: Citações enriquecidas
        """
        enriched_quotes = []
        author_cache = {}
        
        logger.info(f"Iniciando enriquecimento de {len(quotes)} citações")
        
        for quote in tqdm(quotes, desc="Enriquecendo citações", unit="citação"):
            author_link = quote.get('author_link')
            
            if author_link and author_link not in author_cache:
                author_details = self.scrape_author_details(author_link)
                if author_details:
                    author_cache[author_link] = author_details
                time.sleep(0.5)  # Delay para não sobrecarregar
            
            if author_link in author_cache:
                quote.update(author_cache[author_link])
            
            enriched_quotes.append(quote)
        
        logger.info(f"Enriquecimento concluído! {len(author_cache)} autores coletados")
        return enriched_quotes
    
    def save_to_csv(self, data: List[Dict], filename: str):
        """
        Salva dados em arquivo CSV
        
        Args:
            data (List[Dict]): Dados para salvar
            filename (str): Nome do arquivo
        """
        if not data:
            logger.warning("Nenhum dado para salvar")
            return
        
        filepath = f"data/raw/{filename}"
        
        try:
            df = pd.DataFrame(data)
            df.to_csv(filepath, index=False, encoding='utf-8')
            logger.info(f"Dados salvos em CSV: {filepath} ({len(data)} registros)")
        except Exception as e:
            logger.error(f"Erro ao salvar CSV: {e}")
    
    def save_to_json(self, data: List[Dict], filename: str):
        """
        Salva dados em arquivo JSON
        
        Args:
            data (List[Dict]): Dados para salvar
            filename (str): Nome do arquivo
        """
        if not data:
            logger.warning("Nenhum dado para salvar")
            return
        
        filepath = f"data/raw/{filename}"
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"Dados salvos em JSON: {filepath} ({len(data)} registros)")
        except Exception as e:
            logger.error(f"Erro ao salvar JSON: {e}")
    
    def save_to_excel(self, data: List[Dict], filename: str):
        """
        Salva dados em arquivo Excel
        
        Args:
            data (List[Dict]): Dados para salvar
            filename (str): Nome do arquivo
        """
        if not data:
            logger.warning("Nenhum dado para salvar")
            return
        
        filepath = f"exports/{filename}"
        
        try:
            df = pd.DataFrame(data)
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Citações', index=False)
                
                # Adicionar análise resumida
                summary = self._generate_summary(df)
                summary_df = pd.DataFrame([summary])
                summary_df.to_excel(writer, sheet_name='Resumo', index=False)
                
                # Adicionar estatísticas por autor
                if 'author' in df.columns:
                    author_stats = df['author'].value_counts().reset_index()
                    author_stats.columns = ['Autor', 'Quantidade']
                    author_stats.to_excel(writer, sheet_name='Autores', index=False)
                
                # Adicionar estatísticas por tag
                if 'tags' in df.columns:
                    all_tags = []
                    for tags in df['tags']:
                        if isinstance(tags, list):
                            all_tags.extend(tags)
                    
                    from collections import Counter
                    tag_stats = Counter(all_tags)
                    tag_df = pd.DataFrame(tag_stats.items(), columns=['Tag', 'Quantidade'])
                    tag_df = tag_df.sort_values('Quantidade', ascending=False)
                    tag_df.to_excel(writer, sheet_name='Tags', index=False)
            
            logger.info(f"Dados salvos em Excel: {filepath}")
        except Exception as e:
            logger.error(f"Erro ao salvar Excel: {e}")
    
    def _generate_summary(self, df: pd.DataFrame) -> Dict:
        """
        Gera um resumo dos dados coletados
        
        Args:
            df (pd.DataFrame): DataFrame com os dados
            
        Returns:
            Dict: Dicionário com estatísticas
        """
        summary = {
            'total_quotes': len(df),
            'unique_authors': df['author'].nunique() if 'author' in df.columns else 0,
            'unique_tags': len(set(tag for tags in df['tags'] for tag in tags)) if 'tags' in df.columns else 0,
            'avg_text_length': df['text_length'].mean() if 'text_length' in df.columns else 0,
            'avg_word_count': df['word_count'].mean() if 'word_count' in df.columns else 0,
            'most_common_author': df['author'].mode()[0] if 'author' in df.columns and not df['author'].mode().empty else 'N/A',
            'most_quotes_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'data_version': '1.0'
        }
        return summary
    
    def analyze_data(self, df: pd.DataFrame):
        """
        Realiza análise exploratória dos dados
        
        Args:
            df (pd.DataFrame): DataFrame com os dados
        """
        logger.info("Iniciando análise exploratória...")
        
        analysis_results = {}
        
        # Estatísticas básicas
        analysis_results['total_quotes'] = len(df)
        analysis_results['total_authors'] = df['author'].nunique() if 'author' in df.columns else 0
        
        # Análise de autores
        if 'author' in df.columns:
            author_counts = df['author'].value_counts()
            analysis_results['top_5_authors'] = author_counts.head(5).to_dict()
            analysis_results['author_with_most_quotes'] = author_counts.index[0]
            analysis_results['quotes_by_top_author'] = int(author_counts.iloc[0])
        
        # Análise de tags
        if 'tags' in df.columns:
            all_tags = []
            for tags in df['tags']:
                if isinstance(tags, list):
                    all_tags.extend(tags)
            
            from collections import Counter
            tag_counts = Counter(all_tags)
            analysis_results['total_unique_tags'] = len(tag_counts)
            analysis_results['top_10_tags'] = dict(tag_counts.most_common(10))
            analysis_results['most_common_tag'] = tag_counts.most_common(1)[0][0] if tag_counts else 'N/A'
        
        # Análise de texto
        if 'text_length' in df.columns:
            analysis_results['avg_text_length'] = float(df['text_length'].mean())
            analysis_results['max_text_length'] = int(df['text_length'].max())
            analysis_results['min_text_length'] = int(df['text_length'].min())
        
        if 'word_count' in df.columns:
            analysis_results['avg_word_count'] = float(df['word_count'].mean())
            analysis_results['total_words'] = int(df['word_count'].sum())
        
        # Salvar análise
        analysis_file = f"reports/analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(analysis_file, 'w', encoding='utf-8') as f:
            json.dump(analysis_results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Análise salva em: {analysis_file}")
        
        # Gerar relatório em texto
        self._generate_text_report(analysis_results, df)
        
        return analysis_results
    
    def _generate_text_report(self, analysis: Dict, df: pd.DataFrame):
        """
        Gera um relatório em texto formatado
        
        Args:
            analysis (Dict): Resultados da análise
            df (pd.DataFrame): DataFrame com os dados
        """
        report_file = f"reports/report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("RELATÓRIO DE ANÁLISE DE CITAÇÕES\n")
            f.write("=" * 60 + "\n\n")
            
            f.write(f"Data da análise: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total de citações coletadas: {analysis.get('total_quotes', 0):,}\n")
            f.write(f"Total de autores únicos: {analysis.get('total_authors', 0):,}\n\n")
            
            f.write("-" * 40 + "\n")
            f.write("TOP 5 AUTORES\n")
            f.write("-" * 40 + "\n")
            for author, count in analysis.get('top_5_authors', {}).items():
                f.write(f"  {author}: {count} citação(ões)\n")
            
            f.write("\n" + "-" * 40 + "\n")
            f.write("TOP 10 TAGS\n")
            f.write("-" * 40 + "\n")
            for tag, count in analysis.get('top_10_tags', {}).items():
                f.write(f"  {tag}: {count} ocorrência(s)\n")
            
            f.write("\n" + "-" * 40 + "\n")
            f.write("ESTATÍSTICAS DE TEXTO\n")
            f.write("-" * 40 + "\n")
            f.write(f"  Comprimento médio: {analysis.get('avg_text_length', 0):.1f} caracteres\n")
            f.write(f"  Palavras médias por citação: {analysis.get('avg_word_count', 0):.1f}\n")
            f.write(f"  Total de palavras coletadas: {analysis.get('total_words', 0):,}\n")
            
            f.write("\n" + "=" * 60 + "\n")
            f.write("EXEMPLOS DE CITAÇÕES\n")
            f.write("=" * 60 + "\n\n")
            
            # Exemplos aleatórios
            if len(df) > 0:
                samples = df.sample(min(3, len(df)))
                for idx, row in samples.iterrows():
                    f.write(f"Autor: {row.get('author', 'Desconhecido')}\n")
                    f.write(f"Citação: {row.get('text', '')}\n")
                    f.write(f"Tags: {', '.join(row.get('tags', [])) if row.get('tags') else 'Nenhuma'}\n")
                    f.write("-" * 40 + "\n")
        
        logger.info(f"Relatório em texto gerado: {report_file}")

def run_complete_scraping():
    """
    Executa o scraping completo com todas as funcionalidades
    """
    print("\n" + "="*60)
    print("🚀 SISTEMA AVANÇADO DE WEB SCRAPING")
    print("="*60 + "\n")
    
    try:
        # Inicializar scraper
        scraper = QuoteScraper()
        
        # 1. Coletar citações de todas as páginas
        print("📖 Passo 1: Coletando citações...")
        quotes = scraper.scrape_all_pages(max_pages=10)
        
        if not quotes:
            print("❌ Nenhuma citação coletada. Encerrando.")
            return
        
        # 2. Salvar dados brutos
        print("\n💾 Passo 2: Salvando dados brutos...")
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        scraper.save_to_csv(quotes, f'quotes_raw_{timestamp}.csv')
        scraper.save_to_json(quotes, f'quotes_raw_{timestamp}.json')
        
        # 3. Enriquecer com dados dos autores
        print("\n👤 Passo 3: Coletando detalhes dos autores...")
        enriched_quotes = scraper.enrich_quotes_with_authors(quotes)
        
        # 4. Salvar dados enriquecidos
        print("\n💾 Passo 4: Salvando dados enriquecidos...")
        scraper.save_to_csv(enriched_quotes, f'quotes_enriched_{timestamp}.csv')
        scraper.save_to_json(enriched_quotes, f'quotes_enriched_{timestamp}.json')
        
        # 5. Converter para DataFrame
        df = pd.DataFrame(enriched_quotes)
        
        # 6. Análise exploratória
        print("\n📊 Passo 5: Realizando análise exploratória...")
        analysis = scraper.analyze_data(df)
        
        # 7. Exportar para Excel com múltiplas abas
        print("\n📁 Passo 6: Exportando para Excel...")
        scraper.save_to_excel(enriched_quotes, f'quotes_complete_{timestamp}.xlsx')
        
        # 8. Resumo final
        print("\n" + "="*60)
        print("✅ SCRAPING CONCLUÍDO COM SUCESSO!")
        print("="*60)
        print(f"\n📊 RESUMO FINAL:")
        print(f"   • Citações coletadas: {len(enriched_quotes):,}")
        print(f"   • Autores únicos: {df['author'].nunique() if 'author' in df.columns else 0:,}")
        print(f"   • Tags únicas: {analysis.get('total_unique_tags', 0):,}")
        print(f"   • Autor mais frequente: {analysis.get('author_with_most_quotes', 'N/A')}")
        print(f"\n📁 ARQUIVOS GERADOS:")
        print(f"   • CSV/JSON brutos: data/raw/quotes_raw_{timestamp}.*")
        print(f"   • CSV/JSON enriquecidos: data/raw/quotes_enriched_{timestamp}.*")
        print(f"   • Excel completo: exports/quotes_complete_{timestamp}.xlsx")
        print(f"   • Relatórios: reports/")
        print(f"   • Logs: logs/scraping.log")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Scraping interrompido pelo usuário.")
    except Exception as e:
        logger.error(f"Erro durante o scraping: {e}")
        print(f"\n❌ Ocorreu um erro: {e}")

def run_simple_scraping():
    """
    Executa uma versão simplificada do scraping
    """
    print("\n🔍 Executando scraping simplificado...")
    
    scraper = QuoteScraper()
    quotes = scraper.scrape_all_pages(max_pages=2)
    
    if quotes:
        df = pd.DataFrame(quotes)
        print(f"\n📊 Coletadas {len(quotes)} citações:")
        print(f"   • Autores: {df['author'].nunique()}")
        print(f"   • Média de tags: {df['tag_count'].mean():.1f}")
        
        # Mostrar algumas citações
        print("\n📝 Exemplos de citações coletadas:")
        for i, quote in enumerate(quotes[:3], 1):
            print(f"\n{i}. {quote['text'][:100]}...")
            print(f"   👤 Autor: {quote['author']}")
            print(f"   🏷️  Tags: {', '.join(quote['tags'][:3])}")

def main():
    """
    Função principal com menu interativo
    """
    print("\n" + "="*60)
    print("🌐 SISTEMA DE WEB SCRAPING - QUOTES TO SCRAPE")
    print("="*60)
    
    while True:
        print("\n📋 MENU PRINCIPAL:")
        print("1. 🔄 Executar scraping completo (recomendado para portfólio)")
        print("2. 🔍 Executar scraping simplificado")
        print("3. 📊 Analisar dados existentes")
        print("4. 📝 Ver exemplo de citação processada")
        print("5. 🚪 Sair")
        
        choice = input("\nEscolha uma opção (1-5): ").strip()
        
        if choice == '1':
            run_complete_scraping()
        elif choice == '2':
            run_simple_scraping()
        elif choice == '3':
            analyze_existing_data()
        elif choice == '4':
            show_example()
        elif choice == '5':
            print("\n👋 Encerrando o sistema. Até logo!")
            break
        else:
            print("❌ Opção inválida. Tente novamente.")

def analyze_existing_data():
    """
    Analisa dados já coletados anteriormente
    """
    import glob
    
    csv_files = glob.glob("data/raw/*.csv")
    
    if not csv_files:
        print("❌ Nenhum arquivo CSV encontrado na pasta data/raw/")
        return
    
    print("\n📁 Arquivos disponíveis para análise:")
    for i, file in enumerate(csv_files, 1):
        print(f"{i}. {file}")
    
    try:
        choice = int(input("\nEscolha o arquivo (número): ")) - 1
        if 0 <= choice < len(csv_files):
            df = pd.read_csv(csv_files[choice])
            
            scraper = QuoteScraper()
            analysis = scraper.analyze_data(df)
            
            print(f"\n📊 Análise do arquivo: {csv_files[choice]}")
            print(f"   • Total de registros: {len(df):,}")
            print(f"   • Autores únicos: {analysis.get('total_authors', 0):,}")
            print(f"   • Autor mais citado: {analysis.get('author_with_most_quotes', 'N/A')}")
        else:
            print("❌ Escolha inválida.")
    except Exception as e:
        print(f"❌ Erro ao analisar dados: {e}")

def show_example():
    """
    Mostra um exemplo de citação processada
    """
    example_quote = {
        'text': 'The world as we have created it is a process of our thinking. It cannot be changed without changing our thinking.',
        'author': 'Albert Einstein',
        'author_link': 'https://quotes.toscrape.com/author/Albert-Einstein',
        'tags': ['change', 'deep-thoughts', 'thinking', 'world'],
        'tag_count': 4,
        'tags_str': 'change, deep-thoughts, thinking, world',
        'text_length': 98,
        'word_count': 18,
        'has_special_quotes': False,
        'popularity_score': 40,
        'extraction_date': datetime.now().isoformat(),
        'extraction_timestamp': datetime.now().timestamp(),
        'name': 'Albert Einstein',
        'birth_date': 'March 14, 1879',
        'birth_location': 'in Ulm, Germany',
        'description': 'In 1879, Albert Einstein was born in Ulm, Germany...',
        'description_length': 500
    }
    
    print("\n📝 EXEMPLO DE CITAÇÃO PROCESSSADA:")
    print("="*60)
    
    for key, value in example_quote.items():
        if key == 'tags' and isinstance(value, list):
            print(f"{key}: {', '.join(value)}")
        elif key == 'text':
            print(f"{key}: \"{value}\"")
        else:
            print(f"{key}: {value}")
    
    print("\n" + "="*60)
    print("Esta é a estrutura de dados que o sistema coleta e processa.")
    print("Cada citação tem mais de 15 campos diferentes para análise!")

if __name__ == "__main__":
    # Verificar dependências
    try:
        import requests
        import pandas as pd
        from bs4 import BeautifulSoup
    except ImportError as e:
        print(f"❌ Dependência não encontrada: {e}")
        print("📦 Instale as dependências com: pip install -r requirements.txt")
        sys.exit(1)
    
    # Criar diretórios se não existirem
    for directory in ['data/raw', 'data/processed', 'logs', 'reports', 'exports']:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    # Executar menu principal
    main()