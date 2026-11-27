import tkinter as tk
from tkinter import ttk, messagebox

pedidos = []
pedidos_por_codigo = {}
clientes = []
clientes_por_codigo = {}
produtos = []
produtos_por_codigo = {}
fila_preparo = []
pilha_acoes = []
raiz_arvore = None
itens_pedido_atual = []


# --- PILHA (LIFO) ---

def empilhar(acao):
    pilha_acoes.append(acao)

def desempilhar():
    if len(pilha_acoes) == 0:
        return None
    return pilha_acoes.pop()

def ver_topo():
    if len(pilha_acoes) == 0:
        return None
    return pilha_acoes[-1]


# --- FILA (FIFO) ---

def enfileirar(pedido):
    fila_preparo.append(pedido)

def desenfileirar():
    if len(fila_preparo) == 0:
        return None
    return fila_preparo.pop(0)

def ver_proximo():
    if len(fila_preparo) == 0:
        return None
    return fila_preparo[0]


# --- ARVORE BINARIA DE BUSCA ---

class No:
    def __init__(self, codigo, pedido):
        self.codigo = codigo
        self.pedido = pedido
        self.esquerda = None
        self.direita = None

def inserir_arvore(no, codigo, pedido):
    if no is None:
        return No(codigo, pedido)
    if codigo < no.codigo:
        no.esquerda = inserir_arvore(no.esquerda, codigo, pedido)
    elif codigo > no.codigo:
        no.direita = inserir_arvore(no.direita, codigo, pedido)
    return no

def buscar_arvore(raiz, codigo):
    atual = raiz
    caminho = []

    while atual is not None:
        caminho.append(str(atual.codigo))
        if codigo == atual.codigo:
            return atual.pedido, caminho
        elif codigo < atual.codigo:
            caminho.append("esquerda")
            atual = atual.esquerda
        else:
            caminho.append("direita")
            atual = atual.direita

    caminho.append("não encontrado")
    return None, caminho

def listar_em_ordem(no, resultado):
    if no is not None:
        listar_em_ordem(no.esquerda, resultado)
        resultado.append(no.pedido)
        listar_em_ordem(no.direita, resultado)


# --- OPERACOES DO SISTEMA ---

def gerar_proximo_codigo(dicionario):
    return max(dicionario, default=0) + 1

def validar_codigo(texto):
    try:
        codigo = int(texto)
        if codigo <= 0:
            raise ValueError
        return codigo
    except ValueError:
        messagebox.showerror("Erro", "O código deve ser um número inteiro maior que zero.")
        return None

def salvar_cliente(codigo, nome, telefone):
    cliente = {
        "codigo": codigo,
        "nome": nome,
        "telefone": telefone if telefone != "" else "-"
    }
    clientes.append(cliente)
    clientes_por_codigo[codigo] = cliente

def cadastrar_cliente():
    nome = campo_nome_cliente.get().strip()
    telefone = campo_tel_cliente.get().strip()

    if nome == "":
        messagebox.showwarning("Aviso", "Preencha o nome do cliente.")
        return

    codigo = gerar_proximo_codigo(clientes_por_codigo)
    salvar_cliente(codigo, nome, telefone)

    campo_nome_cliente.delete(0, tk.END)
    campo_tel_cliente.delete(0, tk.END)

    atualizar_telas()
    messagebox.showinfo("Sucesso", f"Cliente #{codigo} ({nome}) cadastrado!")

def salvar_produto(codigo, nome, preco):
    produto = {
        "codigo": codigo,
        "nome": nome,
        "preco": preco
    }
    produtos.append(produto)
    produtos_por_codigo[codigo] = produto

def cadastrar_produto():
    nome = campo_nome_produto.get().strip()
    texto_preco = campo_preco_produto.get().strip().replace(",", ".")

    if nome == "" or texto_preco == "":
        messagebox.showwarning("Aviso", "Preencha nome e preço do produto.")
        return

    try:
        preco = float(texto_preco)
        if preco <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Erro", "O preço deve ser um número maior que zero.")
        return

    codigo = gerar_proximo_codigo(produtos_por_codigo)
    salvar_produto(codigo, nome, preco)

    campo_nome_produto.delete(0, tk.END)
    campo_preco_produto.delete(0, tk.END)

    atualizar_telas()
    messagebox.showinfo("Sucesso", f"Produto #{codigo} ({nome}) cadastrado!")

def buscar_produto_por_nome(nome):
    for prod in produtos:
        if prod["nome"] == nome:
            return prod
    return None

def criar_item_pedido(nome_produto, quantidade=1):
    produto = buscar_produto_por_nome(nome_produto)
    preco = produto["preco"] if produto is not None else 0.0
    return {
        "nome": nome_produto,
        "quantidade": quantidade,
        "preco": preco
    }

def formatar_itens(itens):
    partes = []
    for item in itens:
        if item["quantidade"] > 1:
            partes.append(f"{item['quantidade']}x {item['nome']}")
        else:
            partes.append(item["nome"])
    return ", ".join(partes)

def calcular_total(itens):
    return sum(item["preco"] * item["quantidade"] for item in itens)

def formatar_pedido_linha(pedido):
    return (
        f"#{pedido['codigo']} | {pedido['cliente']} - "
        f"{pedido['lanche']} (R$ {pedido['total']:.2f}) [{pedido['status']}]"
    )

def salvar_pedido(codigo, cliente, itens):
    global raiz_arvore

    resumo = formatar_itens(itens)
    total = calcular_total(itens)
    pedido = {
        "codigo": codigo,
        "cliente": cliente,
        "itens": itens,
        "lanche": resumo,
        "total": total,
        "status": "Na fila"
    }

    pedidos.append(pedido)
    pedidos_por_codigo[codigo] = pedido
    enfileirar(pedido)
    raiz_arvore = inserir_arvore(raiz_arvore, codigo, pedido)
    empilhar({
        "tipo": "Cadastro",
        "codigo": codigo,
        "descricao": f"Cadastrou pedido #{codigo} ({cliente} - {resumo})"
    })

def ler_quantidade_item():
    texto_qtd = campo_qtd_item.get().strip()
    try:
        quantidade = int(texto_qtd)
        if quantidade <= 0:
            raise ValueError
        return quantidade
    except ValueError:
        messagebox.showerror("Erro", "A quantidade deve ser um número inteiro maior que zero.")
        return None

def adicionar_item_na_lista(nome_produto, quantidade):
    for item in itens_pedido_atual:
        if item["nome"] == nome_produto:
            item["quantidade"] += quantidade
            return
    itens_pedido_atual.append(criar_item_pedido(nome_produto, quantidade))

def resetar_campo_qtd():
    campo_qtd_item.delete(0, tk.END)
    campo_qtd_item.insert(0, "1")

def atualizar_itens_pedido():
    lista_itens_pedido.delete(0, tk.END)
    for item in itens_pedido_atual:
        subtotal = item["preco"] * item["quantidade"]
        lista_itens_pedido.insert(
            tk.END,
            f"{item['quantidade']}x {item['nome']} - R$ {subtotal:.2f}"
        )
    total = calcular_total(itens_pedido_atual)
    label_total_pedido.config(text=f"Total do pedido: R$ {total:.2f}")

def adicionar_item_pedido():
    nome_produto = campo_lanche.get().strip()
    if nome_produto == "":
        messagebox.showwarning("Aviso", "Selecione um produto para adicionar.")
        return

    quantidade = ler_quantidade_item()
    if quantidade is None:
        return

    adicionar_item_na_lista(nome_produto, quantidade)
    campo_lanche.set("")
    resetar_campo_qtd()
    atualizar_itens_pedido()

def remover_item_pedido():
    selecao = lista_itens_pedido.curselection()
    if not selecao:
        messagebox.showwarning("Aviso", "Selecione um item do pedido para remover.")
        return

    itens_pedido_atual.pop(selecao[0])
    atualizar_itens_pedido()

def cadastrar():
    cliente = campo_cliente.get().strip()
    if cliente == "":
        messagebox.showwarning("Aviso", "Selecione um cliente.")
        return

    lanche_selecionado = campo_lanche.get().strip()
    if lanche_selecionado != "":
        quantidade = ler_quantidade_item()
        if quantidade is None:
            return
        adicionar_item_na_lista(lanche_selecionado, quantidade)

    if len(itens_pedido_atual) == 0:
        messagebox.showwarning("Aviso", "Adicione pelo menos um produto ao pedido.")
        return

    codigo = gerar_proximo_codigo(pedidos_por_codigo)
    itens = [item.copy() for item in itens_pedido_atual]
    salvar_pedido(codigo, cliente, itens)

    itens_pedido_atual.clear()
    campo_cliente.set("")
    campo_lanche.set("")
    resetar_campo_qtd()

    atualizar_telas()
    messagebox.showinfo("Sucesso", f"Pedido #{codigo} cadastrado!")

def carregar_exemplos():
    exemplos_clientes = [
        (1, "Ana", "11 99999-1111"),
        (2, "Carlos", "11 99999-2222"),
        (3, "Mariana", "11 99999-3333"),
        (4, "João", "11 99999-4444"),
        (5, "Lucas", "11 99999-5555")
    ]
    exemplos_produtos = [
        (1, "X-Burger", 18.00),
        (2, "X-Bacon", 22.00),
        (3, "X-Salada", 20.00),
        (4, "Batata Frita", 12.00),
        (5, "Refrigerante", 7.00)
    ]
    exemplos_pedidos = [
        (50, "Ana", [("X-Burger", 1), ("Refrigerante", 1)]),
        (30, "Carlos", [("X-Bacon", 2)]),
        (70, "Mariana", [("X-Salada", 1), ("Batata Frita", 1)]),
        (20, "João", [("Batata Frita", 1)]),
        (60, "Lucas", [("Refrigerante", 2)])
    ]

    novos = 0
    for codigo, nome, telefone in exemplos_clientes:
        if codigo not in clientes_por_codigo:
            salvar_cliente(codigo, nome, telefone)
            novos += 1

    for codigo, nome, preco in exemplos_produtos:
        if codigo not in produtos_por_codigo:
            salvar_produto(codigo, nome, preco)
            novos += 1

    for codigo, cliente, itens_exemplo in exemplos_pedidos:
        if codigo not in pedidos_por_codigo:
            itens = [criar_item_pedido(nome, qtd) for nome, qtd in itens_exemplo]
            salvar_pedido(codigo, cliente, itens)
            novos += 1

    atualizar_telas()
    if novos == 0:
        messagebox.showinfo("Aviso", "Os exemplos já foram carregados.")

def buscar_na_lista():
    termo = campo_filtro.get().strip().lower()
    lista_pedidos_box.delete(0, tk.END)

    achou = False
    for p in pedidos:
        if termo == "" or termo in p["cliente"].lower():
            lista_pedidos_box.insert(tk.END, formatar_pedido_linha(p))
            achou = True

    if not achou:
        messagebox.showinfo("Busca", "Nenhum pedido encontrado para esse cliente.")

def mostrar_todos():
    campo_filtro.delete(0, tk.END)
    atualizar_telas()

def consultar_proximo_fila():
    proximo = ver_proximo()
    if proximo is None:
        messagebox.showinfo("Fila vazia", "Não há pedidos na fila.")
        return
    label_fila.config(text=f"Próximo: #{proximo['codigo']} - {proximo['cliente']} ({proximo['lanche']})")

def preparar_proximo():
    pedido = desenfileirar()
    if pedido is None:
        messagebox.showwarning("Fila vazia", "Não existe pedido na fila para preparar.")
        return

    pedido["status"] = "Pronto"
    empilhar({
        "tipo": "Preparo",
        "codigo": pedido["codigo"],
        "descricao": f"Preparou pedido #{pedido['codigo']} ({pedido['cliente']})"
    })

    label_fila.config(text=f"Pedido #{pedido['codigo']} preparado e retirado da fila.")
    atualizar_telas()

def consultar_topo_pilha():
    topo = ver_topo()
    if topo is None:
        messagebox.showinfo("Pilha vazia", "Não há ações na pilha.")
        return
    label_pilha.config(text="Topo da pilha: " + topo["descricao"])

def desfazer_ultima_acao():
    acao = desempilhar()
    if acao is None:
        messagebox.showwarning("Pilha vazia", "Não há ações para desfazer.")
        return

    pedido = pedidos_por_codigo[acao["codigo"]]

    if acao["tipo"] == "Preparo":
        pedido["status"] = "Na fila"
        enfileirar(pedido)
        label_pilha.config(text=f"Desfeito: pedido #{pedido['codigo']} voltou para a fila.")
    elif acao["tipo"] == "Cadastro":
        pedido["status"] = "Cancelado"
        if pedido in fila_preparo:
            fila_preparo.remove(pedido)
        label_pilha.config(text=f"Desfeito: pedido #{pedido['codigo']} foi cancelado.")

    atualizar_telas()

def pesquisar_arvore():
    texto_codigo = campo_busca_arvore.get().strip()
    if texto_codigo == "":
        messagebox.showwarning("Aviso", "Digite um código para buscar.")
        return

    codigo = validar_codigo(texto_codigo)
    if codigo is None:
        return

    if raiz_arvore is None:
        messagebox.showinfo("Árvore vazia", "Cadastre algum pedido primeiro.")
        return

    pedido, caminho = buscar_arvore(raiz_arvore, codigo)
    label_caminho.config(text="Caminho: " + " -> ".join(caminho))

    if pedido is None:
        label_resultado_arvore.config(text=f"Pedido #{codigo} não encontrado.")
    else:
        label_resultado_arvore.config(text="Encontrado: " + formatar_pedido_linha(pedido))

def atualizar_telas():
    label_cod_pedido.config(text=f"Próximo código automático: #{gerar_proximo_codigo(pedidos_por_codigo)}")
    atualizar_itens_pedido()

    lista_pedidos_box.delete(0, tk.END)
    for p in pedidos:
        lista_pedidos_box.insert(tk.END, formatar_pedido_linha(p))

    lista_clientes_box.delete(0, tk.END)
    for c in clientes:
        lista_clientes_box.insert(tk.END, f"#{c['codigo']} | {c['nome']} - Tel: {c['telefone']}")
    label_cod_cliente.config(text=f"Próximo código automático: #{gerar_proximo_codigo(clientes_por_codigo)}")

    lista_produtos_box.delete(0, tk.END)
    for prod in produtos:
        lista_produtos_box.insert(tk.END, f"#{prod['codigo']} | {prod['nome']} - R$ {prod['preco']:.2f}")
    label_cod_produto.config(text=f"Próximo código automático: #{gerar_proximo_codigo(produtos_por_codigo)}")

    campo_cliente["values"] = [c["nome"] for c in clientes]
    campo_lanche["values"] = [prod["nome"] for prod in produtos]

    lista_fila_box.delete(0, tk.END)
    for i, p in enumerate(fila_preparo, start=1):
        lista_fila_box.insert(tk.END, f"{i}º - #{p['codigo']} | {p['cliente']} ({p['lanche']})")

    lista_pilha_box.delete(0, tk.END)
    for i, acao in enumerate(reversed(pilha_acoes)):
        prefixo = "[TOPO] " if i == 0 else f"{i + 1}º - "
        lista_pilha_box.insert(tk.END, prefixo + acao["descricao"])

    lista_arvore_box.delete(0, tk.END)
    ordenados = []
    listar_em_ordem(raiz_arvore, ordenados)
    for p in ordenados:
        lista_arvore_box.insert(tk.END, formatar_pedido_linha(p))


# --- INTERFACE GRAFICA ---

janela = tk.Tk()
janela.title("Sistema de Pedidos - Lanchonete")
janela.geometry("760x620")

abas = ttk.Notebook(janela)
abas.pack(fill="both", expand=True, padx=8, pady=8)

aba_clientes = tk.Frame(abas)
aba_produtos = tk.Frame(abas)
aba_pedidos = tk.Frame(abas)
aba_fila_pilha = tk.Frame(abas)
aba_arvore = tk.Frame(abas)

abas.add(aba_clientes, text="Clientes")
abas.add(aba_produtos, text="Produtos")
abas.add(aba_pedidos, text="Pedidos (Lista/Dict)")
abas.add(aba_fila_pilha, text="Fila (FIFO) e Pilha (LIFO)")
abas.add(aba_arvore, text="Busca na Árvore (ABB)")

# Aba 3: Cadastro e Lista de Pedidos
label_cod_pedido = tk.Label(aba_pedidos, text="", fg="blue")
label_cod_pedido.pack(anchor="w", padx=10, pady=(8, 0))

tk.Label(aba_pedidos, text="Cliente:").pack(anchor="w", padx=10, pady=(6, 0))
campo_cliente = ttk.Combobox(aba_pedidos, width=37, state="readonly")
campo_cliente.pack(anchor="w", padx=10)

tk.Label(aba_pedidos, text="Lanche / Produto:").pack(anchor="w", padx=10, pady=(6, 0))
frame_item = tk.Frame(aba_pedidos)
frame_item.pack(anchor="w", padx=10)
campo_lanche = ttk.Combobox(frame_item, width=28, state="readonly")
campo_lanche.pack(side="left")
tk.Label(frame_item, text="Qtd:").pack(side="left", padx=(8, 3))
campo_qtd_item = tk.Spinbox(frame_item, from_=1, to=99, width=4)
campo_qtd_item.pack(side="left")
tk.Button(frame_item, text="+ Adicionar Item", command=adicionar_item_pedido).pack(side="left", padx=(8, 4))
tk.Button(frame_item, text="Remover Item", command=remover_item_pedido).pack(side="left")

frame_itens_header = tk.Frame(aba_pedidos)
frame_itens_header.pack(fill="x", padx=10, pady=(8, 2))
tk.Label(frame_itens_header, text="Itens do pedido atual:").pack(side="left")
label_total_pedido = tk.Label(frame_itens_header, text="Total do pedido: R$ 0.00", fg="blue")
label_total_pedido.pack(side="right")

lista_itens_pedido = tk.Listbox(aba_pedidos, height=4)
lista_itens_pedido.pack(fill="x", padx=10)

frame_botoes = tk.Frame(aba_pedidos)
frame_botoes.pack(anchor="w", padx=10, pady=8)
tk.Button(frame_botoes, text="Cadastrar Pedido", command=cadastrar).pack(side="left", padx=(0, 6))
tk.Button(frame_botoes, text="Carregar Exemplos", command=carregar_exemplos).pack(side="left")

frame_busca = tk.Frame(aba_pedidos)
frame_busca.pack(anchor="w", padx=10, pady=4)
tk.Label(frame_busca, text="Filtrar cliente:").pack(side="left")
campo_filtro = tk.Entry(frame_busca, width=22)
campo_filtro.pack(side="left", padx=5)
tk.Button(frame_busca, text="Buscar", command=buscar_na_lista).pack(side="left", padx=3)
tk.Button(frame_busca, text="Mostrar Todos", command=mostrar_todos).pack(side="left")

lista_pedidos_box = tk.Listbox(aba_pedidos, height=8)
lista_pedidos_box.pack(fill="both", expand=True, padx=10, pady=8)

# Aba 1: Cadastro de Clientes
label_cod_cliente = tk.Label(aba_clientes, text="", fg="blue")
label_cod_cliente.pack(anchor="w", padx=10, pady=(8, 0))

tk.Label(aba_clientes, text="Nome:").pack(anchor="w", padx=10, pady=(6, 0))
campo_nome_cliente = tk.Entry(aba_clientes, width=40)
campo_nome_cliente.pack(anchor="w", padx=10)

tk.Label(aba_clientes, text="Telefone (opcional):").pack(anchor="w", padx=10, pady=(6, 0))
campo_tel_cliente = tk.Entry(aba_clientes, width=25)
campo_tel_cliente.pack(anchor="w", padx=10)

tk.Button(aba_clientes, text="Cadastrar Cliente", command=cadastrar_cliente).pack(anchor="w", padx=10, pady=8)

lista_clientes_box = tk.Listbox(aba_clientes, height=12)
lista_clientes_box.pack(fill="both", expand=True, padx=10, pady=8)

# Aba 2: Cadastro de Produtos
label_cod_produto = tk.Label(aba_produtos, text="", fg="blue")
label_cod_produto.pack(anchor="w", padx=10, pady=(8, 0))

tk.Label(aba_produtos, text="Nome do Produto:").pack(anchor="w", padx=10, pady=(6, 0))
campo_nome_produto = tk.Entry(aba_produtos, width=40)
campo_nome_produto.pack(anchor="w", padx=10)

tk.Label(aba_produtos, text="Preço (R$):").pack(anchor="w", padx=10, pady=(6, 0))
campo_preco_produto = tk.Entry(aba_produtos, width=20)
campo_preco_produto.pack(anchor="w", padx=10)

tk.Button(aba_produtos, text="Cadastrar Produto", command=cadastrar_produto).pack(anchor="w", padx=10, pady=8)

lista_produtos_box = tk.Listbox(aba_produtos, height=12)
lista_produtos_box.pack(fill="both", expand=True, padx=10, pady=8)

# Aba 4: Fila e Pilha
tk.Label(aba_fila_pilha, text="Fila de Preparo (FIFO)", font=("Arial", 10, "bold")).pack(anchor="w", padx=10, pady=(8, 2))
frame_fila = tk.Frame(aba_fila_pilha)
frame_fila.pack(anchor="w", padx=10)
tk.Button(frame_fila, text="Ver Próximo", command=consultar_proximo_fila).pack(side="left", padx=(0, 6))
tk.Button(frame_fila, text="Preparar Próximo", command=preparar_proximo).pack(side="left")

label_fila = tk.Label(aba_fila_pilha, text="", fg="blue")
label_fila.pack(anchor="w", padx=10, pady=2)

lista_fila_box = tk.Listbox(aba_fila_pilha, height=6)
lista_fila_box.pack(fill="x", padx=10, pady=(0, 10))

tk.Label(aba_fila_pilha, text="Histórico / Desfazer (LIFO)", font=("Arial", 10, "bold")).pack(anchor="w", padx=10, pady=(6, 2))
frame_pilha = tk.Frame(aba_fila_pilha)
frame_pilha.pack(anchor="w", padx=10)
tk.Button(frame_pilha, text="Ver Topo", command=consultar_topo_pilha).pack(side="left", padx=(0, 6))
tk.Button(frame_pilha, text="Desfazer Última Ação", command=desfazer_ultima_acao).pack(side="left")

label_pilha = tk.Label(aba_fila_pilha, text="", fg="blue")
label_pilha.pack(anchor="w", padx=10, pady=2)

lista_pilha_box = tk.Listbox(aba_fila_pilha, height=6)
lista_pilha_box.pack(fill="both", expand=True, padx=10, pady=(0, 8))

# Aba 5: Arvore
frame_arvore = tk.Frame(aba_arvore)
frame_arvore.pack(anchor="w", padx=10, pady=10)
tk.Label(frame_arvore, text="Código do pedido:").pack(side="left")
campo_busca_arvore = tk.Entry(frame_arvore, width=15)
campo_busca_arvore.pack(side="left", padx=6)
tk.Button(frame_arvore, text="Buscar na Árvore", command=pesquisar_arvore).pack(side="left")

label_resultado_arvore = tk.Label(aba_arvore, text="Resultado aparecerá aqui.", fg="blue")
label_resultado_arvore.pack(anchor="w", padx=10, pady=2)

label_caminho = tk.Label(aba_arvore, text="Caminho: -")
label_caminho.pack(anchor="w", padx=10, pady=2)

tk.Label(aba_arvore, text="Pedidos em ordem crescente (percurso em-ordem):").pack(anchor="w", padx=10, pady=(10, 2))
lista_arvore_box = tk.Listbox(aba_arvore, height=14)
lista_arvore_box.pack(fill="both", expand=True, padx=10, pady=(0, 10))

atualizar_telas()
janela.mainloop()