import logging
from typing import List
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime

from src.imap_client import connect_imap, fetch_unseen_ids
from src.email_parser import parse_raw_email
from src.keyword_filter import is_job_related
from src.ollama_client import summarize_vacancy
from src.discord_notifier import send_embed

logger = logging.getLogger(__name__)

def run_cycle(config) -> None:
    keywords = config.KEYWORDS
    if isinstance(keywords, str):
        keywords = [k.strip() for k in keywords.split(",") if k.strip()]

    logger.info("Conectando ao Gmail...")
    imap = connect_imap(config.EMAIL, config.APP_PASSWORD)
    try:
        imap.select("INBOX")
        unseen_ids: List[str] = fetch_unseen_ids(imap)
        
        logger.info(f"Encontrados {len(unseen_ids)} e-mails não lidos importantes.")

        for msg_id in unseen_ids:
            try:
                typ, data = imap.fetch(msg_id, "(RFC822)")
                if typ != "OK" or not data:
                    continue

                raw_bytes = None
                for part in data:
                    if isinstance(part, tuple):
                        raw_bytes = part[1]
                        break
                if raw_bytes is None:
                    continue

                sender, subject, body = parse_raw_email(raw_bytes)
                
                # --- NOVO: FILTRO DE DATA EM PYTHON (Exemplo: últimos 2 dias) ---
                # Como o parse_raw_email pode não retornar a data crua, vamos buscá-la do cabeçalho IMAP se necessário, 
                # ou podemos extrair diretamente do e-mail. Para ser mais simples e seguro, 
                # vamos usar o comando IMAP 'INTERNALDATE' para pegar a data real que o e-mail chegou ao servidor:
                _, date_data = imap.fetch(msg_id, "(INTERNALDATE)")
                email_date = None
                if date_data and isinstance(date_data[0], bytes):
                    # Tenta extrair a data interna do Gmail
                    date_str = date_data[0].decode('utf-8', errors='ignore')
                    # Exemplo de formato retornado pelo IMAP: INTERNALDATE "03-Nov-2026 20:00:00 +0000"
                    try:
                        from email.utils import parsedate_to_datetime
                        import re
                        match = re.search(r'"(.*?)"', date_str)
                        if match:
                            email_date = parsedate_to_datetime(match.group(1))
                    except Exception:
                        pass

                if email_date:
                    # Garante que ambos têm timezone para comparar sem erros
                    if email_date.tzinfo is None:
                        email_date = email_date.replace(tzinfo=timezone.utc)
                    
                    now = datetime.now(timezone.utc)
                    # Define o limite (ex: e-mails com menos de 2 dias / 48 horas)
                    limit_time = now - timedelta(days=2)
                    
                    if email_date < limit_time:
                        logger.info(f" -> Ignorado: E-mail antigo (Recebido em {email_date.strftime('%d/%m/%Y')}).")
                        # Opcional: marca como lido para ele nunca mais aparecer
                        imap.store(msg_id, "+FLAGS", "\\Seen")
                        continue
                # -------------------------------------------------------------

                text: str = f"{subject} {body}"
                logger.info(f"Analisando e-mail: '{subject}'")

                if not is_job_related(text, keywords):
                    logger.info(f" -> Ignorado: Não possui as palavras-chave ou contém termos bloqueados.")
                    # Marca como lido para não reanalisar no próximo ciclo
                    imap.store(msg_id, "+FLAGS", "\\Seen")
                    continue

                logger.info(f" -> Vaga detectada! Enviando para o Ollama ({config.MODEL_NAME})...")
                summary: str = summarize_vacancy(text, config.MODEL_NAME, config.OLLAMA_URL)
                
                logger.info(" -> Resumo gerado! Enviando para o Discord...")
                send_embed(config.DISCORD_WEBHOOK, sender, summary, subject)

                imap.store(msg_id, "+FLAGS", "\\Seen")
                logger.info(" -> Sucesso! E-mail notificado e marcado como lido.")
            except Exception as exc:
                logger.error("Erro ao processar e-mail %s: %s", msg_id, exc, exc_info=True)
    finally:
        try:
            imap.close()
        except Exception:
            pass
        try:
            imap.logout()
        except Exception:
            pass