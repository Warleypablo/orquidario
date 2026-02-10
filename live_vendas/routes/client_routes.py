from flask import Blueprint, request, jsonify, current_app

client_bp = Blueprint("clients", __name__, url_prefix="/api/clientes")


@client_bp.route("", methods=["GET"])
def listar_clientes():
    excel = current_app.config["excel_manager"]
    clientes = excel.carregar_clientes()
    busca = request.args.get("busca", "").lower().strip()
    if busca:
        clientes = [c for c in clientes if busca in c.lower()]
    return jsonify({"clientes": clientes})


@client_bp.route("", methods=["POST"])
def cadastrar_cliente():
    excel = current_app.config["excel_manager"]
    data = request.get_json()
    if not data or not data.get("nome", "").strip():
        return jsonify({"sucesso": False, "mensagem": "Nome do cliente é obrigatório."}), 400

    nome = data["nome"].strip()
    try:
        excel.adicionar_cliente(nome)
        return jsonify({"sucesso": True, "mensagem": f"Cliente '{nome}' cadastrado com sucesso."})
    except ValueError as e:
        return jsonify({"sucesso": False, "mensagem": str(e)}), 409
    except Exception as e:
        return jsonify({"sucesso": False, "mensagem": f"Erro ao cadastrar cliente: {e}"}), 500


@client_bp.route("/<nome>", methods=["PUT"])
def editar_cliente(nome):
    excel = current_app.config["excel_manager"]
    data = request.get_json()
    if not data or not data.get("novo_nome", "").strip():
        return jsonify({"sucesso": False, "mensagem": "Novo nome é obrigatório."}), 400

    novo_nome = data["novo_nome"].strip()
    try:
        excel.atualizar_cliente(nome, novo_nome)
        # Atualizar pedidos em andamento
        order_svc = current_app.config["order_service"]
        if nome in order_svc.pedidos:
            order_svc.pedidos[novo_nome] = order_svc.pedidos.pop(nome)
            order_svc._auto_save()
        return jsonify({"sucesso": True, "mensagem": f"Cliente atualizado para '{novo_nome}'."})
    except ValueError as e:
        return jsonify({"sucesso": False, "mensagem": str(e)}), 404
    except Exception as e:
        return jsonify({"sucesso": False, "mensagem": f"Erro ao editar cliente: {e}"}), 500


@client_bp.route("/<nome>", methods=["DELETE"])
def remover_cliente(nome):
    excel = current_app.config["excel_manager"]
    try:
        excel.remover_cliente(nome)
        return jsonify({"sucesso": True, "mensagem": f"Cliente '{nome}' removido."})
    except ValueError as e:
        return jsonify({"sucesso": False, "mensagem": str(e)}), 404
    except Exception as e:
        return jsonify({"sucesso": False, "mensagem": f"Erro ao remover cliente: {e}"}), 500
