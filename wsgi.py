import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE_DIR, "live_vendas"))

from app import criar_app  # noqa: E402

app = criar_app()
