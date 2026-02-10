import os
from datetime import datetime

# Diretório base do projeto
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Arquivos Excel
ARQUIVO_PRODUTOS = os.path.join(BASE_DIR, "produtos_live.xlsx")
ARQUIVO_CLIENTES = os.path.join(BASE_DIR, "clientes_live.xlsx")

# Arquivo de saída (relatório)
def arquivo_saida():
    return os.path.join(BASE_DIR, f"pedidos_live_{datetime.now().strftime('%Y-%m-%d')}.xlsx")

# Diretórios
BACKUP_DIR = os.path.join(BASE_DIR, "data", "backups")
LOG_DIR = os.path.join(BASE_DIR, "logs")
SESSION_FILE = os.path.join(BASE_DIR, "pedidos_sessao.json")

# Flask
SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "live-vendas-secret-key-2024")
DEBUG = True
PORT = int(os.environ.get("PORT", "5000"))

# Login simples (defina por variavel de ambiente em producao)
LOGIN_USER = os.environ.get("LIVE_VENDAS_USER", "admin")
LOGIN_PASSWORD = os.environ.get("LIVE_VENDAS_PASS", "admin123")
