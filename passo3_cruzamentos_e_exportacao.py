from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
arquivo_csv = BASE_DIR / "scrdata_202610.csv"

df = pd.read_csv(arquivo_csv, sep=";", encoding="utf-8")

# 1. Limpeza das colunas financeiras e de atraso
colunas = [
    "carteira_ativa",
    "carteira_inadimplencia",
    "ativo_problematico",
    "vencido_de_15_ate_90_dias",
    "vencido_acima_de_90_dias",
]

for col in colunas:
    if col in df.columns:
        df[col] = pd.to_numeric(
            df[col].astype(str).str.replace(",", ".", regex=False).str.strip(),
            errors="coerce",
        ).fillna(0)

# 2. Cruzamento: Tipo de Cliente (PF/PJ) x Modalidade (Top 10 maiores carteiras)
cruzamento_cliente_mod = (
    df.groupby(["cliente", "modalidade"], dropna=False)[
        ["carteira_ativa", "carteira_inadimplencia", "ativo_problematico"]
    ]
    .sum()
    .assign(
        taxa_inad_pct=lambda x: (x["carteira_inadimplencia"] / x["carteira_ativa"]) * 100,
        taxa_problematico_pct=lambda x: (x["ativo_problematico"] / x["carteira_ativa"]) * 100,
    )
    .sort_values("carteira_ativa", ascending=False)
)

print("\n=== TOP 10 COMBINAÇÕES CLIENTE x MODALIDADE ===")
print(cruzamento_cliente_mod.head(10).round(2).to_string())

# 3. Termômetro de Antecipação de Risco (Atraso 15-90d vs >90d por Perfil)
termometro_atraso = (
    df.groupby("cliente", dropna=False)[
        ["carteira_ativa", "vencido_de_15_ate_90_dias", "vencido_acima_de_90_dias"]
    ]
    .sum()
    .assign(
        atraso_curto_pct=lambda x: (x["vencido_de_15_ate_90_dias"] / x["carteira_ativa"]) * 100,
        atraso_longo_pct=lambda x: (x["vencido_acima_de_90_dias"] / x["carteira_ativa"]) * 100,
    )
)

print("\n=== TERMÔMETRO DE ATRASO (CURTO vs LONGO PRAZO) ===")
print(termometro_atraso.round(2).to_string())

# 4. Exportação dos resultados para CSV (separador ; e decimal , para abrir direto no Excel PT-BR)
pasta_saida = BASE_DIR / "resultados"
pasta_saida.mkdir(exist_ok=True)

cruzamento_cliente_mod.round(2).to_csv(
    pasta_saida / "resumo_cliente_modalidade.csv", sep=";", decimal=","
)
termometro_atraso.round(2).to_csv(
    pasta_saida / "termometro_atraso.csv", sep=";", decimal=","
)

print(f"\nArquivos exportados com sucesso para: {pasta_saida}")