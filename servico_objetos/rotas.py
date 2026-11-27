from flask import Blueprint
from comum import corpo
import regras

api = Blueprint("objetos", __name__)


@api.get("/objetos")
def listar():
    return regras.listar()


@api.get("/objetos/<int:codigo>")
def consultar(codigo):
    return regras.consultar(codigo)


@api.post("/objetos")
def criar():
    return regras.criar(corpo()), 201


@api.put("/objetos/<int:codigo>")
def editar(codigo):
    return regras.editar(codigo, corpo())


@api.delete("/objetos/<int:codigo>")
def excluir(codigo):
    regras.excluir(codigo)
    return "", 204
