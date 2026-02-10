import os
import shutil
import threading
import logging
from datetime import datetime

import pandas as pd
import openpyxl

from config import ARQUIVO_PRODUTOS, ARQUIVO_CLIENTES, BACKUP_DIR

logger = logging.getLogger(__name__)


class ExcelManager:
    """Camada de acesso aos arquivos Excel com backup automático e thread-safety."""

    def __init__(self):
        self._lock = threading.Lock()
        os.makedirs(BACKUP_DIR, exist_ok=True)
        self._inicializar_arquivo(
            ARQUIVO_PRODUTOS, "Produtos",
            ["Código do Produto", "Descrição do Produto", "Valor Unitário"]
        )
        self._inicializar_arquivo(
            ARQUIVO_CLIENTES, "Clientes",
            ["Nome do Cliente"]
        )

    # ── helpers ──────────────────────────────────────────────

    def _inicializar_arquivo(self, caminho, nome_sheet, colunas):
        if not os.path.exists(caminho):
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = nome_sheet
            ws.append(colunas)
            wb.save(caminho)
            logger.info("Arquivo criado: %s", caminho)

    def _fazer_backup(self, caminho):
        if not os.path.exists(caminho):
            return
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        nome = os.path.basename(caminho)
        destino = os.path.join(BACKUP_DIR, f"{ts}_{nome}")
        shutil.copy2(caminho, destino)
        logger.info("Backup criado: %s", destino)

    # ── Produtos ─────────────────────────────────────────────

    def carregar_produtos(self):
        with self._lock:
            try:
                df = pd.read_excel(ARQUIVO_PRODUTOS, sheet_name="Produtos")
                produtos = {}
                for _, row in df.iterrows():
                    cod = str(row["Código do Produto"]).strip()
                    if not cod:
                        continue
                    desc = str(row["Descrição do Produto"]).strip()
                    try:
                        valor = float(row["Valor Unitário"])
                    except (ValueError, TypeError):
                        logger.warning("Valor inválido para produto %s, ignorando.", cod)
                        continue
                    produtos[cod] = {"descricao": desc, "valor": valor}
                logger.info("Produtos carregados: %d itens", len(produtos))
                return produtos
            except FileNotFoundError:
                logger.error("Arquivo de produtos não encontrado: %s", ARQUIVO_PRODUTOS)
                return {}
            except Exception as e:
                logger.error("Erro ao carregar produtos: %s", e)
                return {}

    def adicionar_produto(self, cod, descricao, valor):
        with self._lock:
            self._fazer_backup(ARQUIVO_PRODUTOS)
            wb = openpyxl.load_workbook(ARQUIVO_PRODUTOS)
            ws = wb["Produtos"]
            # Verificar se já existe
            for row in ws.iter_rows(min_row=2, max_col=1):
                if row[0].value and str(row[0].value).strip() == cod:
                    wb.close()
                    raise ValueError(f"Produto com código '{cod}' já existe.")
            ultima = ws.max_row + 1
            ws.cell(row=ultima, column=1, value=cod.strip())
            ws.cell(row=ultima, column=2, value=descricao.strip())
            ws.cell(row=ultima, column=3, value=valor)
            wb.save(ARQUIVO_PRODUTOS)
            wb.close()
            logger.info("Produto adicionado: %s - %s", cod, descricao)

    def atualizar_produto(self, cod, nova_descricao, novo_valor):
        with self._lock:
            self._fazer_backup(ARQUIVO_PRODUTOS)
            wb = openpyxl.load_workbook(ARQUIVO_PRODUTOS)
            ws = wb["Produtos"]
            encontrado = False
            for row in ws.iter_rows(min_row=2):
                if row[0].value and str(row[0].value).strip() == cod:
                    row[1].value = nova_descricao.strip()
                    row[2].value = novo_valor
                    encontrado = True
                    break
            if not encontrado:
                wb.close()
                raise ValueError(f"Produto '{cod}' não encontrado.")
            wb.save(ARQUIVO_PRODUTOS)
            wb.close()
            logger.info("Produto atualizado: %s", cod)

    def remover_produto(self, cod):
        with self._lock:
            self._fazer_backup(ARQUIVO_PRODUTOS)
            wb = openpyxl.load_workbook(ARQUIVO_PRODUTOS)
            ws = wb["Produtos"]
            for row_idx, row in enumerate(ws.iter_rows(min_row=2), start=2):
                if row[0].value and str(row[0].value).strip() == cod:
                    ws.delete_rows(row_idx)
                    wb.save(ARQUIVO_PRODUTOS)
                    wb.close()
                    logger.info("Produto removido: %s", cod)
                    return
            wb.close()
            raise ValueError(f"Produto '{cod}' não encontrado.")

    # ── Clientes ─────────────────────────────────────────────

    def carregar_clientes(self):
        with self._lock:
            try:
                df = pd.read_excel(ARQUIVO_CLIENTES, sheet_name="Clientes")
                clientes = [
                    str(nome).strip()
                    for nome in df["Nome do Cliente"].dropna()
                    if str(nome).strip()
                ]
                logger.info("Clientes carregados: %d", len(clientes))
                return sorted(clientes)
            except FileNotFoundError:
                logger.error("Arquivo de clientes não encontrado: %s", ARQUIVO_CLIENTES)
                return []
            except Exception as e:
                logger.error("Erro ao carregar clientes: %s", e)
                return []

    def adicionar_cliente(self, nome):
        nome = nome.strip()
        with self._lock:
            # Verificar duplicata
            try:
                df = pd.read_excel(ARQUIVO_CLIENTES, sheet_name="Clientes")
                existentes = [str(n).strip().lower() for n in df["Nome do Cliente"].dropna()]
                if nome.lower() in existentes:
                    raise ValueError(f"Cliente '{nome}' já existe.")
            except FileNotFoundError:
                pass

            self._fazer_backup(ARQUIVO_CLIENTES)
            wb = openpyxl.load_workbook(ARQUIVO_CLIENTES)
            ws = wb["Clientes"]
            ultima = ws.max_row + 1
            ws.cell(row=ultima, column=1, value=nome)
            wb.save(ARQUIVO_CLIENTES)
            wb.close()
            logger.info("Cliente adicionado: %s", nome)

    def atualizar_cliente(self, nome_antigo, nome_novo):
        nome_novo = nome_novo.strip()
        with self._lock:
            self._fazer_backup(ARQUIVO_CLIENTES)
            wb = openpyxl.load_workbook(ARQUIVO_CLIENTES)
            ws = wb["Clientes"]
            encontrado = False
            for row in ws.iter_rows(min_row=2, max_col=1):
                if row[0].value and str(row[0].value).strip() == nome_antigo:
                    row[0].value = nome_novo
                    encontrado = True
                    break
            if not encontrado:
                wb.close()
                raise ValueError(f"Cliente '{nome_antigo}' não encontrado.")
            wb.save(ARQUIVO_CLIENTES)
            wb.close()
            logger.info("Cliente atualizado: %s -> %s", nome_antigo, nome_novo)

    def remover_cliente(self, nome):
        with self._lock:
            self._fazer_backup(ARQUIVO_CLIENTES)
            wb = openpyxl.load_workbook(ARQUIVO_CLIENTES)
            ws = wb["Clientes"]
            for row_idx, row in enumerate(ws.iter_rows(min_row=2, max_col=1), start=2):
                if row[0].value and str(row[0].value).strip() == nome:
                    ws.delete_rows(row_idx)
                    wb.save(ARQUIVO_CLIENTES)
                    wb.close()
                    logger.info("Cliente removido: %s", nome)
                    return
            wb.close()
            raise ValueError(f"Cliente '{nome}' não encontrado.")
