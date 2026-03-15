# =========================================================
# ETL - RECEITAS FINANÇAS PESSOAIS | TRANSFORM
# Autor: Victor
# Descrição: Normaliza descrições e classifica receitas
#            como Tributada ou Não Tributada.
# =========================================================

import re
import unicodedata
import pandas as pd

from config import (
    RECEITAS_RAW,
    RECEITAS_TRATADAS,
    LINHAS_IGNORADAS_RECEITAS,
)


def normalizar_texto(texto: str) -> str:
    """
    Aplica normalização básica: lowercase, remoção de acentos,
    caracteres especiais e espaços duplicados.

    Args:
        texto (str): Texto bruto da planilha.

    Returns:
        str: Texto normalizado, ou valor original se não for string.
    """
    if not isinstance(texto, str):
        return texto
    texto = texto.lower()
    texto = unicodedata.normalize("NFKD", texto)
    texto = texto.encode("ASCII", "ignore").decode("utf-8")
    texto = re.sub(r"[^a-z0-9\s]", "", texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto


def padronizar_13(texto: str) -> str:
    """
    Padroniza descrições de 13º salário pelo titular.

    Returns:
        str: '13 Victor', '13 Suellyn' ou texto original.
    """
    if not isinstance(texto, str):
        return texto
    if texto.startswith("13"):
        if "victor" in texto:
            return "13 Victor"
        if any(v in texto for v in ("suelynn", "suely", "suellyn")):
            return "13 Suellyn"
    return texto


def padronizar_bonificacao(texto: str) -> str:
    """
    Padroniza bonificação pelo titular.
    Quando não identificado, assume Suellyn como padrão.

    Returns:
        str: 'bonificacao Victor', 'bonificacao Suellyn' ou texto original.
    """
    if not isinstance(texto, str):
        return texto
    if texto.startswith("bonificacao"):
        if "victor" in texto:
            return "bonificacao Victor"
        return "bonificacao Suellyn"
    return texto


def padronizar_vales(texto: str) -> str:
    """
    Unifica vale alimentação e vale refeição.

    Returns:
        str: 'vale alimentacao' ou texto original.
    """
    if not isinstance(texto, str):
        return texto
    if texto.startswith("ticket"):
        return "vale alimentacao"
    if texto.startswith("vale") and "refeicao" in texto:
        return "vale alimentacao"
    return texto


def padronizar_comissao(texto: str) -> str:
    """
    Distingue comissão própria de parcerias (ex: Magalu).

    Returns:
        str: 'parceiro magalu', 'comissao victor' ou texto original.
    """
    if not isinstance(texto, str):
        return texto
    if texto.startswith("comissao"):
        if "magalu" in texto:
            return "parceiro magalu"
        return "comissao victor"
    return texto


def padronizar_fgts(texto: str) -> str:
    """
    Padroniza FGTS pelo titular, cobrindo variações de grafia.

    Returns:
        str: 'fgts victor', 'fgts suellyn' ou texto original.
    """
    if not isinstance(texto, str):
        return texto
    if texto.startswith("fgts"):
        if "victor" in texto:
            return "fgts victor"
        if any(v in texto for v in ("suelynn", "suely", "suellyn", "varoa")):
            return "fgts suellyn"
    return texto


def padronizar_seguro(texto: str) -> str:
    """
    Padroniza seguro desemprego.

    Returns:
        str: 'seguro desemprego' ou texto original.
    """
    if not isinstance(texto, str):
        return texto
    if texto.startswith("seguro"):
        return "seguro desemprego"
    return texto


def tipo_receita(texto: str) -> str:
    """
    Classifica a receita como Tributada ou Não Tributada.
    Vales são Não Tributados; demais são Tributados.

    Returns:
        str: 'Nao Tributada' ou 'Tributada'.
    """
    if not isinstance(texto, str):
        return texto
    if texto.startswith("vale"):
        return "Nao Tributada"
    return "Tributada"


def run():
    """
    Executa o transform de receitas.

    Fluxo:
        1. Lê receitas_raw.xlsx.
        2. Aplica pipeline de normalização e padronização encadeado.
        3. Classifica tipo de receita.
        4. Remove linhas de controle da planilha original.
        5. Salva em data/load/receitas_tratadas.xlsx.

    Raises:
        FileNotFoundError: Se receitas_raw.xlsx não existir.
    """
    if not RECEITAS_RAW.exists():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {RECEITAS_RAW}\n"
            "Execute extract_receitas.py antes de rodar o transform."
        )

    df = pd.read_excel(RECEITAS_RAW)

    df["descricao_normalizada"] = (
        df["descricao"]
        .apply(normalizar_texto)
        .apply(padronizar_bonificacao)
        .apply(padronizar_13)
        .apply(padronizar_vales)
        .apply(padronizar_comissao)
        .apply(padronizar_fgts)
        .apply(padronizar_seguro)
    )

    df["tipo_receita"] = df["descricao_normalizada"].apply(tipo_receita)

    df = df.drop(df[df["descricao"].isin(LINHAS_IGNORADAS_RECEITAS)].index)

    RECEITAS_TRATADAS.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(RECEITAS_TRATADAS, index=False)

    print(f"  Arquivo gerado: {RECEITAS_TRATADAS}")
    print(f"  Total de linhas tratadas: {len(df)}")


if __name__ == "__main__":
    run()
