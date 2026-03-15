# =========================================================
# ETL - FINANÇAS PESSOAIS | PIPELINE PRINCIPAL
# Autor: Victor
# Descrição: Orquestra a execução completa do pipeline ETL.
#
# Fluxo:
#   data/extract/  (Excel multi-ano)
#       → extract_receitas   → data/transform/receitas_raw.xlsx
#       → extract_despesas   → data/transform/despesas_raw.xlsx
#       → transform_receitas → data/load/receitas_tratadas.xlsx
#       → transform_despesas → data/load/despesas_tratadas.xlsx
#       → Power BI Dashboard
# =========================================================

import time
from extract_receitas import run as extract_receitas
from extract_despesas import run as extract_despesas
from transform_receitas import run as transform_receitas
from transform_despesas import run as transform_despesas


def executar_pipeline():
    """
    Executa o pipeline ETL completo de finanças pessoais.

    Ordem de execução:
        1. Extract receitas
        2. Extract despesas
        3. Transform receitas
        4. Transform despesas

    Raises:
        Exception: Interrompe o pipeline na etapa com falha,
                   exibindo mensagem de erro com contexto.
    """
    etapas = [
        ("EXTRACT | Receitas",   extract_receitas),
        ("EXTRACT | Despesas",   extract_despesas),
        ("TRANSFORM | Receitas", transform_receitas),
        ("TRANSFORM | Despesas", transform_despesas),
    ]

    print("=" * 55)
    print("  INICIANDO PIPELINE ETL — FINANÇAS PESSOAIS")
    print("=" * 55)

    inicio_total = time.time()

    for nome, funcao in etapas:
        print(f"\n▶ {nome}")
        print("-" * 40)
        inicio = time.time()

        try:
            funcao()
        except Exception as e:
            print(f"\n✗ ERRO na etapa [{nome}]: {e}")
            print("Pipeline interrompido.")
            raise

        duracao = time.time() - inicio
        print(f"✓ Concluído em {duracao:.2f}s")

    duracao_total = time.time() - inicio_total
    print("\n" + "=" * 55)
    print(f"  PIPELINE FINALIZADO COM SUCESSO — {duracao_total:.2f}s")
    print("=" * 55)


if __name__ == "__main__":
    executar_pipeline()
