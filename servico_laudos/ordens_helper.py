from integracao import chamar


def consultar_ordem(codigo):
    return chamar("ordens", 5003, "GET", f"/ordens/{codigo}")


def encerrar_ordem(codigo):
    return chamar("ordens", 5003, "PUT", f"/ordens/{codigo}/encerramento")
