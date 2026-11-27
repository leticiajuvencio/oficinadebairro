from comum import Falha
from integracao import chamar


def validar_cadastros(voluntario_id, objeto_id):
    for nome, porta, codigo in [
        ("voluntarios", 5001, voluntario_id),
        ("objetos", 5002, objeto_id),
    ]:
        cadastro = chamar(nome, porta, "GET", f"/{nome}/{codigo}")
        if not cadastro["ativo"]:
            raise Falha(f"Cadastro arquivado em {nome}.", 409)
