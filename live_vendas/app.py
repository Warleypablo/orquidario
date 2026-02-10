import os
import sys
import logging
from datetime import datetime

from flask import Flask, request, session, redirect, url_for, jsonify

# Garantir que o diretório do app esteja no path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import SECRET_KEY, DEBUG, PORT, LOG_DIR, LOGIN_USER, LOGIN_PASSWORD
from data.excel_manager import ExcelManager
from services.order_service import OrderService
from routes.main_routes import main_bp
from routes.auth_routes import auth_bp
from routes.client_routes import client_bp
from routes.product_routes import product_bp
from routes.order_routes import order_bp


def configurar_logging():
    os.makedirs(LOG_DIR, exist_ok=True)
    log_file = os.path.join(LOG_DIR, "app.log")
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler()
        ]
    )


def criar_app():
    configurar_logging()
    logger = logging.getLogger(__name__)

    app = Flask(__name__)
    app.secret_key = SECRET_KEY
    app.config["LOGIN_USER"] = LOGIN_USER
    app.config["LOGIN_PASSWORD"] = LOGIN_PASSWORD

    # Inicializar serviços
    excel_manager = ExcelManager()
    order_service = OrderService(excel_manager)

    # Disponibilizar nos routes via app.config
    app.config["excel_manager"] = excel_manager
    app.config["order_service"] = order_service

    # Registrar blueprints
    app.blueprints_list = [auth_bp, main_bp, client_bp, product_bp, order_bp]
    for bp in app.blueprints_list:
        app.register_blueprint(bp)

    # Autenticacao simples
    @app.before_request
    def exigir_login():
        if request.path.startswith("/static/"):
            return None
        if request.path in ("/login", "/logout"):
            return None
        if session.get("logged_in"):
            return None
        if request.path.startswith("/api/"):
            return jsonify({"sucesso": False, "mensagem": "Nao autenticado."}), 401
        return redirect(url_for("auth.login", next=request.path))

    # Variável de template para data atual
    @app.context_processor
    def inject_now():
        return {
            "now": datetime.now().strftime("%Y-%m-%d"),
            "is_logged_in": session.get("logged_in", False),
            "current_user": session.get("user", "")
        }

    logger.info("Aplicacao Live Vendas iniciada.")
    return app


if __name__ == "__main__":
    app = criar_app()
    print(f"\n  Live Vendas rodando em: http://localhost:{PORT}\n")
    app.run(debug=DEBUG, port=PORT)
