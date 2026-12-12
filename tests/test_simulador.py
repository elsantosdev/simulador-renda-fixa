from src.config_loader import carregar_configuracao
from src.simulador import (
    aliquota_ir,
    meses_para_meta,
    simular_cota_fii,
    simular_montante_liquido,
    taxa_mensal_equivalente,
)


def test_carregar_configuracao_padrao():
    config, origem = carregar_configuracao()
    assert origem.name == "investimentos.yaml"
    assert "macro" in config
    assert "modalidades" in config
    assert len(config["fiis_referencia"]) == 10


def test_aliquota_ir_regressivo():
    tabela = [
        {"ate_meses": 6, "aliquota": 22.5},
        {"ate_meses": 12, "aliquota": 20.0},
        {"ate_meses": 24, "aliquota": 17.5},
        {"ate_meses": 9999, "aliquota": 15.0},
    ]
    assert aliquota_ir(3, tabela) == 0.225
    assert aliquota_ir(12, tabela) == 0.20
    assert aliquota_ir(18, tabela) == 0.175
    assert aliquota_ir(36, tabela) == 0.15


def test_simular_montante_isento_vs_tributado():
    tabela = [{"ate_meses": 12, "aliquota": 20.0}, {"ate_meses": 9999, "aliquota": 15.0}]
    isento = simular_montante_liquido(1000.0, 0.01, 12, True, tabela)
    tributado = simular_montante_liquido(1000.0, 0.01, 12, False, tabela)

    assert isento["ir_pago"] == 0.0
    assert isento["montante_liquido"] == isento["montante_bruto"]
    assert tributado["ir_pago"] > 0.0
    assert tributado["montante_liquido"] < isento["montante_liquido"]


def test_meses_para_meta():
    assert meses_para_meta(5000.0, 100.0, 5000.0, 0.01) == 0
    meses = meses_para_meta(1000.0, 500.0, 5000.0, 0.01)
    assert meses is not None and meses > 0
    assert meses_para_meta(1000.0, 0.0, 5000.0, 0.0) is None


def test_simular_cota_fii():
    res = simular_cota_fii(100.0, 10.0, 12.0)
    assert res["cotas"] == 10
    assert res["valor_alocado"] == 100.0
    assert res["troco"] == 0.0
    assert res["renda_mensal_est"] > 0.0
    assert abs(taxa_mensal_equivalente(12.0) - ((1.12 ** (1 / 12)) - 1)) < 1e-9