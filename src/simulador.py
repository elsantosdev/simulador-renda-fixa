import math
from typing import Any


def taxa_mensal_equivalente(taxa_anual_pct: float) -> float:
    return (1.0 + taxa_anual_pct / 100.0) ** (1.0 / 12.0) - 1.0


def aliquota_ir(meses: int, tabela_ir: list[dict[str, Any]]) -> float:
    for faixa in tabela_ir:
        if meses <= faixa["ate_meses"]:
            return float(faixa["aliquota"]) / 100.0
    return 0.15


def simular_montante_liquido(
    valor_inicial: float,
    taxa_mensal: float,
    meses: int,
    isento_ir: bool,
    tabela_ir: list[dict[str, Any]],
    taxa_custodia_anual_pct: float = 0.0,
) -> dict[str, float]:
    custodia_mensal = (taxa_custodia_anual_pct / 100.0) / 12.0
    taxa_efetiva = max(0.0, taxa_mensal - custodia_mensal)

    montante_bruto = valor_inicial * ((1.0 + taxa_efetiva) ** meses)
    rendimento_bruto = montante_bruto - valor_inicial

    ir_pago = 0.0 if isento_ir else max(0.0, rendimento_bruto) * aliquota_ir(meses, tabela_ir)
    montante_liquido = montante_bruto - ir_pago

    return {
        "valor_inicial": round(valor_inicial, 2),
        "montante_bruto": round(montante_bruto, 2),
        "ir_pago": round(ir_pago, 2),
        "montante_liquido": round(montante_liquido, 2),
        "rendimento_liquido": round(montante_liquido - valor_inicial, 2),
    }


def meses_para_meta(
    valor_inicial: float,
    aporte_mensal: float,
    meta: float,
    taxa_mensal: float,
    max_meses: int = 600,
) -> int | None:
    if valor_inicial >= meta:
        return 0
    if aporte_mensal <= 0 and taxa_mensal <= 0:
        return None

    saldo = valor_inicial
    for mes in range(1, max_meses + 1):
        saldo = saldo * (1.0 + taxa_mensal) + aporte_mensal
        if saldo >= meta:
            return mes
    return None


def simular_cota_fii(valor_disponivel: float, cotacao: float, dy_anual_pct: float) -> dict[str, float]:
    cotas = math.floor(valor_disponivel / cotacao) if cotacao > 0 else 0
    valor_alocado = cotas * cotacao
    troco = valor_disponivel - valor_alocado
    dy_mensal = taxa_mensal_equivalente(dy_anual_pct)
    renda_mensal_est = valor_alocado * dy_mensal
    return {
        "cotas": cotas,
        "valor_alocado": round(valor_alocado, 2),
        "troco": round(troco, 2),
        "renda_mensal_est": round(renda_mensal_est, 2),
        "renda_anual_est": round(renda_mensal_est * 12.0, 2),
    }