"""Servidor de produção (funciona em Windows, Linux e Mac).

Uso:  python servidor.py
Porta e endereço podem ser alterados no arquivo .env (PORTA, HOST).
"""
import os

from waitress import serve

from app import app

if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    porta = int(os.environ.get("PORTA", "8000"))
    print(f"Sistema no ar em http://localhost:{porta}  (Ctrl+C para parar)")
    serve(app, host=host, port=porta)
