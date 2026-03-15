# =========================================================
# CONFIG — ETL Finanças Pessoais
# Autor: Victor
# Descrição: Centraliza todos os caminhos e parâmetros
#            do pipeline. Altere aqui, reflete em tudo.
# =========================================================

from pathlib import Path

# Raiz do projeto (diretório onde este arquivo está)
BASE_DIR = Path(__file__).resolve().parent

# ----------------------------------------------------------
# PASTAS
# ----------------------------------------------------------
PASTA_EXTRACT   = BASE_DIR / "data" / "extract"    # planilhas Excel de entrada
PASTA_TRANSFORM = BASE_DIR / "data" / "transform"  # arquivos raw intermediários
PASTA_LOAD      = BASE_DIR / "data" / "load"       # arquivos tratados (saída final)

# ----------------------------------------------------------
# ARQUIVOS DE SAÍDA
# ----------------------------------------------------------
RECEITAS_RAW      = PASTA_TRANSFORM / "receitas_raw.xlsx"
DESPESAS_RAW      = PASTA_TRANSFORM / "despesas_raw.xlsx"
RECEITAS_TRATADAS = PASTA_LOAD      / "receitas_tratadas.xlsx"
DESPESAS_TRATADAS = PASTA_LOAD      / "despesas_tratadas.xlsx"

# ----------------------------------------------------------
# PARÂMETROS DE EXTRAÇÃO
# ----------------------------------------------------------
EXTRACT_RECEITAS = {
    "usecols":  "A:C",
    "skiprows": 1,
    "nrows":    30,
    "colunas":  ["descricao", "teto", "realizado"],
}

EXTRACT_DESPESAS = {
    "usecols":  "E:G",
    "skiprows": 1,
    "nrows":    25,
    "colunas":  ["descricao", "teto", "realizado"],
}

# ----------------------------------------------------------
# LINHAS A IGNORAR NO TRANSFORM (cabeçalhos/rodapés)
# ----------------------------------------------------------
LINHAS_IGNORADAS_RECEITAS = ("RECEITAS NÃO TRIBUTÁVEIS", "TOTAL", "DESCRICAO")
LINHAS_IGNORADAS_DESPESAS = ("TOTAL", "DESCRICAO")