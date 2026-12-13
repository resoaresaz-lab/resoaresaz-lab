from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
arquivo_csv = BASE_DIR / "scrdata_202610.csv"

df = pd.read_csv(arquivo_csv, sep=";", encoding="utf-8")

# Conversão das colunas necessárias
colunas = ["carteira_ativa", "carteira_inadimplencia", "ativo_problematico", "numero_de_operacoes"]
for col in colunas:
    if col in df.columns:
        df[col] = pd.to_numeric(
            df[col].astype(str).str.replace(",", ".", regex=False).str.strip(),
            errors="coerce",
        )

df["carteira_ativa"] = df["carteira_ativa"].fillna(0)
df["carteira_inadimplencia"] = df["carteira_inadimplencia"].fillna(0)
df["ativo_problematico"] = df["ativo_problematico"].fillna(0)
df["operacoes_validas"] = df["numero_de_operacoes"].where(df["numero_de_operacoes"] >= 0)

# 1. Análise por Tipo de Cliente (PF vs. PJ)
resumo_cliente = (
    df.groupby("cliente", dropna=False)[
        ["carteira_ativa", "carteira_inadimplencia", "ativo_problematico", "operacoes_validas"]
    ]
    .sum()
    .assign(
        participacao_carteira_pct=lambda x: (x["carteira_ativa"] / x["carteira_ativa"].sum()) * 100,
        taxa_inad_pct=lambda x: (x["carteira_inadimplencia"] / x["carteira_ativa"]) * 100,
        taxa_problematico_pct=lambda x: (x["ativo_problematico"] / x["carteira_ativa"]) * 100,
    )
    .sort_values("carteira_ativa", ascending=False)
)

print("\n=== RESUMO POR TIPO DE CLIENTE (PF vs PJ) ===")
print(resumo_cliente.round(2).to_string())

# 2. Análise Geográfica: Top 10 UFs por Carteira Ativa
resumo_uf = (
    df.groupby("uf", dropna=False)[["carteira_ativa", "carteira_inadimplencia"]]
    .sum()
    .assign(
        participacao_carteira_pct=lambda x: (x["carteira_ativa"] / x["carteira_ativa"].sum()) * 100,
        taxa_inad_pct=lambda x: (x["carteira_inadimplencia"] / x["carteira_ativa"]) * 100,
    )
    .sort_values("carteira_ativa", ascending=False)
)

print("\n=== TOP 10 UFs POR CARTEIRA ATIVA ===")
print(resumo_uf.head(10).round(2).to_string())

pasta_saida = BASE_DIR / "resultados"
pasta_saida.mkdir(exist_ok=True)

resumo_cliente.round(2).to_csv(
    pasta_saida / "passo2_resumo_cliente.csv",
    sep=";",
    decimal=",",
    encoding="utf-8-sig",
)

resumo_uf.round(2).to_csv(
    pasta_saida / "passo2_resumo_uf.csv",
    sep=";",
    decimal=",",
    encoding="utf-8-sig",
)

print(f"Arquivos salvos em: {pasta_saida}")