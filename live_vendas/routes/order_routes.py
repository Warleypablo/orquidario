import os
from flask import Blueprint, request, jsonify, current_app, send_file

order_bp = Blueprint("orders", __name__, url_prefix="/api/pedidos")


@order_bp.route("/resumo", methods=["GET"])
def resumo_pedidos():
    order_svc = current_app.config["order_service"]
    return jsonify({"resumo": order_svc.obter_resumo()})


@order_bp.route("/<cliente>", methods=["GET"])
def obter_pedido(cliente):
    order_svc = current_app.config["order_service"]
    pedido = order_svc.obter_pedido(cliente)
    return jsonify(pedido)


@order_bp.route("/<cliente>/itens", methods=["POST"])
def adicionar_item(cliente):
    order_svc = current_app.config["order_service"]
    data = request.get_json()
    if not data:
        return jsonify({"sucesso": False, "mensagem": "Dados não fornecidos."}), 400

    cod_prod = (data.get("cod_prod") or "").strip()
    try:
        qtd = int(data.get("qtd", 1))
    except (ValueError, TypeError):
        return jsonify({"sucesso": False, "mensagem": "Quantidade inválida."}), 400

    try:
        item = order_svc.adicionar_item(cliente, cod_prod, qtd)
        pedido = order_svc.obter_pedido(cliente)
        return jsonify({
            "sucesso": True,
            "mensagem": f"Item adicionado ao pedido de '{cliente}'.",
            "item": item,
            "total_cliente": pedido["total"]
        })
    except ValueError as e:
        return jsonify({"sucesso": False, "mensagem": str(e)}), 400
    except Exception as e:
        return jsonify({"sucesso": False, "mensagem": f"Erro ao adicionar item: {e}"}), 500


@order_bp.route("/<cliente>/itens/<int:index>", methods=["DELETE"])
def remover_item(cliente, index):
    order_svc = current_app.config["order_service"]
    try:
        item = order_svc.remover_item(cliente, index)
        pedido = order_svc.obter_pedido(cliente)
        return jsonify({
            "sucesso": True,
            "mensagem": "Item removido.",
            "item_removido": item,
            "total_cliente": pedido["total"]
        })
    except ValueError as e:
        return jsonify({"sucesso": False, "mensagem": str(e)}), 400
    except Exception as e:
        return jsonify({"sucesso": False, "mensagem": f"Erro ao remover item: {e}"}), 500


@order_bp.route("/relatorio", methods=["POST"])
def gerar_relatorio():
    order_svc = current_app.config["order_service"]
    data = request.get_json()
    data_live = (data or {}).get("data_live", "")
    if not data_live:
        return jsonify({"sucesso": False, "mensagem": "Data da live é obrigatória."}), 400

    try:
        caminho = order_svc.gerar_relatorio(data_live)
        return jsonify({
            "sucesso": True,
            "mensagem": "Relatório gerado com sucesso!",
            "arquivo": os.path.basename(caminho)
        })
    except ValueError as e:
        return jsonify({"sucesso": False, "mensagem": str(e)}), 400
    except Exception as e:
        return jsonify({"sucesso": False, "mensagem": f"Erro ao gerar relatório: {e}"}), 500


@order_bp.route("/relatorio/download", methods=["GET"])
def download_relatorio():
    from config import arquivo_saida
    caminho = arquivo_saida()
    if not os.path.exists(caminho):
        return jsonify({"sucesso": False, "mensagem": "Relatório não encontrado."}), 404
    return send_file(caminho, as_attachment=True, download_name=os.path.basename(caminho))


@order_bp.route("/sessao", methods=["DELETE"])
def limpar_sessao():
    order_svc = current_app.config["order_service"]
    order_svc.limpar_sessao()
    return jsonify({"sucesso": True, "mensagem": "Sessão limpa com sucesso."})
