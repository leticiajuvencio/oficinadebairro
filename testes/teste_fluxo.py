"""Testes de integração com HTTP real e quatro bancos temporários."""
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest

import requests

RAIZ = Path(__file__).resolve().parents[1]
SERVICOS = ("voluntarios", "objetos", "ordens", "laudos")


class Fluxo(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.pasta.cleanup)
        self.processos = {}
        self.portas = {}
        sockets = []
        for nome in SERVICOS:
            sock = socket.socket()
            sock.bind(("127.0.0.1", 0))
            sockets.append(sock)
            self.portas[nome] = sock.getsockname()[1]
        for sock in sockets:
            sock.close()
        self.addCleanup(self.parar_todos)
        for nome in SERVICOS:
            self.iniciar(nome)

    def iniciar(self, nome):
        ambiente = os.environ.copy()
        ambiente["PASTA_BANCO"] = str(Path(self.pasta.name) / nome)
        for servico, porta in self.portas.items():
            ambiente[servico.upper() + "_URL"] = f"http://127.0.0.1:{porta}"
        self.processos[nome] = subprocess.Popen(
            [sys.executable, "-m", "flask", "--app", "app:app", "run",
             "--port", str(self.portas[nome])],
            cwd=RAIZ / f"servico_{nome}", env=ambiente, stdout=subprocess.DEVNULL)
        for _ in range(100):
            try:
                if self.http(nome, "GET", "/api/health").ok:
                    return
            except requests.ConnectionError:
                pass
            time.sleep(0.05)
        self.fail(f"Falha ao iniciar {nome}")

    def parar(self, nome):
        proc = self.processos.pop(nome)
        proc.terminate()
        proc.wait(timeout=10)

    def parar_todos(self):
        for nome in list(self.processos):
            self.parar(nome)

    def http(self, nome, metodo, caminho, dados=None):
        return requests.request(metodo, f"http://127.0.0.1:{self.portas[nome]}{caminho}",
                                json=dados, timeout=10)

    def pedir(self, nome, metodo, sufixo, status, dados=None):
        r = self.http(nome, metodo, "/" + nome + sufixo, dados)
        self.assertEqual(r.status_code, status, r.text)
        return r.json() if r.content else None

    def preparar(self):
        self.pedir("voluntarios", "POST", "", 201, {"nome": "Ana", "especialidade": "Elétrica"})
        self.pedir("objetos", "POST", "", 201, {"nome": "Luminária", "defeito": "Sem luz"})
        self.ordem = {"objeto_id": 1, "voluntario_id": 1, "descricao": "Verificar cabo"}
        self.pedir("ordens", "POST", "", 201, self.ordem)
        self.pedir("laudos", "POST", "", 201, {"ordem_id": 1, "parecer": "Cabo substituído"})

    def test_emissao_com_retomada(self):
        self.preparar()
        self.parar("ordens")
        self.pedir("laudos", "PUT", "/1/emissao", 503)
        self.assertEqual(self.pedir("laudos", "GET", "/1", 200)["status"], "pendente")
        self.iniciar("ordens")
        for _ in range(2):
            self.assertEqual(self.pedir("laudos", "PUT", "/1/emissao", 200)["status"], "emitido")
        self.assertEqual(self.pedir("ordens", "GET", "/1", 200)["status"], "encerrada")
        self.pedir("laudos", "DELETE", "/1", 409)

    def test_crud_compensacao_e_validacao(self):
        self.preparar()
        for nome, dados in [
            ("voluntarios", {"nome": "Bia", "especialidade": "Costura"}),
            ("objetos", {"nome": "Bolsa", "defeito": "Rasgo"}),
            ("ordens", {"descricao": "Revisar o reparo"}),
            ("laudos", {"parecer": "Reparo revisado"}),
        ]:
            self.assertEqual(len(self.pedir(nome, "GET", "", 200)), 1)
            editado = self.pedir(nome, "PUT", "/1", 200, dados)
            for campo, valor in dados.items():
                self.assertEqual(editado[campo], valor)
        self.pedir("ordens", "DELETE", "/1", 204)
        self.pedir("laudos", "PUT", "/1/emissao", 409)
        self.assertEqual(self.pedir("laudos", "GET", "/1", 200)["status"], "rascunho")
        self.pedir("laudos", "DELETE", "/1", 204)
        self.pedir("laudos", "GET", "/1", 404)
        self.pedir("ordens", "POST", "", 404, {**self.ordem, "objeto_id": 999})
        self.pedir("ordens", "POST", "", 400, {**self.ordem, "objeto_id": True})
        self.pedir("objetos", "DELETE", "/1", 204)
        self.pedir("ordens", "POST", "", 409, self.ordem)
        self.pedir("voluntarios", "DELETE", "/1", 204)
        self.assertEqual(len(self.pedir("ordens", "GET", "", 200)), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
