# ETL Pipeline — Finanças Pessoais

Pipeline de dados em Python para extração, transformação e carga de dados financeiros pessoais a partir de planilhas Excel multi-ano. Os dados tratados alimentam um dashboard no Power BI para análise de receitas e despesas.

---

## Arquitetura

O pipeline segue uma arquitetura em camadas inspirada no modelo medallion:

```
Planilhas Excel (multi-ano, uma aba por mês)
         │
         ▼
  [ BRONZE — Extract ]
  extract_receitas.py  →  data/transform/receitas_raw.xlsx
  extract_despesas.py  →  data/transform/despesas_raw.xlsx
         │
         ▼
  [ SILVER — Transform ]
  transform_receitas.py  →  data/load/receitas_tratadas.xlsx
  transform_despesas.py  →  data/load/despesas_tratadas.xlsx
         │
         ▼
  [ Power BI Dashboard ]
```

**Bronze (Extract):** lê as planilhas brutas, padroniza colunas, remove artefatos estruturais do Excel (linha de TOTAL) e consolida múltiplos anos em um único arquivo raw.

**Silver (Transform):** aplica normalização de texto, motor de regras de negócio e categorização. Preserva a coluna original `descricao` — toda limpeza ocorre em `descricao_normalizada`.

Cada camada tem responsabilidade única. O transform não corrige o que o extract deveria ter feito.

---

## Estrutura do projeto

```
etl-financas-pessoais/
│
├── main.py                    # Orquestra o pipeline completo
├── config.py                  # Caminhos e parâmetros centralizados
│
├── extract_receitas.py        # Bronze: extração de receitas
├── extract_despesas.py        # Bronze: extração de despesas
│
├── transform_receitas.py      # Silver: normalização e classificação de receitas
├── transform_despesas.py      # Silver: normalização e categorização de despesas
│
├── requirements.txt
│
├── data/
│   ├── extract/               # Planilhas Excel de entrada (ex: financas_2024.xlsx)
│   ├── transform/             # Arquivos raw — saída do Extract
│   └── load/                  # Arquivos tratados — entrada do Power BI
│
└── tests/
    ├── conftest.py
    └── test_transform.py      # 44 testes unitários das funções de transform
```

---

## Tecnologias

| Ferramenta | Uso |
|---|---|
| Python 3.11+ | Linguagem principal |
| pandas | Manipulação e transformação de dados |
| openpyxl | Leitura e escrita de arquivos Excel |
| pathlib | Gestão de caminhos de forma portável |
| re / unicodedata | Normalização de texto |
| pytest | Testes unitários |
| Power BI | Dashboard de visualização |

---

## Como executar

### 1. Clonar o repositório e instalar dependências

```bash
git clone https://github.com/seu-usuario/etl-financas-pessoais.git
cd etl-financas-pessoais
pip install -r requirements.txt
```

### 2. Adicionar as planilhas de entrada

Coloque os arquivos Excel na pasta `data/extract/`. O nome de cada arquivo deve conter o ano com 4 dígitos:

```
data/extract/
├── financas_2023.xlsx
└── financas_2024.xlsx
```

As pastas `data/transform/` e `data/load/` são criadas automaticamente na primeira execução.

### 3. Executar o pipeline completo

```bash
python main.py
```

### 4. Executar etapas individualmente

```bash
python extract_receitas.py
python extract_despesas.py
python transform_receitas.py
python transform_despesas.py
```

### 5. Executar os testes

```bash
pytest tests/ -v
```

---

## Detalhamento das etapas

### Extract (Bronze)

Cada script percorre todos os arquivos `.xlsx` em `data/extract/` e itera por cada aba (mês). O ano é extraído automaticamente do nome do arquivo via regex.

| | Receitas | Despesas |
|---|---|---|
| Colunas lidas | A:C | E:G |
| Linhas por aba | até 30 | até 25 |
| Metadados adicionados | mes, ano, tipo_receita | mes, ano, categoria |

O `nrows` não é um limite de segurança — é intencional para excluir a linha de TOTAL que existe no final de cada aba nas planilhas de origem. A remoção do TOTAL acontece aqui, e não no transform, porque TOTAL é um artefato estrutural do Excel, não um dado.

### Transform (Silver)

#### Receitas

Aplica normalização em pipeline encadeado sobre a coluna `descricao`:

1. `normalizar_texto` — lowercase, remoção de acentos e caracteres especiais
2. `padronizar_bonificacao` — unifica variações por titular
3. `padronizar_13` — padroniza 13º salário por titular
4. `padronizar_vales` — unifica vale alimentação e vale refeição
5. `padronizar_comissao` — diferencia comissão própria de parcerias externas
6. `padronizar_fgts` — padroniza FGTS por titular, cobrindo variações de grafia
7. `padronizar_seguro` — normaliza seguro desemprego
8. `tipo_receita` — classifica como **Tributada** ou **Não Tributada**

#### Despesas

Motor de regras baseado em prefixos e padrões textuais, seguido de mapeamento para categorias via dicionário:

| Categoria | Exemplos |
|---|---|
| Deus | dízimo, oferta |
| investimentos | aportes, Conrado, Bernardo |
| cartao de credito | Nubank Victor, Nubank Suellyn, XP Casal |
| moradia | aluguel, energia, internet |
| transporte | parcela carro, combustível, Uber |
| alimentacao | iFood, supermercado |
| saude | farmácia |
| dividas | financiamento casa, quitação |
| lazer | restaurante, felicidade |
| dependentes | coisas Conrado |
| outros | não mapeados |

---

## Decisões técnicas

**Caminhos relativos via `pathlib`:** todos os caminhos são definidos em `config.py` a partir de `Path(__file__).resolve().parent`. O pipeline roda em qualquer máquina sem alteração de código.

**Coluna original preservada:** `descricao` nunca é sobrescrita. Toda normalização ocorre em `descricao_normalizada`, mantendo rastreabilidade para auditoria.

**Remoção do TOTAL no extract:** a linha de TOTAL é removida na camada bronze porque é um artefato do layout da planilha, não um dado. O transform trata apenas dados — cabeçalhos internos residuais são removidos via `LINHAS_IGNORADAS` definido no `config.py`.

**Motor de regras determinístico:** a categorização de despesas usa um dicionário de mapeamento explícito, sem ML ou fuzzy matching. É auditável, testável e fácil de manter — adicionar uma nova categoria é uma linha no dicionário.

**Extração do ano pelo nome do arquivo:** permite processar múltiplos anos sem alteração de código. Lança `ValueError` com mensagem clara se o padrão não for encontrado.

**Arquivos temporários ignorados:** filtro `~$` no listing evita falhas ao processar arquivos Excel abertos.

---

## Autor

**Victor**  
Análise de Dados | Python · SQL · Power BI  
[LinkedIn](https://linkedin.com/in/seu-perfil) · [GitHub](https://github.com/seu-usuario)
