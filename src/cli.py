import argparse
import platform
from rich.console import Console
from rich.prompt import FloatPrompt, IntPrompt, Prompt
from rich.table import Table

from src.config_loader import carregar_configuracao
from src.logger import configurar_logger
from src.simulador import (
    meses_para_meta,
    simular_cota_fii,
    simular_montante_liquido,
    taxa_mensal_equivalente,
)

console = Console()
logger = configurar_logger()


def obter_taxa_mensal_modalidade(chave: str, config: dict) -> tuple[float, bool, float]:
    macro = config["macro"]
    mod = config["modalidades"][chave]
    isento_ir = bool(mod.get("isento_ir", False))
    custodia = float(macro.get("taxa_custodia_b3_anual", 0.0)) if chave == "tesouro_selic" else 0.0

    if "rendimento_mensal_pct" in mod:
        return float(mod["rendimento_mensal_pct"]) / 100.0, isento_ir, custodia

    cdi_anual = float(macro["taxa_cdi_anual"])
    pct_cdi = float(mod.get("percentual_cdi", 100.0)) / 100.0
    taxa_anual_efetiva = cdi_anual * pct_cdi - float(mod.get("taxa_adm_anual_pct", 0.0))
    return taxa_mensal_equivalente(taxa_anual_efetiva), isento_ir, custodia


def cmd_comparar(args: argparse.Namespace, config: dict) -> None:
    logger.info("Comparando modalidades | valor=R$ %.2f | meses=%d", args.valor, args.meses)
    tabela = Table(title=f"Simulação de R$ {args.valor:,.2f} em {args.meses} meses")
    tabela.add_column("Modalidade", style="cyan")
    tabela.add_column("Montante Bruto", justify="right")
    tabela.add_column("IR Estimado", justify="right", style="yellow")
    tabela.add_column("Montante Líquido", justify="right", style="green")
    tabela.add_column("Rendimento Líquido", justify="right", style="bold green")

    for chave, dados in config["modalidades"].items():
        taxa_m, isento, custodia = obter_taxa_mensal_modalidade(chave, config)
        res = simular_montante_liquido(
            valor_inicial=args.valor,
            taxa_mensal=taxa_m,
            meses=args.meses,
            isento_ir=isento,
            tabela_ir=config["ir_regressivo_meses"],
            taxa_custodia_anual_pct=custodia,
        )
        tabela.add_row(
            dados["nome"],
            f"R$ {res['montante_bruto']:,.2f}",
            f"R$ {res['ir_pago']:,.2f}",
            f"R$ {res['montante_liquido']:,.2f}",
            f"R$ {res['rendimento_liquido']:,.2f}",
        )

    console.print(tabela)


def cmd_meta(args: argparse.Namespace, config: dict) -> None:
    logger.info(
        "Calculando meta | inicial=R$ %.2f | aporte=R$ %.2f | meta=R$ %.2f | mod=%s",
        args.inicial,
        args.aporte,
        args.meta,
        args.modalidade,
    )
    if args.modalidade not in config["modalidades"]:
        logger.error("Modalidade inválida: %s", args.modalidade)
        console.print(f"[red]Modalidade inválida.[/red] Opções: {', '.join(config['modalidades'].keys())}")
        return

    taxa_m, _, _ = obter_taxa_mensal_modalidade(args.modalidade, config)
    meses = meses_para_meta(args.inicial, args.aporte, args.meta, taxa_m)

    if meses is None:
        console.print("[yellow]Não foi possível atingir a meta no limite de 50 anos.[/yellow]")
    else:
        anos, resto_meses = divmod(meses, 12)
        nome = config["modalidades"][args.modalidade]["nome"]
        console.print(
            f"[bold green]Meta de R$ {args.meta:,.2f} atingida em {meses} meses[/bold green] "
            f"({anos} anos e {resto_meses} meses) aplicando em [cyan]{nome}[/cyan]."
        )


def cmd_fiis(args: argparse.Namespace, config: dict) -> None:
    logger.info("Simulando FIIs | valor=R$ %.2f", args.valor)
    tabela = Table(title=f"Simulação nos 10 FIIs de Referência (Aporte: R$ {args.valor:,.2f})")
    tabela.add_column("Ticker", style="bold cyan")
    tabela.add_column("Fundo")
    tabela.add_column("Cota Base", justify="right")
    tabela.add_column("Qtd. Cotas", justify="right")
    tabela.add_column("Alocado", justify="right")
    tabela.add_column("Troco", justify="right")
    tabela.add_column("Renda Mensal Est.", justify="right", style="green")

    for fii in config["fiis_referencia"]:
        res = simular_cota_fii(args.valor, float(fii["cotacao_base"]), float(fii["dividend_yield_anual_pct"]))
        tabela.add_row(
            fii["ticker"],
            fii["nome"],
            f"R$ {fii['cotacao_base']:,.2f}",
            str(res["cotas"]),
            f"R$ {res['valor_alocado']:,.2f}",
            f"R$ {res['troco']:,.2f}",
            f"R$ {res['renda_mensal_est']:,.2f}",
        )

    console.print(tabela)


def _ler_float_nao_negativo(mensagem: str, padrao: float) -> float:
    while True:
        valor = FloatPrompt.ask(mensagem, default=padrao)
        if valor >= 0:
            return valor
        console.print("[red]Digite um valor maior ou igual a zero.[/red]")


def menu_interativo(config: dict) -> None:
    logger.info("Iniciando modo interativo")
    while True:
        console.print("\n[bold cyan]=== Simulador de Renda Fixa e FIIs ===[/bold cyan]")
        console.print("1 - Comparar modalidades por valor e prazo")
        console.print("2 - Calcular tempo para atingir uma meta")
        console.print("3 - Simular compra de cotas e renda nos 10 FIIs")
        console.print("0 - Sair\n")

        opcao = Prompt.ask("Escolha uma opção", choices=["0", "1", "2", "3"], default="1")
        match opcao:
            case "0":
                break
            case "1":
                valor = _ler_float_nao_negativo("Quanto você quer investir agora? (R$)", 1000.0)
                meses = IntPrompt.ask("Por quantos meses quer simular?", default=12)
                cmd_comparar(argparse.Namespace(valor=valor, meses=meses), config)
            case "2":
                inicial = _ler_float_nao_negativo("Quanto você já tem guardado hoje? (R$)", 1000.0)
                aporte = _ler_float_nao_negativo("Quanto vai aportar por mês? (R$)", 500.0)
                meta = _ler_float_nao_negativo("Qual é o valor da sua meta? (R$)", 20000.0)
                opcoes_mod = list(config["modalidades"].keys())
                console.print(f"Modalidades disponíveis: [cyan]{', '.join(opcoes_mod)}[/cyan]")
                modalidade = Prompt.ask("Modalidade", choices=opcoes_mod, default=opcoes_mod[0])
                cmd_meta(
                    argparse.Namespace(inicial=inicial, aporte=aporte, meta=meta, modalidade=modalidade),
                    config,
                )
            case "3":
                valor = _ler_float_nao_negativo("Quanto você quer investir nos FIIs agora? (R$)", 1000.0)
                cmd_fiis(argparse.Namespace(valor=valor), config)


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulador de Renda Fixa e FIIs")
    parser.add_argument("--config", default=None, help="Caminho opcional para arquivo YAML de configuração")
    subparsers = parser.add_subparsers(dest="comando", required=False)

    p_comp = subparsers.add_parser("comparar", help="Compara rendimento de um valor nas modalidades")
    p_comp.add_argument("--valor", type=float, required=True, help="Valor inicial em R$")
    p_comp.add_argument("--meses", type=int, default=12, help="Prazo em meses (padrão: 12)")

    p_meta = subparsers.add_parser("meta", help="Calcula tempo para atingir uma meta financeira")
    p_meta.add_argument("--inicial", type=float, required=True, help="Valor inicial (R$ Y)")
    p_meta.add_argument("--aporte", type=float, default=0.0, help="Aporte mensal em R$")
    p_meta.add_argument("--meta", type=float, required=True, help="Objetivo final (R$ X)")
    p_meta.add_argument("--modalidade", default="cdb_100_cdi", help="Chave da modalidade no YAML")

    p_fiis = subparsers.add_parser("fiis", help="Simula compra de cotas e renda estimada nos FIIs")
    p_fiis.add_argument("--valor", type=float, required=True, help="Valor disponível para investir em R$")

    args = parser.parse_args()
    config, caminho_cfg = carregar_configuracao(args.config)
    logger.debug("SO=%s | Config carregada=%s", platform.system(), caminho_cfg)

    match args.comando:
        case None:
            menu_interativo(config)
        case "comparar":
            cmd_comparar(args, config)
        case "meta":
            cmd_meta(args, config)
        case "fiis":
            cmd_fiis(args, config)

if __name__ == "__main__":
    main()