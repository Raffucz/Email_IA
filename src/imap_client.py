import imaplib
from typing import List

def connect_imap(email: str, password: str) -> imaplib.IMAP4_SSL:
    imap: imaplib.IMAP4_SSL = imaplib.IMAP4_SSL("imap.gmail.com")
    imap.login(email, password)
    return imap

def fetch_unseen_ids(imap: imaplib.IMAP4_SSL) -> List[str]:
    status, _ = imap.select("INBOX")
    if status != "OK":
        return []
    
    # Usamos apenas o filtro nativo do IMAP para não lidos e passamos a regra do Gmail entre aspas como string única
    typ, data = imap.search(None, 'UNSEEN', 'X-GM-RAW', 'is:important')
    if typ != "OK" or not data or not data[0]:
        return []
        
    raw: bytes = data[0]
    if isinstance(raw, bytes):
        raw_str: str = raw.decode("utf-8", errors="replace")
    else:
        raw_str = str(raw)
        
    return [msg_id.strip() for msg_id in raw_str.split() if msg_id.strip()]