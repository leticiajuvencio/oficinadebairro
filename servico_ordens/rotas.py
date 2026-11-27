from flask import Blueprint
from comum import corpo
import regras

api = Blueprint("ordens", __name__)


@api.get("/ordens")
def listar():
    return regras.listar()


@api.get("/ordens/<int:codigo>")
def consultar(codigo):
    return regras.consultar(codigo)


@api.post("/ordens")
def criar():
    return regras.criar(corpo()), 201


@api.put("/ordens/<int:codigo>")
def editar(codigo):
    return regras.editar(codigo, corpo())


@api.delete("/ordens/<int:codigo>")
def excluir(codigo):
    regras.excluir(codigo)
    return "", 204


@api.put("/ordens/<int:codigo>/encerramento")
def encerrar(codigo):
    return regras.encerrar(codigo)
