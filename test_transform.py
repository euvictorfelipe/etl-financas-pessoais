# =========================================================
# TESTES — ETL Finanças Pessoais
# Autor: Victor
# Descrição: Testes unitários das funções de transformação.
#            Foco: motor de regras (despesas) e pipeline
#            de normalização (receitas).
#
# Como rodar:
#   pip install pytest
#   pytest tests/ -v
# =========================================================

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from transform_despesas import motor_de_regras, definir_categoria
from transform_receitas import (
    normalizar_texto,
    padronizar_bonificacao,
    padronizar_13,
    padronizar_vales,
    padronizar_fgts,
    tipo_receita,
)


class TestMotorDeRegras:

    def test_aporte_caixa(self):
        assert motor_de_regras("Aporte de Caixa") == "aporte de caixa"

    def test_aporte_carro(self):
        assert motor_de_regras("Aporte para carro") == "aporte para carro"

    def test_aporte_investimento_generico(self):
        assert motor_de_regras("Aporte investimento XP") == "aporte de investimento"

    def test_nubank_victor(self):
        assert motor_de_regras("Nubank Victor") == "nubank victor"

    def test_nubank_suellyn(self):
        assert motor_de_regras("Nubank Suellyn") == "nubank suellyn"

    def test_coisas_conrado(self):
        assert motor_de_regras("Coisas Conrado") == "coisas conrado"

    def test_parcela_carro(self):
        assert motor_de_regras("Parcela carro dezembro") == "parcela carro"

    def test_quitar_divida(self):
        assert motor_de_regras("Quitar menor dívida") == "quitar menor divida"

    def test_valor_nao_string_none(self):
        assert motor_de_regras(None) is None

    def test_valor_nao_string_int(self):
        assert motor_de_regras(123) == 123


class TestDefinirCategoria:

    def test_moradia(self):
        assert definir_categoria("aluguel") == "moradia"

    def test_transporte(self):
        assert definir_categoria("parcela carro") == "transporte"

    def test_deus(self):
        assert definir_categoria("dizimo") == "Deus"

    def test_outros(self):
        assert definir_categoria("descricao desconhecida") == "outros"

    def test_cartao(self):
        assert definir_categoria("nubank victor") == "cartao de credito"


class TestNormalizarTexto:

    def test_lowercase(self):
        assert normalizar_texto("SALÁRIO") == "salario"

    def test_remove_acentos(self):
        assert normalizar_texto("férias") == "ferias"

    def test_remove_especiais(self):
        assert normalizar_texto("13° salário!") == "13 salario"

    def test_espacos_duplicados(self):
        assert normalizar_texto("vale   refeição") == "vale refeicao"

    def test_nao_string(self):
        assert normalizar_texto(None) is None


class TestPadronizarReceitas:

    def test_bonificacao_victor(self):
        assert padronizar_bonificacao("bonificacao victor") == "bonificacao Victor"

    def test_bonificacao_suellyn(self):
        assert padronizar_bonificacao("bonificacao suellyn") == "bonificacao Suellyn"

    def test_bonificacao_sem_titular(self):
        assert padronizar_bonificacao("bonificacao anual") == "bonificacao Suellyn"

    def test_13_victor(self):
        assert padronizar_13("13 victor dezembro") == "13 Victor"

    def test_13_suellyn_variacao(self):
        assert padronizar_13("13 suelynn") == "13 Suellyn"

    def test_vale_ticket(self):
        assert padronizar_vales("ticket alimentacao") == "vale alimentacao"

    def test_vale_refeicao(self):
        assert padronizar_vales("vale refeicao") == "vale alimentacao"

    def test_fgts_victor(self):
        assert padronizar_fgts("fgts victor") == "fgts victor"

    def test_fgts_suellyn_variacao(self):
        assert padronizar_fgts("fgts suelynn") == "fgts suellyn"

    def test_fgts_varoa(self):
        assert padronizar_fgts("fgts varoa") == "fgts suellyn"


class TestTipoReceita:

    def test_vale_nao_tributado(self):
        assert tipo_receita("vale alimentacao") == "Nao Tributada"

    def test_salario_tributado(self):
        assert tipo_receita("salario victor") == "Tributada"

    def test_fgts_tributado(self):
        assert tipo_receita("fgts victor") == "Tributada"
