from flask import Blueprint, request, jsonify, current_app

product_bp = Blueprint("products", __name__, url_prefix="/api/produtos")


@product_bp.route("", methods=["GET"])
def listar_produtos():
    excel = current_app.config["excel_manager"]
    produtos = excel.carregar_produtos()
    busca = request.args.get("busca", "").lower().strip()
    if busca:
        produtos = {
            cod: info for cod, info in produtos.items()
            if busca in cod.lower() or busca in info["descricao"].lower()
        }
    resultado = [
        {"codigo": cod, "descricao": info["descricao"], "valor": info["valor"]}
        for cod, info in sorted(produtos.items())
    ]
    return jsonify({"produtos": resultado})


@product_bp.route("", methods=["POST"])
def cadastrar_produto():
    excel = current_app.config["excel_manager"]
    data = request.get_json()
    if not data:
        return jsonify({"sucesso": False, "mensagem": "Dados não fornecidos."}), 400

    cod = (data.get("codigo") or "").strip()
    desc = (data.get("descricao") or "").strip()
    try:
        valor = float(data.get("valor", 0))
    except (ValueError, TypeError):
        return jsonify({"sucesso": False, "mensagem": "Valor unitário inválido."}), 400

    if not cod:
        return jsonify({"sucesso": False, "mensagem": "Código do produto é obrigatório."}), 400
    if not desc:
        return jsonify({"sucesso": False, "mensagem": "Descrição do produto é obrigatória."}), 400
    if valor <= 0:
        return jsonify({"sucesso": False, "mensagem": "Valor deve ser maior que zero."}), 400

    try:
        excel.adicionar_produto(cod, desc, valor)
        return jsonify({"sucesso": True, "mensagem": f"Produto '{desc}' cadastrado com sucesso."})
    except ValueError as e:
        return jsonify({"sucesso": False, "mensagem": str(e)}), 409
    except Exception as e:
        return jsonify({"sucesso": False, "mensagem": f"Erro ao cadastrar produto: {e}"}), 500


@product_bp.route("/<cod>", methods=["PUT"])
def editar_produto(cod):
    excel = current_app.config["excel_manager"]
    data = request.get_json()
    if not data:
        return jsonify({"sucesso": False, "mensagem": "Dados não fornecidos."}), 400

    desc = (data.get("descricao") or "").strip()
    try:
        valor = float(data.get("valor", 0))
    except (ValueError, TypeError):
        return jsonify({"sucesso": False, "mensagem": "Valor unitário inválido."}), 400

    if not desc:
        return jsonify({"sucesso": False, "mensagem": "Descrição é obrigatória."}), 400
    if valor <= 0:
        return jsonify({"sucesso": False, "mensagem": "Valor deve ser maior que zero."}), 400

    try:
        excel.atualizar_produto(cod, desc, valor)
        return jsonify({"sucesso": True, "mensagem": f"Produto '{cod}' atualizado."})
    except ValueError as e:
        return jsonify({"sucesso": False, "mensagem": str(e)}), 404
    except Exception as e:
        return jsonify({"sucesso": False, "mensagem": f"Erro ao editar produto: {e}"}), 500


@product_bp.route("/<cod>", methods=["DELETE"])
def remover_produto(cod):
    excel = current_app.config["excel_manager"]
    try:
        excel.remover_produto(cod)
        return jsonify({"sucesso": True, "mensagem": f"Produto '{cod}' removido."})
    except ValueError as e:
        return jsonify({"sucesso": False, "mensagem": str(e)}), 404
    except Exception as e:
        return jsonify({"sucesso": False, "mensagem": f"Erro ao remover produto: {e}"}), 500
