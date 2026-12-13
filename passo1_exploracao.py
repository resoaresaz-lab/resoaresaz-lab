from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
arquivo_csv = BASE_DIR / "scrdata_202610.csv"

df = pd.read_csv(arquivo_csv, sep=";", encoding="utf-8")

print("Dimensões (linhas, colunas):", df.shape)
print("Data-base:", df["data_base"].unique())

colunas_numericas = [
    "numero_de_operacoes",
    "a_vencer_ate_90_dias",
    "a_vencer_de_91_ate_360_dias",
    "a_vencer_de_361_ate_1080_dias",
    "a_vencer_de_1081_ate_1800_dias",
    "a_vencer_de_1801_ate_5400_dias",
    "a_vencer_acima_de_5400_dias",
    "carteira_a_vencer",
    "vencido_de_15_ate_90_dias",
    "vencido_acima_de_90_dias",
    "carteira_vencida",
    "carteira_ativa",
    "carteira_inadimplencia",
    "ativo_problematico",
]

for col in colunas_numericas:
    if col in df.columns:
        df[col] = pd.to_numeric(
            df[col].astype(str).str.replace(",", ".", regex=False).str.strip(),
            errors="coerce",
        )

# Garante que as colunas de carteira sejam numéricas antes de operar
df["carteira_ativa"] = pd.to_numeric(df["carteira_ativa"], errors="coerce").fillna(0)
df["carteira_inadimplencia"] = pd.to_numeric(
    df["carteira_inadimplencia"], errors="coerce"
).fillna(0)
df["numero_de_operacoes"] = pd.to_numeric(
    df["numero_de_operacoes"], errors="coerce"
)

df["operacoes_validas"] = df["numero_de_operacoes"].where(
    df["numero_de_operacoes"] >= 0
)


total_ativa = df["carteira_ativa"].sum()
total_inad = df["carteira_inadimplencia"].sum()
taxa_geral = (total_inad / total_ativa) * 100

print(f"\nCarteira Ativa Total: R$ {total_ativa:,.2f}")
print(f"Carteira Inadimplência Total: R$ {total_inad:,.2f}")
print(f"Taxa Geral de Inadimplência: {taxa_geral:.2f}%")

resumo_modalidade = (
    df.groupby("modalidade", dropna=False)[
        ["carteira_ativa", "carteira_inadimplencia"]
    ]
    .sum()
    .assign(
        taxa_inad_pct=lambda x: (x["carteira_inadimplencia"] / x["carteira_ativa"])
        * 100
    )
    .sort_values("carteira_ativa", ascending=False)
)

print("\nTop 5 modalidades por Carteira Ativa:")
print(resumo_modalidade.head(5).round(2).to_string())

pasta_saida = BASE_DIR / "resultados"
pasta_saida.mkdir(exist_ok=True)

resumo_modalidade.round(2).to_csv(
    pasta_saida / "passo1_resumo_modalidade.csv",
    sep=";",
    decimal=",",
    encoding="utf-8-sig",
)

print(f"Arquivo salvo em: {pasta_saida / 'passo1_resumo_modalidade.csv'}")