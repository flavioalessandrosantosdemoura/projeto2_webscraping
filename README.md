# 🌐 Sistema Avançado de Web Scraping para Análise de Dados

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Requests](https://img.shields.io/badge/Requests-2.31%2B-green)
![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup-4.12%2B-orange)
![Pandas](https://img.shields.io/badge/Pandas-2.0%2B-brightgreen)
![License](https://img.shields.io/badge/License-MIT-yellow)

Sistema profissional de web scraping para coleta, processamento e análise de dados estruturados de sites. Desenvolvido como projeto de portfólio para analista de dados.

## ✨ Funcionalidades Principais

### 🔍 **Coleta Inteligente**
- Scraping multi-página com paginação automática
- Tratamento de erros e sistema de retry
- Delay configurável entre requisições
- User-Agent rotativo (simulado)
- Coleta de dados aninhados (citações + autores)

### 🧹 **Processamento Avançado**
- Limpeza e normalização de texto
- Extração de metadados (comprimento, palavras, tags)
- Enriquecimento com dados adicionais
- Validação de integridade dos dados
- Geração de IDs únicos

### 📊 **Análise e Visualização**
- Estatísticas descritivas automáticas
- Top N autores e tags
- Métricas de texto (comprimento, palavras)
- Relatórios em múltiplos formatos
- Exportação para Excel com múltiplas abas

### 💾 **Exportação Multi-formato**
- CSV (UTF-8)
- JSON (estruturado)
- Excel (.xlsx com múltiplas abas)
- Relatórios em texto (.txt)
- Logs detalhados (.log)

## 🚀 Começando

### Pré-requisitos
- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)

### Instalação Rápida

1. **Clone ou baixe o projeto**
```bash
# Se estiver usando git
git clone https://github.com/seu-usuario/web-scraping-project.git
cd web-scraping-project
```

2. **Crie um ambiente virtual (recomendado)**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Instale as dependências**
```bash
pip install -r requirements.txt
```

4. **Execute o sistema**
```bash
python scraper_avancado.py
```

## 📁 Estrutura do Projeto

```
projeto-web-scraping/
├── scraper_avancado.py     # Sistema principal com todas as funcionalidades
├── scraper.py              # Versão simplificada original
├── config.py              # Configurações do sistema
├── utils.py               # Funções utilitárias
├── requirements.txt       # Dependências Python
├── README.md             # Esta documentação
├── .gitignore            # Arquivos ignorados pelo Git
│
├── data/                 # Dados coletados
│   ├── raw/             # Dados brutos (CSV, JSON)
│   └── processed/       # Dados processados (futuro uso)
│
├── logs/                # Logs de execução
├── reports/             # Relatórios de análise
├── exports/             # Arquivos exportados (Excel)
└── exemplos/           # Exemplos de uso e teste
```

## 🎯 Como Usar

### Menu Interativo
Execute o sistema principal para acesso ao menu interativo:

```bash
python scraper_avancado.py
```

Você verá o seguinte menu:
```
🌐 SISTEMA DE WEB SCRAPING - QUOTES TO SCRAPE
============================================================

📋 MENU PRINCIPAL:
1. 🔄 Executar scraping completo (recomendado para portfólio)
2. 🔍 Executar scraping simplificado
3. 📊 Analisar dados existentes
4. 📝 Ver exemplo de citação processada
5. 🚪 Sair
```

### Execução Rápida
Para executar apenas o scraping básico:

```bash
python scraper.py
```

### Execução Completa (Recomendada)
O sistema completo faz:
1. Coleta de citações de todas as páginas
2. Coleta de detalhes dos autores
3. Processamento e limpeza dos dados
4. Análise estatística
5. Geração de relatórios
6. Exportação em múltiplos formatos

## 📊 Saídas Geradas

Após a execução completa, serão criados:

### Arquivos de Dados
- `data/raw/quotes_raw_YYYYMMDD_HHMMSS.csv` - Dados brutos
- `data/raw/quotes_enriched_YYYYMMDD_HHMMSS.csv` - Dados enriquecidos
- `exports/quotes_complete_YYYYMMDD_HHMMSS.xlsx` - Excel com múltiplas abas

### Relatórios
- `reports/analysis_YYYYMMDD_HHMMSS.json` - Análise em JSON
- `reports/report_YYYYMMDD_HHMMSS.txt` - Relatório em texto

### Logs
- `logs/scraping.log` - Log detalhado da execução

## 🔧 Personalização

### Configurações Básicas
Edite `config.py` para ajustar:

```python
SCRAPING_CONFIG = {
    'base_url': 'https://quotes.toscrape.com',
    'max_pages': 10,  # Máximo de páginas para coletar
    'request_delay': 1.0,  # Delay entre requests
    'timeout': 10,  # Timeout das requisições
}
```

### Adicionar Novos Campos
Para extrair campos adicionais, modifique o método `_extract_quote_data` em `scraper_avancado.py`.

## 📈 Exemplo de Dados Coletados

Cada citação inclui mais de 15 campos estruturados:

```json
{
  "text": "The world as we have created it is a process of our thinking...",
  "author": "Albert Einstein",
  "author_link": "https://quotes.toscrape.com/author/Albert-Einstein",
  "tags": ["change", "deep-thoughts", "thinking", "world"],
  "tag_count": 4,
  "text_length": 98,
  "word_count": 18,
  "has_special_quotes": false,
  "popularity_score": 40,
  "extraction_date": "2024-01-15T10:30:00",
  "name": "Albert Einstein",
  "birth_date": "March 14, 1879",
  "birth_location": "in Ulm, Germany",
  "description": "In 1879, Albert Einstein was born in Ulm, Germany...",
  "description_length": 500
}
```

## 🧪 Testes e Validação

### Teste Simples
```bash
# Testar conexão básica
python -c "import requests; print(requests.get('https://quotes.toscrape.com').status_code)"
```

### Verificar Dependências
```bash
# Verificar se todas as dependências estão instaladas
python -c "import requests, pandas, bs4; print('Tudo OK!')"
```

## ⚠️ Boas Práticas e Ética

Este sistema segue boas práticas de web scraping:

1. **Respeito ao robots.txt** - Verifique as regras do site
2. **Delay entre requisições** - Não sobrecarrega o servidor
3. **User-Agent identificável** - Fácil identificação do bot
4. **Tratamento de erros** - Não trava com erros inesperados
5. **Uso educacional** - Apenas para aprendizado e portfólio

## 🔄 Expandindo o Projeto

### Para Coletar de Outros Sites
1. Modifique o seletor CSS em `_extract_quote_data`
2. Ajuste a URL base no `config.py`
3. Atualize as regras de extração conforme necessário

### Para Adicionar Análises
1. Crie novos métodos na classe `QuoteScraper`
2. Adicione visualizações com matplotlib/seaborn
3. Implemente análise de sentimentos (NLP)

## 🤝 Contribuindo

Contribuições são bem-vindas! Siga estes passos:

1. Fork o projeto
2. Crie uma branch (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -m 'Add nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está licenciado sob a licença MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

## 🙋‍♂️ Suporte

- **Issues**: [GitHub Issues](https://github.com/seu-usuario/web-scraping-project/issues)
- **Email**: seu.email@exemplo.com
- **LinkedIn**: [Seu Perfil](https://linkedin.com/in/seu-perfil)

## 🎓 Para Analistas de Dados Iniciantes

Este projeto demonstra habilidades importantes:

- ✅ Coleta automatizada de dados
- ✅ Processamento e limpeza de dados
- ✅ Análise exploratória (EDA)
- ✅ Geração de relatórios
- ✅ Documentação de código
- ✅ Boas práticas de programação

**Dica para o portfólio:** Inclua este projeto mostrando como você transforma dados brutos da web em insights acionáveis!

---
⭐ **Gostou do projeto?** Dê uma estrela no GitHub se encontrar útil!

**Desenvolvido por [Seu Nome]** - Analista de Dados em Formação