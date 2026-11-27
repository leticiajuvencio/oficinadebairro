from flask import request


class Falha(Exception):
    def __init__(self, mensagem, status=400):
        super().__init__(mensagem)
        self.status = status


def corpo():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        raise Falha("Envie um objeto JSON.")
    return dados


def texto(dados, campo):
    valor = dados.get(campo)
    if not isinstance(valor, str) or not 1 <= len(valor.strip()) <= 240:
        raise Falha(f"{campo} deve ter entre 1 e 240 caracteres.")
    return valor.strip()


def inteiro(dados, campo):
    valor = dados.get(campo)
    if type(valor) is not int or not 1 <= valor <= 2**63 - 1:
        raise Falha(f"{campo} deve ser um inteiro positivo válido.")
    return valor


def buscar(db, modelo, codigo):
    item = db.session.get(modelo, codigo)
    if item is None:
        raise Falha("Registro não encontrado.", 404)
    return item


