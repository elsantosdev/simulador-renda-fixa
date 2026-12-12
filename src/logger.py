import logging
from pathlib import Path


def configurar_logger(log_dir: str = "logs", nivel: int = logging.INFO) -> logging.Logger:
    caminho_logs = Path(log_dir)
    caminho_logs.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("simulador_investimentos")
    logger.setLevel(nivel)

    if not logger.handlers:
        formato = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(module)s:%(lineno)d | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        console_handler = logging.StreamHandler()
        console_handler.setLevel(nivel)
        console_handler.setFormatter(formato)

        file_handler = logging.FileHandler(caminho_logs / "simulador.log", encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formato)

        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

    return logger