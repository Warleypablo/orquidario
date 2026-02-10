import json
import logging
import os

import pandas as pd

from config import SESSION_FILE, ARQUIVO_PRODUTOS, arquivo_saida

logger = logging.getLogger(__name__)


class OrderService:
    """Gerencia pedidos em memória com persistência automática em JSON."""

    def __init__(self, excel_manager):
        self.excel = excel_manager
        self.pedidos = {}        # cliente -> lista de itens
        self._auto_load()

    # ── Operações de pedido ──────────────────────────────────

    def adicionar_item(self, cliente, cod_prod, qtd):
        if not cliente or not cliente.strip():
            raise ValueError("Nome do cliente é obrigatório.")
        if not cod_prod or not cod_prod.strip():
            raise ValueError("Código do produto é obrigatório.")
        if qtd <= 0:
            raise ValueError("Quantidade deve ser maior que zero.")

        produtos = self.excel.carregar_produtos()
        if cod_prod not in produtos:
            raise ValueError(f"Produto '{cod_prod}' não encontrado.")

        prod = produtos[cod_prod]
        total_item = qtd * prod["valor"]

        item = {
            "cod_prod": cod_prod,
            "descricao": prod["descricao"],
            "valor_unit": prod["valor"],
            "qtd": qtd,
            "total": total_item
        }

        cliente = cliente.strip()
        if cliente not in self.pedidos:
            self.pedidos[cliente] = []
        self.pedidos[cliente].append(item)

        self._auto_save()
        logger.info("Item adicionado: %s x%d para %s", cod_prod, qtd, cliente)
        return item

    def remover_item(self, cliente, index):
        if cliente not in self.pedidos:
            raise ValueError(f"Nenhum pedido encontrado para '{cliente}'.")
        if index < 0 or index >= len(self.pedidos[cliente]):
            raise ValueError("Índice de item inválido.")

        item = self.pedidos[cliente].pop(index)
        if not self.pedidos[cliente]:
            del self.pedidos[cliente]

        self._auto_save()
        logger.info("Item removido: %s do pedido de %s", item["cod_prod"], cliente)
        return item

    def obter_pedido(self, cliente):
        itens = self.pedidos.get(cliente, [])
        total = sum(i["total"] for i in itens)
        return {"itens": itens, "total": total}

    def obter_resumo(self):
        resumo = []
        for cliente, itens in sorted(self.pedidos.items()):
            total = sum(i["total"] for i in itens)
            resumo.append({
                "cliente": cliente,
                "qtd_itens": len(itens),
                "total": total
            })
        return resumo

    def obter_clientes_com_pedido(self):
        return sorted(self.pedidos.keys())

    # ── Relatório ────────────────────────────────────────────

    def gerar_relatorio(self, data_live):
        if not self.pedidos:
            raise ValueError("Nenhum pedido registrado para gerar relatório.")

        caminho = arquivo_saida()
        clientes = self.excel.carregar_clientes()
        totais = {c: sum(i["total"] for i in itens) for c, itens in self.pedidos.items()}

        with pd.ExcelWriter(caminho, engine="openpyxl") as writer:
            # Aba Lista de Clientes
            data_cli = [
                {
                    "Nome do Cliente": c,
                    "Data da Live": data_live,
                    "Valor Total do Pedido": totais.get(c, 0)
                }
                for c in sorted(set(clientes) | set(self.pedidos.keys()))
            ]
            pd.DataFrame(data_cli).to_excel(writer, sheet_name="Lista de Clientes", index=False)

            # Aba Lista de Produtos
            try:
                pd.read_excel(ARQUIVO_PRODUTOS, sheet_name="Produtos").to_excel(
                    writer, sheet_name="Lista de Produtos da Live", index=False
                )
            except Exception as e:
                logger.warning("Não foi possível incluir lista de produtos: %s", e)

            # Aba Pedidos (todos)
            dados = []
            for cliente, itens in self.pedidos.items():
                for item in itens:
                    dados.append({
                        "Nome do Cliente": cliente,
                        "Código do Produto": item["cod_prod"],
                        "Descrição": item["descricao"],
                        "Valor Unitário": item["valor_unit"],
                        "Quantidade": item["qtd"],
                        "Valor Total": item["total"]
                    })
            pd.DataFrame(dados).to_excel(writer, sheet_name="Pedidos da Live", index=False)

            # Aba individual por cliente
            for cliente, itens in sorted(self.pedidos.items()):
                dados_cli = [
                    {
                        "Nome do Cliente": cliente,
                        "Código do Produto": i["cod_prod"],
                        "Descrição": i["descricao"],
                        "Valor Unitário": i["valor_unit"],
                        "Quantidade": i["qtd"],
                        "Valor Total do Pedido": i["total"]
                    }
                    for i in itens
                ]
                nome_sheet = cliente[:31].replace("/", "_").replace("\\", "_").replace("*", "")
                pd.DataFrame(dados_cli).to_excel(writer, sheet_name=nome_sheet, index=False)

        logger.info("Relatório gerado: %s", caminho)
        return caminho

    # ── Persistência JSON ────────────────────────────────────

    def _auto_save(self):
        try:
            with open(SESSION_FILE, "w", encoding="utf-8") as f:
                json.dump(self.pedidos, f, ensure_ascii=False, indent=2)
            logger.debug("Sessão salva em %s", SESSION_FILE)
        except Exception as e:
            logger.error("Erro ao salvar sessão: %s", e)

    def _auto_load(self):
        if not os.path.exists(SESSION_FILE):
            return
        try:
            with open(SESSION_FILE, "r", encoding="utf-8") as f:
                self.pedidos = json.load(f)
            logger.info("Sessão restaurada: %d clientes com pedidos", len(self.pedidos))
        except Exception as e:
            logger.warning("Não foi possível restaurar sessão: %s", e)
            self.pedidos = {}

    def limpar_sessao(self):
        self.pedidos = {}
        if os.path.exists(SESSION_FILE):
            os.remove(SESSION_FILE)
        logger.info("Sessão limpa.")
