from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
arquivo_csv = BASE_DIR / "scrdata_202610.csv"
pasta_saida = BASE_DIR / "resultados"
pasta_saida.mkdir(exist_ok=True)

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

# 1. KPIs gerais da base
total_ativa = df["carteira_ativa"].sum()
total_inad = df["carteira_inadimplencia"].sum()
total_prob = df["ativo_problematico"].sum()

taxa_inad_geral = (total_inad / total_ativa * 100) if total_ativa else 0
taxa_prob_geral = (total_prob / total_ativa * 100) if total_ativa else 0

resumo_geral = pd.DataFrame(
    {
        "carteira_ativa_bi": [total_ativa / 1e9],
        "carteira_inadimplencia_bi": [total_inad / 1e9],
        "ativo_problematico_bi": [total_prob / 1e9],
        "taxa_inad_pct": [taxa_inad_geral],
        "taxa_problematico_pct": [taxa_prob_geral],
    }
)

# 2. Termômetro de atraso por cliente
termometro = (
    df.groupby("cliente", dropna=False)[
        ["carteira_ativa", "vencido_de_15_ate_90_dias", "vencido_acima_de_90_dias"]
    ]
    .sum()
    .assign(
        atraso_curto_pct=lambda x: (x["vencido_de_15_ate_90_dias"] / x["carteira_ativa"]) * 100,
        atraso_longo_pct=lambda x: (x["vencido_acima_de_90_dias"] / x["carteira_ativa"]) * 100,
    )
)

resumo_geral.round(2).to_csv(
    pasta_saida / "passo5_kpis_gerais.csv",
    sep=";",
    decimal=",",
    encoding="utf-8-sig",
    index=False,
)

termometro.round(2).to_csv(
    pasta_saida / "passo5_termometro_cliente.csv",
    sep=";",
    decimal=",",
    encoding="utf-8-sig",
)

print("=== RESUMO EXECUTIVO DA CARTEIRA ===")
print(f"Carteira Ativa Total:      R$ {total_ativa / 1e9:,.2f} bi")
print(f"Inadimplência Total:       R$ {total_inad / 1e9:,.2f} bi ({taxa_inad_geral:.2f}%)")
print(f"Ativo Problemático Total:  R$ {total_prob / 1e9:,.2f} bi ({taxa_prob_geral:.2f}%)")
print(f"\nArquivos salvos em: {pasta_saida}")