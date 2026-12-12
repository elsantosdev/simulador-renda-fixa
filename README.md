# Simulador de Renda Fixa e FIIs (Python)

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![Multiplataforma](https://img.shields.io/badge/SO-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)
![Testes](https://img.shields.io/badge/Testes-pytest-green?logo=pytest)

Ferramenta de linha de comando (CLI) desenvolvida em Python para simular e comparar projeções de rendimento em ativos brasileiros de **Renda Fixa** (**Poupança**, **CDB**, **Tesouro Direto**) e nos **10 Fundos Imobiliários (FIIs)** configurados como referência.

> **Aviso:** Projeto com finalidade estritamente educacional e de estudo de programação. As taxas, alíquotas, cotações e *dividend yields* são parâmetros ilustrativos editáveis via arquivo YAML e não constituem recomendação de investimento.

---

## Principais Funcionalidades

- **Comparativo entre modalidades (`comparar`):** projeta o montante bruto, a estimativa de Imposto de Renda conforme a tabela regressiva e o rendimento líquido de um valor inicial ao longo de um prazo em meses.
- **Planejamento de metas (`meta`):** calcula em quantos meses um capital inicial somado a aportes mensais recorrentes atinge um objetivo financeiro na modalidade escolhida.
- **Simulação em 10 FIIs de referência (`fiis`):** calcula quantas cotas inteiras cabem no valor informado, o saldo restante (troco) e uma estimativa mensal/anual de proventos com base na cotação e no *dividend yield* configurados.
- **Modo interativo e subcomandos:** execute `simulador` para navegar pelo menu guiado no terminal ou informe subcomandos diretamente para uso rápido e automação.
- **Configuração desacoplada (`config/investimentos.yaml`):** altere taxas macroeconômicas, percentuais do CDI, regras de IR e ativos sem modificar o código-fonte. Suporta ainda um arquivo opcional `config/investimentos.local.yaml` (ignorado pelo Git) para ajustes pessoais.
- **Observabilidade com `logging`:** registra eventos de execução, parâmetros simulados e diagnóstico de ambiente em `logs/simulador.log`.
- **Suporte multiplataforma:** manipulação de caminhos e codificação UTF-8 compatível com Windows, Linux e macOS.

---

## Estrutura do Projeto

```text
simulador-renda-fixa/
├── config/
│   └── investimentos.yaml      # Parâmetros de taxas, alíquotas e FIIs de referência
├── src/
│   ├── __init__.py
│   ├── cli.py                  # Interface de terminal (menu interativo e subcomandos)
│   ├── config_loader.py        # Leitura e mesclagem multiplataforma do YAML
│   ├── logger.py               # Configuração de logs em console e arquivo
│   └── simulador.py            # Cálculos financeiros, IR regressivo e cotas de FIIs
├── tests/
│   └── test_simulador.py       # Testes unitários com pytest
├── .gitignore
├── pyproject.toml              # Metadados, dependências e entrypoint CLI
└── README.md
```

---

## Pré-requisitos

- **Python 3.11** ou superior
- **Git**

---

## Instalação

1. **Clone o repositório:**

```bash
git clone [https://github.com/elsantosdev/simulador-renda-fixa.git](https://github.com/elsantosdev/simulador-renda-fixa.git)
cd simulador-renda-fixa
```

2. **Crie e ative o ambiente virtual (`.venv`):**

- **Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

- **Windows (PowerShell):**

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

- **Windows (CMD):**

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

3. **Instale o projeto e as dependências de desenvolvimento:**

```bash
pip install -e ".[dev]"
```

---

## Como Usar

### 1. Modo Interativo (Menu Guiado)

Basta executar o comando principal sem argumentos para abrir o menu no terminal:

```bash
simulador
```

*(Caso prefira executar sem instalar o entrypoint, utilize `python -m src.cli`.)*

### 2. Execução Direta via Subcomandos

**Comparar modalidades de Renda Fixa:**

```bash
simulador comparar --valor 1000 --meses 12
```

**Calcular tempo até atingir uma meta financeira:**

```bash
simulador meta --inicial 1000 --aporte 500 --meta 20000 --modalidade cdb_100_cdi
```

**Simular compra de cotas e renda estimada nos 10 FIIs:**

```bash
simulador fiis --valor 1000
```

**Usar um arquivo de configuração alternativo:**

```bash
simulador --config caminho/para/meu_config.yaml comparar --valor 5000 --meses 24
```

---

## Personalizando Taxas e Ativos

Todas as premissas de cálculo ficam centralizadas em `config/investimentos.yaml`:

```yaml
macro:
  taxa_cdi_anual: 13.65
  tr_mensal: 0.1689
  taxa_custodia_b3_anual: 0.20

modalidades:
  poupanca:
    nome: "Poupança"
    isento_ir: true
    rendimento_mensal_pct: 0.67
  cdb_100_cdi:
    nome: "CDB 100% CDI"
    isento_ir: false
    percentual_cdi: 100.0
```

Se quiser testar valores próprios sem alterar o arquivo versionado no repositório, crie uma cópia chamada `config/investimentos.local.yaml` com os campos que deseja sobrescrever — ela será carregada automaticamente e ignorada pelo `.gitignore`.

---

## Executando os Testes

Para validar as fórmulas de juros compostos, tabela regressiva de IR, metas e cálculo de cotas:

```bash
pytest -v
```

---

## Roadmap de Evolução

- [ ] Exportação dos resultados de simulação para CSV ou JSON
- [ ] Inclusão de aportes mensais também no comando `comparar`
- [ ] Gráficos de evolução patrimonial no terminal ou exportação de relatórios
- [ ] Integração opcional com APIs públicas para atualização automática de CDI e cotações

---

## Licença

Este projeto está sob a licença MIT. Sinta-se à vontade para estudar, modificar e evoluir.