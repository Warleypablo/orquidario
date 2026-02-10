from flask import Blueprint, render_template, jsonify, current_app

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    excel = current_app.config["excel_manager"]
    produtos = excel.carregar_produtos()
    clientes = excel.carregar_clientes()
    return render_template(
        "index.html",
        qtd_produtos=len(produtos),
        qtd_clientes=len(clientes)
    )


@main_bp.route("/pedidos")
def pedidos_page():
    return render_template("orders.html")


@main_bp.route("/api/atualizar", methods=["POST"])
def atualizar_listas():
    excel = current_app.config["excel_manager"]
    try:
        produtos = excel.carregar_produtos()
        clientes = excel.carregar_clientes()
        return jsonify({
            "sucesso": True,
            "mensagem": "Listas recarregadas do Excel.",
            "qtd_produtos": len(produtos),
            "qtd_clientes": len(clientes)
        })
    except Exception as e:
        return jsonify({"sucesso": False, "mensagem": str(e)}), 500
