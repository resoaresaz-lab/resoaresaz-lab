from pathlib import Path
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
arquivo_csv = BASE_DIR / "scrdata_202610.csv"
pasta_saida = BASE_DIR / "resultados"
pasta_saida.mkdir(exist_ok=True)
caminho_db = BASE_DIR / "scr_risco.db"

# 1. Leitura e limpeza básica das colunas numéricas
df = pd.read_csv(arquivo_csv, sep=";", encoding="utf-8")

colunas_numericas = [
    "carteira_ativa",
    "carteira_inadimplencia",
    "ativo_problematico",
    "vencido_de_15_ate_90_dias",
    "vencido_acima_de_90_dias",
]

for col in colunas_numericas:
    if col in df.columns:
        df[col] = (
            pd.to_numeric(
                df[col].astype(str).str.replace(",", ".", regex=False).str.strip(),
                errors="coerce",
            )
            .fillna(0)
        )

# 2. Conexão com SQLite e carga da tabela principal
with sqlite3.connect(caminho_db) as conn:
    df.to_sql("operacoes_scr", conn, if_exists="replace", index=False)

    # 3. Consulta SQL: risco por tipo de cliente e faixa de atraso
    query_risco_cliente = """
    SELECT
        cliente,
        SUM(carteira_ativa) / 1e9 AS carteira_ativa_bi,
        SUM(carteira_inadimplencia) / 1e9 AS inadimplencia_bi,
        SUM(ativo_problematico) / 1e9 AS ativo_problematico_bi,
        CASE
            WHEN SUM(carteira_ativa) > 0
            THEN (SUM(carteira_inadimplencia) * 100.0) / SUM(carteira_ativa)
            ELSE 0
        END AS taxa_inad_pct,
        CASE
            WHEN SUM(carteira_ativa) > 0
            THEN (SUM(ativo_problematico) * 100.0) / SUM(carteira_ativa)
            ELSE 0
        END AS taxa_problematico_pct
    FROM operacoes_scr
    GROUP BY cliente
    ORDER BY carteira_ativa_bi DESC;
    """

    df_sql_cliente = pd.read_sql_query(query_risco_cliente, conn)

# 4. Exportação do resultado da query para CSV
df_sql_cliente.round(2).to_csv(
    pasta_saida / "passo6_sql_risco_cliente.csv",
    sep=";",
    decimal=",",
    encoding="utf-8-sig",
    index=False,
)

print(df_sql_cliente.round(2))
print(f"\nBanco salvo em: {caminho_db}")
print(f"CSV salvo em: {pasta_saida / 'passo6_sql_risco_cliente.csv'}")