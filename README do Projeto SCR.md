**Nota de desenvolvimento:** 
Projeto construído de forma iterativa com o apoio do **Gemini** na revisão de código, 
explicação de conceitos técnicos (Python, SQLite/Oracle e métricas SCR) e resolução de dúvidas durante a implementação.

📊 Análise de Risco de Crédito — Dados Públicos do SCR (Banco Central)

Pipeline completo de Engenharia e Análise de Dados desenvolvido em Python e SQL (SQLite / Oracle) para processamento, 
segmentação e avaliação de risco da carteira de crédito do Sistema de Informações de Créditos (SCR) do Banco Central do Brasil.

🎯 Objetivo do Projeto

Construir uma solução de ponta a ponta (end-to-end) capaz de ingerir mais de 314 mil 
registros da base pública do SCR, tratar valores financeiros, calcular indicadores-chave de risco de crédito
e disponibilizar os dados consolidados tanto em arquivos analíticos quanto em banco de dados relacional para consumo
em Power BI e consultas SQL.

Principais Métricas Monitoradas

Carteira Ativa: Volume total de operações de crédito ativas. 

Carteira de Inadimplência & Taxa de Inadimplência (%): Operações com atraso superior a 90 dias em relação à carteira ativa.

Ativo Problemático (%): Operações em atraso superior a 90 dias somadas às operações reestruturadas ou com indícios de 
deterioração de crédito.

Termômetro de Atraso (Curto vs. Longo Prazo): Comparação entre valores vencidos de 15 a 90 dias 
(alerta antecipado) e acima de 90 dias.

📈 Principais Resultados (Data-Base: 2026-10-31)

A partir do processamento de 314.770 registros, os indicadores consolidados da carteira apontam:

Carteira Ativa Total: R$ 7.758,35 bilhões (~R$ 7,76 trilhões) 

Carteira de Inadimplência Total: R$ 396,22 bilhões (5,11% da carteira ativa)

Ativo Problemático Total: R$ 667,75 bilhões (8,61% da carteira ativa)

1. Perfil de Risco: Pessoa Física (PF) vs. Pessoa Jurídica Pessoa Jurídica (PJ)

Perfil    
PF   Carteira Ativa (R$ bi) 4.774,11 - Participação (%) 61,54% - Taxa Inadimplência (%) 6,36% - Ativo Problemático (%) 9,72% - Atraso 15–90d (%) 1,30% - Atraso >90d (%)  3,49%

PJ   Carteira Ativa (R$ bi) 2.984,24 - Participação (%) 38,46% - Taxa Inadimplência (%) 3,11% - Ativo Problemático (%) 6,82% - Atraso 15–90d (%) 0,61% -  Atraso >90d (%)  3,49% 1,44%

Insight: Embora a carteira de Pessoa Física represente 61,54% do volume total, sua taxa de inadimplência (6,36%)
é mais que o dobro da observada em Pessoa Jurídica (3,11%), com maior pressão tanto no atraso recente (15–90 dias)
quanto no longo prazo (>90 dias).

2. Top 5 Modalidades por Carteira Ativa


Modalidade

Empréstimos  Carteira Ativa (R$ bi) 2.653,70 - Inadimplência (R$ bi) 250,54 - Taxa Inadimplência (%) 9,44%

Financiamentos imobiliários  Carteira Ativa (R$ bi) 1.559,40 - Inadimplência (R$ bi) 21,71 - Taxa Inadimplência (%)            1,39%

Financiamentos rurais (ex-agroindustriais)  Carteira Ativa (R$ bi) 849,49 - Inadimplência (R$ bi) 61,02 - Taxa Inadimplência (%) 7,18%

Outros créditos Carteira Ativa (R$ bi)794,25  - Inadimplência (R$ bi) 8,67 - Taxa Inadimplência (%) 1,09%

3. Visualizações Geradas

🏗️ Arquitetura do Pipeline

scrdata_202610.csv                      # Base bruta do SCR (314.770 linhas)

passo1_exploracao.py                    # Leitura, tipagem numérica e visão por modalidade

passo2_segmentacao.py                   # Segmentação por perfil (PF/PJ) e concentração por UF

passo3_cruzamentos_e_exportacao.py      # Cruzamento Cliente x Modalidade e termômetro de atraso

passo4_visualizacoes.py                 # Geração automática dos gráficos analíticos (.png)

passo5_resumo_executivo.py              # Consolidação de KPIs gerais e indicadores executivos

passo6_sql_sqlite.py                    # Carga em banco relacional (SQLite) e consultas SQL

scr_risco.db                            # Banco de dados SQLite gerado pelo pipeline
  
resultados/                             # CSVs tratados e gráficos exportados



🛠️ Tecnologias Utilizadas

Python 3: pandas, matplotlib, pathlib, sqlite3

SQL: SQLite (persistência local e consultas analíticas com CASE WHEN e agregações) e Oracle SQL

Visualização / BI: Gráficos estáticos em Matplotlib e bases estruturadas para Power BI


🚀 Como Executar o Projeto

1. Clone o repositório:
   
git clone https://github.com/seu-usuario/projeto-risco-credito-scr.git
cd projeto-risco-credito-scr

2. Instale as dependências:

pip install pandas matplotlib

3. Certifique-se de que o arquivo scrdata_202610.csv esteja na raiz do projeto (separador ;, codificação utf-8).

4. Execute os scripts sequencialmente:
  
python passo1_exploracao.py

python passo2_segmentacao.py

python passo3_cruzamentos_e_exportacao.py

python passo4_visualizacoes.py

python passo5_resumo_executivo.py

python passo6_sql_sqlite.py



Todos os arquivos .csv consolidados e gráficos .png serão salvos automaticamente na pasta resultados/,
e o banco scr_risco.db será criado na raiz.

🗺️ Próximos Passos[ ] Refatorar a limpeza e tipagem numérica em um módulo utilitário compartilhado (utils.py)
[ ] Criar VIEWs analíticas no SQLite e no Oracle Database para consumo direto no Power BI
[ ] Desenvolver dashboard interativo no Power BI com filtros por UF, Modalidade e Tipo de Cliente
