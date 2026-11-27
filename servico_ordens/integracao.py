import os
import requests
from comum import Falha


def chamar(servico, porta, metodo, caminho):
    base = os.getenv(f"{servico.upper()}_URL", f"http://127.0.0.1:{porta}")
    try:
        resposta = requests.request(metodo, base.rstrip("/") + caminho, timeout=(3, 5))
        dados = resposta.json()
    except (requests.RequestException, ValueError) as exc:
        raise Falha(f"Sem resposta válida de {servico}. Tente novamente.", 503) from exc
    if not isinstance(dados, dict):
        raise Falha(f"Resposta inesperada de {servico}.", 502)
    if not resposta.ok:
        status = resposta.status_code if resposta.status_code < 500 else 503
        raise Falha(f"{servico}: {dados.get('erro', 'falha na integração')}", status)
    return dados
