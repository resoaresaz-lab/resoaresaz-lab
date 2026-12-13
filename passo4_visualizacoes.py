from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
arquivo_csv = BASE_DIR / "scrdata_202610.csv"
pasta_saida = BASE_DIR / "resultados"
pasta_saida.mkdir(exist_ok=True)

df = pd.read_csv(arquivo_csv, sep=";", encoding="utf-8")

colunas = [
    "carteira_ativa",
    "carteira_inadimplencia",
    "ativo_problematico",
]

for col in colunas:
    if col in df.columns:
        df[col] = (
            pd.to_numeric(
                df[col].astype(str).str.replace(",", ".", regex=False).str.strip(),
                errors="coerce",
            )
            .fillna(0)
        )

import textwrap

# 1. Top 5 Modalidades por Carteira Ativa (em R$ bilhões)
resumo_modalidade = (
    df.groupby("modalidade", dropna=False)[["carteira_ativa", "carteira_inadimplencia"]]
    .sum()
    .sort_values("carteira_ativa", ascending=False)
    .head(5)
)

rotulos_quebrados = [
    textwrap.fill(str(texto).strip(), width=28)
    for texto in resumo_modalidade.index[::-1]
]

fig, ax = plt.subplots(figsize=(10, 5.5))
valores_bi = resumo_modalidade["carteira_ativa"] / 1e9
barras = ax.barh(rotulos_quebrados, valores_bi.iloc[::-1], color="#1f77b4")
ax.set_title("Top 5 Modalidades por Carteira Ativa (R$ bilhões)")
ax.set_xlabel("Carteira Ativa (R$ bilhões)")
ax.set_ylabel("Modalidade")
ax.set_xlim(0, valores_bi.max() * 1.15)
ax.bar_label(barras, fmt="%.1f", padding=4)
plt.tight_layout()
plt.savefig(pasta_saida / "grafico_top5_modalidades.png", dpi=150)
plt.close()

# 2. PF vs PJ: Taxa de Inadimplência (%) vs Taxa de Ativo Problemático (%)
resumo_cliente = (
    df.groupby("cliente", dropna=False)[
        ["carteira_ativa", "carteira_inadimplencia", "ativo_problematico"]
    ]
    .sum()
    .assign(
        taxa_inad_pct=lambda x: (x["carteira_inadimplencia"] / x["carteira_ativa"]) * 100,
        taxa_problematico_pct=lambda x: (x["ativo_problematico"] / x["carteira_ativa"]) * 100,
    )
)

ax = resumo_cliente[["taxa_inad_pct", "taxa_problematico_pct"]].plot(
    kind="bar",
    figsize=(8, 5),
    color=["#d95f02", "#7570b3"],
)
ax.set_title("Risco por Tipo de Cliente: Inadimplência vs. Ativo Problemático (%)")
ax.set_xlabel("Tipo de Cliente")
ax.set_ylabel("Percentual da Carteira (%)")
ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
ax.legend(["Inadimplência (%)", "Ativo Problemático (%)"])
for container in ax.containers:
    ax.bar_label(container, fmt="%.2f%%", padding=3)
plt.tight_layout()
plt.savefig(pasta_saida / "grafico_risco_pf_pj.png", dpi=150)
plt.close()

# 3. Top 10 UFs por Carteira Ativa (em R$ bilhões)
resumo_uf = (
    df.groupby("uf", dropna=False)[["carteira_ativa"]]
    .sum()
    .sort_values("carteira_ativa", ascending=False)
    .head(10)
)

fig, ax = plt.subplots(figsize=(10, 5))
uf_bi = resumo_uf["carteira_ativa"] / 1e9
barras_uf = ax.bar(resumo_uf.index, uf_bi, color="#2b8cbe")
ax.set_title("Top 10 UFs por Carteira Ativa (R$ bilhões)")
ax.set_xlabel("UF")
ax.set_ylabel("Carteira Ativa (R$ bilhões)")
ax.bar_label(barras_uf, fmt="%.1f", padding=3)
plt.tight_layout()
plt.savefig(pasta_saida / "grafico_top10_ufs.png", dpi=150)
plt.close()

print(f"Gráficos salvos com sucesso em: {pasta_saida}")