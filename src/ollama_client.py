import logging
import requests

logger = logging.getLogger(__name__)

def summarize_vacancy(text: str, model_name: str, ollama_url: str) -> str:
    # 1. Corta o texto para no máximo 6000 caracteres (evita estourar a memória da IA com links gigantes do LinkedIn)
    safe_text = text[:6000]
    
    # 2. Limpa espaços ou aspas acidentais que possam ter vindo do arquivo .env
    clean_model = model_name.strip().replace('"', '').replace("'", "")

    prompt: str = (
        "Resuma a seguinte vaga de emprego de forma clara e objetiva, "
        "destacando cargo, empresa, requisitos principais e benefícios.\n\n"
        "Texto:\n" + safe_text
    )
    
    payload = {
        "model": clean_model,
        "prompt": prompt,
        "stream": False,
    }
    
    url: str = ollama_url.rstrip("/") + "/api/generate"
    
    # Aumentei o timeout para 120s, pois o Llama 3.1 pode demorar um pouco na primeira execução
    response = requests.post(url, json=payload, timeout=None)
    
    # 3. Se der erro 400, imprime a mensagem exata de erro que o Ollama devolveu
    if response.status_code != 200:
        logger.error(f"Detalhe do erro devolvido pelo Ollama: {response.text}")
        
    response.raise_for_status()
    data: dict = response.json()
    return str(data.get("response", "")).strip()