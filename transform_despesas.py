# =========================================================
# ETL - DESPESAS FINANÇAS PESSOAIS | TRANSFORM
# Autor: Victor
# Descrição: Motor de regras para normalização e categorização
#            de despesas.
# =========================================================

import re
import unicodedata
import pandas as pd

from config import (
    DESPESAS_RAW,
    DESPESAS_TRATADAS,
    LINHAS_IGNORADAS_DESPESAS,
)

# ----------------------------------------------------------
# MAPEAMENTO DE CATEGORIAS
# Chave: descrição normalizada | Valor: categoria final
# ----------------------------------------------------------
MAPEAMENTO_CATEGORIAS = {
    "dizimo":                "Deus",
    "oferta":                "Deus",
    "aporte de caixa":       "caixa",
    "aporte para carro":     "investimentos",
    "aporte de investimento":"investimentos",
    "conrado":               "investimentos",
    "bernardo":              "investimentos",
    "nubank victor":         "cartao de credito",
    "nubank suellyn":        "cartao de credito",
    "xp casal":              "cartao de credito",
    "coisas casa":           "moradia",
    "coisas conrado":        "dependentes",
    "aluguel":               "moradia",
    "energia":               "moradia",
    "internet":              "moradia",
    "felicidade suellyn":    "lazer",
    "felicidade victor":     "lazer",
    "coisas carro":          "transporte",
    "parcela carro":         "transporte",
    "combustivel":           "transporte",
    "gasolina":              "transporte",
    "uber":                  "transporte",
    "quitar menor divida":   "dividas",
    "financiamento casa":    "dividas",
    "ifood":                 "alimentacao",
    "supermercado":          "alimentacao",
    "restaurante":           "lazer",
    "farmacia":              "saude",
}


def motor_de_regras(texto: str) -> str:
    """
    Normaliza e padroniza a descrição de uma despesa.

    Etapas:
        1. Lowercase, remoção de acentos e caracteres especiais.
        2. Regras de negócio por prefixo/padrão:
           - 'aporte' / padrão investimento → categoria de aporte
           - 'nu...'                        → nubank victor/suellyn
           - 'coisas/coisa...'              → destino (conrado/casa/carro)
           - 'parcela...'                   → parcela carro
           - 'quitar...'                    → quitar menor divida

    Args:
        texto (str): Texto bruto da coluna 'descricao'.

    Returns:
        str: Descrição padronizada, pronta para mapeamento de categoria.
             Retorna valor original se não for string.
    """
    if not isinstance(texto, str):
        return texto

    t = texto.lower()
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode("utf-8")
    t = re.sub(r"[^a-z0-9\s]", "", t)
    t = re.sub(r"\s+", " ", t).strip()

    if "aporte" in t or re.search(r"\b\d+\s*investimento\b", t):
        if "caixa" in t:
            return "aporte de caixa"
        if "carro" in t:
            return "aporte para carro"
        return "aporte de investimento"

    if t.startswith("nu"):
        if "victor" in t:
            return "nubank victor"
        if "suellyn" in t:
            return "nubank suellyn"
        return t

    if t.startswith("coisas") or t.startswith("coisa"):
        if "conrado" in t or t.startswith("coisa"):
            return "coisas conrado"
        if "casa" in t:
            return "coisas casa"
        if "carro" in t:
            return "coisas carro"
        return t

    if t.startswith("parcela"):
        return "parcela carro"

    if t.startswith("quitar"):
        return "quitar menor divida"

    return t


def definir_categoria(texto_normalizado: str) -> str:
    """
    Atribui categoria à despesa com base no MAPEAMENTO_CATEGORIAS.
    Retorna 'outros' se a descrição não constar no mapeamento.

    Args:
        texto_normalizado (str): Saída do motor_de_regras.

    Returns:
        str: Categoria (ex: 'moradia', 'transporte', 'outros').
    """
    return MAPEAMENTO_CATEGORIAS.get(texto_normalizado, "outros")


def run():
    """
    Executa o transform de despesas.

    Fluxo:
        1. Lê despesas_raw.xlsx.
        2. Aplica motor de regras para normalizar descrições.
        3. Mapeia descrição normalizada → categoria.
        4. Remove linhas de controle da planilha original.
        5. Salva em data/load/despesas_tratadas.xlsx.

    Raises:
        FileNotFoundError: Se despesas_raw.xlsx não existir.
    """
    if not DESPESAS_RAW.exists():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {DESPESAS_RAW}\n"
            "Execute extract_despesas.py antes de rodar o transform."
        )

    df = pd.read_excel(DESPESAS_RAW)

    df["descricao_normalizada"] = df["descricao"].apply(motor_de_regras)
    df["categoria"] = df["descricao_normalizada"].apply(definir_categoria)

    df = df.drop(df[df["descricao"].isin(LINHAS_IGNORADAS_DESPESAS)].index)

    DESPESAS_TRATADAS.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(DESPESAS_TRATADAS, index=False)

    print(f"  Arquivo gerado: {DESPESAS_TRATADAS}")
    print(f"  Total de linhas tratadas: {len(df)}")


if __name__ == "__main__":
    run()
