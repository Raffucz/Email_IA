from typing import List

def is_job_related(text: str, keywords: List[str]) -> bool:
    lowered: str = text.lower()
    
    # Lista de termos que indicam que o e-mail NÃO é uma vaga (suporte, tickets, spam, etc.)
    negative_keywords = ["suporte", "ticket", "solicitação", "zendesk", "protocolo", "atendimento"]
    for neg in negative_keywords:
        if neg in lowered:
            return False  # Se achar alguma palavra negativa, descarta na hora!

    # Verifica se contém pelo menos uma das palavras-chave desejadas para vagas
    for keyword in keywords:
        cleaned: str = keyword.strip().lower()
        if cleaned and cleaned in lowered:
            return True
            
    return False