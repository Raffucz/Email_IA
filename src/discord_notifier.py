import requests


def send_embed(webhook_url: str, sender: str, summary: str, subject: str) -> None:
    embed = {
        "embeds": [
            {
                "title": subject if subject else "Nova vaga",
                "description": summary if summary else "Sem resumo disponível.",
                "fields": [
                    {
                        "name": "Remetente",
                        "value": sender if sender else "Desconhecido",
                        "inline": False,
                    }
                ],
                "color": 3447003,
            }
        ]
    }
    response = requests.post(webhook_url, json=embed, timeout=30)
    response.raise_for_status()
