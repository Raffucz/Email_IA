import logging
import time

import schedule

from src.config import load_config
from src.orchestrator import run_cycle


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    config = load_config()
    schedule.every(config.CHECK_INTERVAL_MINUTES).minutes.do(run_cycle, config)

    # --- LINHAS ADICIONADAS AQUI ---
    logging.info("Iniciando a primeira verificação imediata...")
    run_cycle(config)
    # -------------------------------

    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        logging.info("Interrompido pelo usuário.")


if __name__ == "__main__":
    main()