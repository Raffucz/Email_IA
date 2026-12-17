import os

from dotenv import load_dotenv


class Config:
    def __init__(self) -> None:
        self.EMAIL: str = os.getenv("EMAIL", "")
        self.APP_PASSWORD: str = os.getenv("APP_PASSWORD", "")
        self.CHECK_INTERVAL_MINUTES: int = int(os.getenv("CHECK_INTERVAL_MINUTES", "15"))
        self.KEYWORDS: str = os.getenv("KEYWORDS", "vaga,emprego,trabalho")
        self.MODEL_NAME: str = os.getenv("MODEL_NAME", "llama3.1:latest")
        self.OLLAMA_URL: str = os.getenv("OLLAMA_URL", "http://localhost:11434")
        self.DISCORD_WEBHOOK: str = os.getenv("DISCORD_WEBHOOK", "")


def load_config() -> Config:
    load_dotenv()
    config = Config()

    missing = [
        name
        for name, value in (
            ("EMAIL", config.EMAIL),
            ("APP_PASSWORD", config.APP_PASSWORD),
            ("DISCORD_WEBHOOK", config.DISCORD_WEBHOOK),
        )
        if not value.strip()
    ]
    if missing:
        raise RuntimeError(
            "Variaveis obrigatorias ausentes: " + ", ".join(missing)
        )

    return config
