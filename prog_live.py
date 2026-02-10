# Controle de Pedidos - Live de Vendas
# Atualização: Editar Cliente, Editar Produto e Remover Item do Pedido

import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
import pandas as pd
import os
from datetime import datetime
import openpyxl

# Arquivos
ARQUIVO_PRODUTOS = "produtos_live.xlsx"
ARQUIVO_CLIENTES = "clientes_live.xlsx"
ARQUIVO_SAIDA    = f"pedidos_live_{datetime.now().strftime('%Y-%m-%d')}.xlsx"

# ==============================================
# Inicialização e leitura/salvamento
# ==============================================

def inicializar_arquivo_produtos():
    if not os.path.exists(ARQUIVO_PRODUTOS):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Produtos"
        ws.append(["Código do Produto", "Descrição do Produto", "Valor Unitário"])
        wb.save(ARQUIVO_PRODUTOS)

def inicializar_arquivo_clientes():
    if not os.path.exists(ARQUIVO_CLIENTES):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Clientes"
        ws.append(["Nome do Cliente"])
        wb.save(ARQUIVO_CLIENTES)

def carregar_produtos():
    inicializar_arquivo_produtos()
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
            except:
                continue
            produtos[cod] = (desc, valor)
        return produtos
    except:
        return {}

def carregar_clientes():
    inicializar_arquivo_clientes()
    try:
        df = pd.read_excel(ARQUIVO_CLIENTES, sheet_name="Clientes")
        return [str(nome).strip() for nome in df["Nome do Cliente"].dropna() if str(nome).strip()]
    except:
        return []

def atualizar_cliente_antigo(nome_antigo, nome_novo):
    wb = openpyxl.load_workbook(ARQUIVO_CLIENTES)
    ws = wb["Clientes"]
    for row in ws.iter_rows(min_row=2, max_col=1):
        if row[0].value and str(row[0].value).strip() == nome_antigo:
            row[0].value = nome_novo.strip()
            break
    wb.save(ARQUIVO_CLIENTES)

def adicionar_cliente_novo(nome):
    wb = openpyxl.load_workbook(ARQUIVO_CLIENTES)
    ws = wb["Clientes"]
    ultima_linha = ws.max_row + 1 if ws.max_row > 1 else 2
    ws.cell(row=ultima_linha, column=1).value = nome.strip()
    wb.save(ARQUIVO_CLIENTES)

def atualizar_produto(cod, novo_desc, novo_valor):
    wb = openpyxl.load_workbook(ARQUIVO_PRODUTOS)
    ws = wb["Produtos"]
    for row in ws.iter_rows(min_row=2):
        if str(row[0].value).strip() == cod:
            row[1].value = novo_desc.strip()
            row[2].value = novo_valor
            break
    wb.save(ARQUIVO_PRODUTOS)

def adicionar_produto_novo(cod, desc, valor):
    wb = openpyxl.load_workbook(ARQUIVO_PRODUTOS)
    ws = wb["Produtos"]
    ultima_linha = ws.max_row + 1 if ws.max_row > 1 else 2
    ws.cell(row=ultima_linha, column=1).value = cod.strip()
    ws.cell(row=ultima_linha, column=2).value = desc.strip()
    ws.cell(row=ultima_linha, column=3).value = valor
    wb.save(ARQUIVO_PRODUTOS)

# ==============================================
# Interface
# ==============================================

def main():
    produtos = carregar_produtos()
    clientes = carregar_clientes()
    pedidos = {}           # cliente → lista de itens
    totais_clientes = {}   # cliente → total

    data_live = datetime.now().strftime("%d/%m/%Y")

    root = tk.Tk()
    root.title("Controle de Pedidos - Live de Vendas")
    root.geometry("900x750")

    notebook = ttk.Notebook(root)
    notebook.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

    # Aba Início
    frame_inicio = ttk.Frame(notebook)
    notebook.add(frame_inicio, text="Início")

    tk.Label(frame_inicio, text="Data da Live:", font=("Arial", 11)).pack(pady=5)
    entry_data = tk.Entry(frame_inicio, width=15)
    entry_data.insert(0, data_live)
    entry_data.pack()

    tk.Label(frame_inicio, text="\nEdite os cadastros principais diretamente no Excel:", font=("Arial", 10, "bold")).pack(pady=10)
    tk.Label(frame_inicio, text=f"→ Produtos: {ARQUIVO_PRODUTOS}", fg="blue").pack()
    tk.Label(frame_inicio, text=f"→ Clientes:  {ARQUIVO_CLIENTES}", fg="blue").pack()

    btn_atualizar = tk.Button(frame_inicio, text="Atualizar listas do Excel", command=lambda: atualizar_tudo())
    btn_atualizar.pack(pady=15)

    # Aba Pedidos
    frame_pedidos = ttk.Frame(notebook)
    notebook.add(frame_pedidos, text="Registrar Pedidos")

    # Cliente
    tk.Label(frame_pedidos, text="Buscar / Selecionar Cliente:", font=("Arial", 11)).grid(row=0, column=0, padx=10, pady=8, sticky="e")
    entry_busca_cliente = tk.Entry(frame_pedidos, width=40)
    entry_busca_cliente.grid(row=0, column=1, padx=10, pady=8, sticky="w")

    combo_cliente = ttk.Combobox(frame_pedidos, width=50)
    combo_cliente.grid(row=1, column=1, padx=10, pady=2, sticky="w")

    frame_botoes_cliente = tk.Frame(frame_pedidos)
    frame_botoes_cliente.grid(row=1, column=2, padx=10, pady=2)
    tk.Button(frame_botoes_cliente, text="Novo", width=8, command=lambda: cadastrar_novo_cliente()).pack(side=tk.LEFT, padx=2)
    tk.Button(frame_botoes_cliente, text="Editar", width=8, command=lambda: editar_cliente()).pack(side=tk.LEFT, padx=2)

    # Produto
    tk.Label(frame_pedidos, text="Buscar / Selecionar Produto:", font=("Arial", 11)).grid(row=2, column=0, padx=10, pady=8, sticky="e")
    entry_busca_produto = tk.Entry(frame_pedidos, width=40)
    entry_busca_produto.grid(row=2, column=1, padx=10, pady=8, sticky="w")

    combo_produto = ttk.Combobox(frame_pedidos, width=50)
    combo_produto.grid(row=3, column=1, padx=10, pady=2, sticky="w")

    frame_botoes_produto = tk.Frame(frame_pedidos)
    frame_botoes_produto.grid(row=3, column=2, padx=10, pady=2)
    tk.Button(frame_botoes_produto, text="Novo", width=8, command=lambda: cadastrar_novo_produto()).pack(side=tk.LEFT, padx=2)
    tk.Button(frame_botoes_produto, text="Editar", width=8, command=lambda: editar_produto()).pack(side=tk.LEFT, padx=2)

    # Quantidade
    tk.Label(frame_pedidos, text="Quantidade:", font=("Arial", 11)).grid(row=4, column=0, padx=10, pady=8, sticky="e")
    entry_qtd = tk.Entry(frame_pedidos, width=10)
    entry_qtd.insert(0, "1")
    entry_qtd.grid(row=4, column=1, padx=10, pady=8, sticky="w")

    # Tabela de itens
    tree_itens = ttk.Treeview(frame_pedidos, columns=("Cód", "Descrição", "Unit R$", "Qtd", "Total R$"), show="headings", height=10, selectmode="browse")
    tree_itens.heading("Cód", text="Cód")
    tree_itens.heading("Descrição", text="Descrição")
    tree_itens.heading("Unit R$", text="Unit R$")
    tree_itens.heading("Qtd", text="Qtd")
    tree_itens.heading("Total R$", text="Total R$")
    tree_itens.column("Cód", width=60)
    tree_itens.column("Unit R$", width=80)
    tree_itens.column("Qtd", width=60)
    tree_itens.column("Total R$", width=90)
    tree_itens.grid(row=6, column=0, columnspan=3, padx=10, pady=10, sticky="nsew")

    label_total = tk.Label(frame_pedidos, text="Total deste cliente: R$ 0,00", font=("Arial", 12, "bold"))
    label_total.grid(row=7, column=0, columnspan=3, pady=5)

    tk.Button(frame_pedidos, text="Remover Item Selecionado", command=lambda: remover_item_selecionado(tree_itens)).grid(row=8, column=0, columnspan=3, pady=10)

    pedido_atual_cliente = None
    itens_atual = []

    def atualizar_combos():
        combo_cliente['values'] = sorted(clientes)
        combo_produto['values'] = [f"{cod} - {desc}" for cod, (desc, _) in sorted(produtos.items())]

    def filtrar_clientes(event=None):
        busca = entry_busca_cliente.get().lower().strip()
        combo_cliente['values'] = [c for c in sorted(clientes) if busca in c.lower()] if busca else sorted(clientes)
        combo_cliente.event_generate("<Down>")

    def filtrar_produtos(event=None):
        busca = entry_busca_produto.get().lower().strip()
        if busca:
            combo_produto['values'] = [f"{cod} - {desc}" for cod, (desc, _) in produtos.items() if busca in cod.lower() or busca in desc.lower()]
        else:
            combo_produto['values'] = [f"{cod} - {desc}" for cod, (desc, _) in sorted(produtos.items())]
        combo_produto.event_generate("<Down>")

    entry_busca_cliente.bind("<KeyRelease>", filtrar_clientes)
    entry_busca_produto.bind("<KeyRelease>", filtrar_produtos)

    def cadastrar_novo_cliente():
        nome = simpledialog.askstring("Novo Cliente", "Nome do cliente:")
        if nome and (nome := nome.strip()):
            if nome not in clientes:
                adicionar_cliente_novo(nome)
                clientes.append(nome)
                atualizar_combos()
                combo_cliente.set(nome)
                messagebox.showinfo("Sucesso", f"Cliente '{nome}' adicionado!")
            else:
                messagebox.showinfo("Aviso", "Cliente já existe.")
        atualizar_combos()

    def editar_cliente():
        cliente_atual = combo_cliente.get().strip()
        if not cliente_atual:
            messagebox.showwarning("Atenção", "Selecione um cliente para editar.")
            return

        novo_nome = simpledialog.askstring("Editar Cliente", "Novo nome:", initialvalue=cliente_atual)
        if novo_nome and (novo_nome := novo_nome.strip()) and novo_nome != cliente_atual:
            if novo_nome in clientes:
                messagebox.showerror("Erro", "Este nome já existe.")
                return

            # Atualiza no arquivo
            atualizar_cliente_antigo(cliente_atual, novo_nome)

            # Atualiza na memória
            idx = clientes.index(cliente_atual)
            clientes[idx] = novo_nome

            # Atualiza chaves nos pedidos (se existirem)
            if cliente_atual in pedidos:
                pedidos[novo_nome] = pedidos.pop(cliente_atual)
            if cliente_atual in totais_clientes:
                totais_clientes[novo_nome] = totais_clientes.pop(cliente_atual)

            atualizar_combos()
            combo_cliente.set(novo_nome)
            messagebox.showinfo("Sucesso", "Cliente atualizado com sucesso!")

    def cadastrar_novo_produto():
        janela = tk.Toplevel(root)
        janela.title("Novo Produto")
        janela.geometry("400x280")

        tk.Label(janela, text="Código:").pack(pady=5)
        entry_cod = tk.Entry(janela, width=30)
        entry_cod.pack()

        tk.Label(janela, text="Descrição:").pack(pady=5)
        entry_desc = tk.Entry(janela, width=30)
        entry_desc.pack()

        tk.Label(janela, text="Valor Unitário (R$):").pack(pady=5)
        entry_valor = tk.Entry(janela, width=30)
        entry_valor.pack()

        def salvar():
            cod = entry_cod.get().strip()
            desc = entry_desc.get().strip()
            try:
                valor = float(entry_valor.get().strip())
            except:
                messagebox.showerror("Erro", "Valor inválido!")
                return

            if not cod or not desc or valor <= 0:
                messagebox.showerror("Erro", "Preencha todos os campos corretamente!")
                return

            if cod in produtos:
                messagebox.showwarning("Aviso", "Código já existe! Será atualizado.")
            
            produtos[cod] = (desc, valor)
            adicionar_produto_novo(cod, desc, valor)
            atualizar_combos()
            combo_produto.set(f"{cod} - {desc}")
            messagebox.showinfo("Sucesso", f"Produto '{desc}' adicionado!")
            janela.destroy()

        tk.Button(janela, text="Salvar Produto", command=salvar).pack(pady=20)

    def editar_produto():
        prod_str = combo_produto.get().strip()
        if not prod_str:
            messagebox.showwarning("Atenção", "Selecione um produto para editar.")
            return

        cod = prod_str.split(" - ")[0]
        if cod not in produtos:
            messagebox.showerror("Erro", "Produto não encontrado.")
            return

        desc_atual, valor_atual = produtos[cod]

        janela = tk.Toplevel(root)
        janela.title("Editar Produto")
        janela.geometry("400x280")

        tk.Label(janela, text=f"Código: {cod} (não editável)").pack(pady=5)

        tk.Label(janela, text="Descrição:").pack(pady=5)
        entry_desc = tk.Entry(janela, width=30)
        entry_desc.insert(0, desc_atual)
        entry_desc.pack()

        tk.Label(janela, text="Valor Unitário (R$):").pack(pady=5)
        entry_valor = tk.Entry(janela, width=30)
        entry_valor.insert(0, str(valor_atual))
        entry_valor.pack()

        def salvar():
            try:
                novo_valor = float(entry_valor.get().strip())
            except:
                messagebox.showerror("Erro", "Valor inválido!")
                return

            novo_desc = entry_desc.get().strip()
            if not novo_desc or novo_valor <= 0:
                messagebox.showerror("Erro", "Preencha corretamente!")
                return

            produtos[cod] = (novo_desc, novo_valor)
            atualizar_produto(cod, novo_desc, novo_valor)
            atualizar_combos()
            combo_produto.set(f"{cod} - {novo_desc}")
            messagebox.showinfo("Sucesso", "Produto atualizado!")
            janela.destroy()

        tk.Button(janela, text="Salvar Alterações", command=salvar).pack(pady=20)

    def remover_item_selecionado(tree):
        selecionado = tree.selection()
        if not selecionado:
            messagebox.showwarning("Atenção", "Selecione um item na tabela para remover.")
            return

        index = tree.index(selecionado[0])
        item = itens_atual[index]

        # Remove da tabela
        tree.delete(selecionado)

        # Remove da lista e recalcula total
        itens_atual.pop(index)
        cliente = combo_cliente.get().strip()
        if cliente in pedidos:
            pedidos[cliente] = itens_atual[:]
            totais_clientes[cliente] = sum(i['total'] for i in itens_atual)

        atualizar_total()

    def mostrar_pedido_cliente(*args):
        nonlocal itens_atual, pedido_atual_cliente
        cliente = combo_cliente.get().strip()
        if not cliente:
            return

        pedido_atual_cliente = cliente
        for item in tree_itens.get_children():
            tree_itens.delete(item)
        itens_atual.clear()

        if cliente in pedidos:
            for item in pedidos[cliente]:
                tree_itens.insert("", "end", values=(
                    item['cod_prod'], item['desc'], f"{item['valor_unit']:.2f}", item['qtd'], f"{item['total']:.2f}"
                ))
                itens_atual.append(item)

        atualizar_total()

    combo_cliente.bind("<<ComboboxSelected>>", mostrar_pedido_cliente)

    def adicionar_item():
        nonlocal itens_atual
        cliente = combo_cliente.get().strip()
        if not cliente:
            messagebox.showwarning("Atenção", "Selecione ou cadastre um cliente!")
            return

        prod_str = combo_produto.get().strip()
        if not prod_str:
            messagebox.showwarning("Atenção", "Selecione ou cadastre um produto!")
            return

        cod = prod_str.split(" - ")[0]
        if cod not in produtos:
            messagebox.showerror("Erro", "Produto não encontrado!")
            return

        try:
            qtd_str = entry_qtd.get().strip()
            qtd = int(qtd_str) if qtd_str else 1
            if qtd <= 0:
                raise ValueError
        except:
            messagebox.showerror("Erro", "Quantidade inválida!")
            return

        desc, valor_unit = produtos[cod]
        total_item = qtd * valor_unit

        item = {'cod_prod': cod, 'desc': desc, 'valor_unit': valor_unit, 'qtd': qtd, 'total': total_item}
        itens_atual.append(item)
        tree_itens.insert("", "end", values=(cod, desc, f"{valor_unit:.2f}", qtd, f"{total_item:.2f}"))

        if cliente not in pedidos:
            pedidos[cliente] = []
            totais_clientes[cliente] = 0.0
        pedidos[cliente].append(item)
        totais_clientes[cliente] += total_item

        entry_qtd.delete(0, tk.END)
        entry_qtd.insert(0, "1")
        atualizar_total()

    def atualizar_total():
        total = sum(i['total'] for i in itens_atual)
        label_total.config(text=f"Total deste cliente: R$ {total:.2f}")

    tk.Button(frame_pedidos, text="Adicionar Item ao Pedido", font=("Arial", 11), command=adicionar_item).grid(row=5, column=0, columnspan=3, pady=15)

    # Relatório final (inalterado)
    def gerar_relatorio():
        if not pedidos:
            messagebox.showwarning("Atenção", "Nenhum pedido registrado.")
            return

        with pd.ExcelWriter(ARQUIVO_SAIDA, engine='openpyxl') as writer:
            data_cli = [{"Nome do Cliente": c, "Data da Live": data_live, "Valor Total do Pedido": totais_clientes.get(c, 0)}
                        for c in sorted(clientes)]
            pd.DataFrame(data_cli).to_excel(writer, "Lista de Clientes", index=False)

            pd.read_excel(ARQUIVO_PRODUTOS, sheet_name="Produtos").to_excel(writer, "Lista de Produtos da Live", index=False)

            dados = []
            for cliente, itens in pedidos.items():
                for item in itens:
                    dados.append({
                        "Nome do Cliente": cliente,
                        "Código do Produto": item['cod_prod'],
                        "Descrição": item['desc'],
                        "Valor Unitário": item['valor_unit'],
                        "Quantidade": item['qtd'],
                        "Valor Total": item['total']
                    })
            pd.DataFrame(dados).to_excel(writer, "Pedidos da Live", index=False)

            for cliente, itens in pedidos.items():
                dados_cli = [{
                    "Nome do Cliente": cliente,
                    "Código do Produto": i['cod_prod'],
                    "Descrição": i['desc'],
                    "Valor Unitário": i['valor_unit'],
                    "Quantidade": i['qtd'],
                    "Valor Total do Pedido": i['total']
                } for i in itens]
                nome_sheet = cliente[:31].replace('/', '_').replace('\\', '_').replace('*', '')
                pd.DataFrame(dados_cli).to_excel(writer, nome_sheet, index=False)

        messagebox.showinfo("Sucesso", f"Relatório gerado:\n{ARQUIVO_SAIDA}")
        root.destroy()

    tk.Button(root, text="Gerar Relatório Final e Encerrar", font=("Arial", 12, "bold"), command=gerar_relatorio).pack(pady=20)

    def atualizar_tudo():
        nonlocal produtos, clientes
        produtos = carregar_produtos()
        clientes = carregar_clientes()
        atualizar_combos()
        messagebox.showinfo("Atualizado", "Listas recarregadas do Excel.")

    atualizar_combos()

    root.mainloop()

if __name__ == "__main__":
    main()