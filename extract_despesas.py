# =========================================================
# ETL - DESPESAS FINANÇAS PESSOAIS | EXTRACT
# Autor: Victor
# Descrição: Extrai despesas de múltiplos arquivos Excel
#            (multi-ano), consolida e gera base raw.
# =========================================================

import re
import pandas as pd

from config import (
    PASTA_EXTRACT,
    DESPESAS_RAW,
    EXTRACT_DESPESAS,
)

CFG = EXTRACT_DESPESAS


def listar_arquivos_excel(pasta) -> list:
    """
    Lista todos os arquivos .xlsx válidos na pasta de entrada,
    ignorando arquivos temporários do Excel (prefixo ~$).

    Args:
        pasta (Path): Caminho da pasta de entrada.

    Returns:
        list[Path]: Caminhos absolutos dos arquivos encontrados.

    Raises:
        FileNotFoundError: Se a pasta não existir ou estiver vazia.
    """
    if not pasta.exists():
        raise FileNotFoundError(
            f"Pasta de entrada não encontrada: {pasta}\n"
            "Crie a pasta 'data/extract/' e coloque os arquivos Excel lá."
        )

    arquivos = [
        f for f in pasta.iterdir()
        if f.suffix == ".xlsx" and not f.name.startswith("~$")
    ]

    if not arquivos:
        raise FileNotFoundError(
            f"Nenhum arquivo .xlsx encontrado em: {pasta}"
        )

    return arquivos


def extrair_ano_do_nome(nome_arquivo: str) -> str:
    """
    Extrai o ano (4 dígitos) do nome do arquivo Excel.

    Args:
        nome_arquivo (str): Nome do arquivo (ex: 'financas_2024.xlsx').

    Returns:
        str: Ano encontrado (ex: '2024').

    Raises:
        ValueError: Se nenhum ano for encontrado no nome do arquivo.
    """
    match = re.search(r"\d{4}", nome_arquivo)
    if not match:
        raise ValueError(
            f"Não foi possível extrair o ano do arquivo: '{nome_arquivo}'\n"
            "O nome do arquivo deve conter 4 dígitos (ex: financas_2024.xlsx)."
        )
    return match.group()


def extrair_despesas_por_arquivo(arquivo) -> list:
    """
    Lê todas as abas (meses) de um arquivo Excel e extrai
    as despesas de cada uma, adicionando metadados de mês e ano.

    Emite aviso se o número de linhas lidas atingir o limite
    definido em EXTRACT_DESPESAS["nrows"] — sinal de que pode
    haver dados sendo truncados.

    Args:
        arquivo (Path): Caminho do arquivo Excel.

    Returns:
        list[pd.DataFrame]: Um DataFrame por aba, com colunas
                            padronizadas e metadados.

    Raises:
        ValueError: Se o ano não puder ser extraído do nome do arquivo.
        Exception:  Propaga erros de leitura com contexto de arquivo e aba.
    """
    lista = []
    ano = extrair_ano_do_nome(arquivo.name)
    print(f"  Processando: {arquivo.name} | Ano: {ano}")

    base = pd.ExcelFile(arquivo)

    for mes in base.sheet_names:
        try:
            df = pd.read_excel(
                arquivo,
                sheet_name=mes,
                usecols=CFG["usecols"],
                skiprows=CFG["skiprows"],
                nrows=CFG["nrows"],
            )
        except Exception as e:
            raise Exception(
                f"Erro ao ler aba '{mes}' do arquivo '{arquivo.name}': {e}"
            ) from e

        df.columns = CFG["colunas"]
        df["mes"] = mes
        df["ano"] = ano
        df["categoria"] = " "

        df = df.dropna(subset=["descricao"])

        # Remove a linha de TOTAL que vem no final de cada aba
        df = df[df["descricao"].str.strip().str.upper() != "TOTAL"]

        lista.append(df)

    return lista


def run():
    """
    Executa a etapa de extração de despesas do pipeline ETL.

    Fluxo:
        1. Lista arquivos .xlsx em data/extract/.
        2. Extrai despesas de cada aba (mês) de cada arquivo.
        3. Consolida em um único DataFrame.
        4. Salva em data/transform/despesas_raw.xlsx.

    Raises:
        FileNotFoundError: Pasta ou arquivos não encontrados.
        ValueError: Ano não identificável no nome do arquivo.
        Exception: Erro de leitura em aba específica.
    """
    arquivos = listar_arquivos_excel(PASTA_EXTRACT)
    print(f"  {len(arquivos)} arquivo(s) encontrado(s).")

    lista_despesas = []
    for arquivo in arquivos:
        lista_despesas.extend(extrair_despesas_por_arquivo(arquivo))

    df_despesas = pd.concat(lista_despesas, ignore_index=True)

    DESPESAS_RAW.parent.mkdir(parents=True, exist_ok=True)
    df_despesas.to_excel(DESPESAS_RAW, index=False)

    print(f"  Arquivo gerado: {DESPESAS_RAW}")
    print(f"  Total de linhas extraídas: {len(df_despesas)}")


if __name__ == "__main__":
    run()