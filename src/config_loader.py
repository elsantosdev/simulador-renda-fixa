import yaml
from pathlib import Path
from typing import Any

def _merge_dict(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    resultado = dict(base)
    for chave, valor in override.items():
        if isinstance(valor, dict) and isinstance(resultado.get(chave), dict):
            resultado[chave] = _merge_dict(resultado[chave], valor)
        else:
            resultado[chave] = valor
    return resultado


def _ler_yaml(caminho: Path) -> dict[str, Any]:
    with caminho.open("r", encoding="utf-8") as arquivo:
        dados = yaml.safe_load(arquivo)
    if not isinstance(dados, dict):
        raise ValueError(f"Arquivo YAML inválido ou vazio: {caminho}")
    return dados


def carregar_configuracao(
    caminho_explicito: str | Path | None = None,
    incluir_local: bool = True,
) -> tuple[dict[str, Any], Path]:
    raiz_projeto = Path(__file__).resolve().parent.parent

    if caminho_explicito is not None:
        caminho_base = Path(caminho_explicito).expanduser().resolve()
    else:
        caminho_base = (raiz_projeto / "config" / "investimentos.yaml").resolve()

    if not caminho_base.exists():
        raise FileNotFoundError(f"Arquivo de configuração não encontrado: {caminho_base}")

    config = _ler_yaml(caminho_base)

    if incluir_local and caminho_explicito is None:
        arquivo_local = raiz_projeto / "config" / "investimentos.local.yaml"
        if arquivo_local.exists():
            config = _merge_dict(config, _ler_yaml(arquivo_local))

    return config, caminho_base