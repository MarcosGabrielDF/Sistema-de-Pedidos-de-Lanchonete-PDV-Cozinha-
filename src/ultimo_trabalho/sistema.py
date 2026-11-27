"""Sistema de Pedidos de Lanchonete (PDV & Cozinha).

Aplicação gráfica em Tkinter desenvolvida para a disciplina de Estrutura de Dados,
integrando Lista, Dicionário, Fila (FIFO), Pilha (LIFO) e Árvore Binária de Busca (ABB)
em um fluxo visual de atendimento de lanchonete.
"""

import tkinter as tk
from tkinter import messagebox, ttk

# ==============================================================================
# ESTRUTURAS DE DADOS EM MEMORIA
# ==============================================================================

pedidos = []                 # Lista de pedidos em ordem de cadastro
pedidos_por_codigo = {}      # Dicionário para acesso O(1) por código do pedido
clientes = []                # Lista de clientes cadastrados
clientes_por_codigo = {}     # Dicionário de clientes por código
produtos = []                # Lista de produtos do cardápio
produtos_por_codigo = {}     # Dicionário de produtos por código
fila_preparo = []            # Fila (FIFO) de pedidos aguardando preparo na cozinha
pilha_acoes = []             # Pilha (LIFO) de ações para desfazer (Undo)
raiz_arvore = None           # Raiz da Árvore Binária de Busca (ABB) de pedidos
itens_pedido_atual = []      # Lista temporária dos itens da comanda sendo montada


# ==============================================================================
# PALETA DE CORES E ESTILO (IDENTIDADE VISUAL DE LANCHONETE)
# ==============================================================================

CORES = {
    "bg_app": "#FBF6EE",          # Fundo creme quente
    "bg_card": "#FFFFFF",         # Cartões brancos
    "bg_header": "#7C1D1D",       # Vermelho bordô do cabeçalho
    "bg_header_card": "#991B1B",  # Cartão de indicador no cabeçalho
    "bg_comanda": "#FEFCE8",      # Papel amarelo claro de comanda
    "bg_kds": "#FFFBEB",          # Destaque do próximo pedido na chapa
    "bg_zebra": "#FDF8F2",        # Linha alternada nas tabelas
    "bg_status": "#292524",       # Rodapé escuro
    "primaria": "#D97706",        # Mostarda / âmbar (ação secundária)
    "primaria_hover": "#B45309",
    "sucesso": "#15803D",         # Verde (finalizar pedido / pronto)
    "sucesso_hover": "#166534",
    "perigo": "#B91C1C",          # Vermelho (remover / desfazer)
    "perigo_hover": "#991B1B",
    "neutra": "#E7E5E4",          # Cinza pedra claro
    "neutra_hover": "#D6D3D1",
    "texto": "#1C1917",           # Texto principal escuro
    "texto_suave": "#57534E",     # Texto secundário
    "texto_claro": "#FFFFFF",
    "borda": "#E7DFD5",
    "badge_fila_bg": "#FEF3C7",
    "badge_fila_fg": "#92400E",
    "badge_pronto_bg": "#DCFCE7",
    "badge_pronto_fg": "#166534",
    "badge_cancel_bg": "#FEE2E2",
    "badge_cancel_fg": "#991B1B",
}


# Referências globais da interface (inicializadas em criar_interface)
janela = None
abas = None
label_kpi_fila = None
label_kpi_prontos = None
label_kpi_faturamento = None
label_kpi_cardapio = None
label_status_barra = None

# Aba Caixa / Pedidos
label_cod_pedido = None
campo_cliente = None
campo_lanche = None
campo_qtd_item = None
frame_botoes_cardapio = None
canvas_cardapio = None
lista_itens_pedido = None
label_total_pedido = None
campo_filtro = None
tree_pedidos = None

# Aba Cozinha (Fila) e Histórico (Pilha)
label_kds_proximo_titulo = None
label_kds_proximo_itens = None
label_fila = None
tree_fila = None
label_pilha = None
tree_pilha = None

# Aba Consulta na Árvore (ABB)
campo_busca_arvore = None
label_resultado_arvore = None
label_caminho = None
tree_arvore = None

# Aba Cardápio (Produtos)
label_cod_produto = None
campo_nome_produto = None
campo_preco_produto = None
tree_produtos = None

# Aba Clientes
label_cod_cliente = None
campo_nome_cliente = None
campo_tel_cliente = None
tree_clientes = None


# ==============================================================================
# PILHA (LIFO) - HISTÓRICO / DESFAZER AÇÕES
# ==============================================================================

def empilhar(acao):
    """Insere uma ação no topo da pilha (LIFO)."""
    pilha_acoes.append(acao)


def desempilhar():
    """Remove e retorna a ação do topo da pilha, ou None se vazia."""
    if len(pilha_acoes) == 0:
        return None
    return pilha_acoes.pop()


def ver_topo():
    """Consulta a ação no topo da pilha sem removê-la."""
    if len(pilha_acoes) == 0:
        return None
    return pilha_acoes[-1]


# ==============================================================================
# FILA (FIFO) - ORDEM DE PREPARO NA COZINHA
# ==============================================================================

def enfileirar(pedido):
    """Adiciona um pedido ao final da fila de preparo (FIFO)."""
    fila_preparo.append(pedido)


def desenfileirar():
    """Remove e retorna o primeiro pedido da fila de preparo, ou None se vazia."""
    if len(fila_preparo) == 0:
        return None
    return fila_preparo.pop(0)


def ver_proximo():
    """Consulta o próximo pedido da fila sem removê-lo."""
    if len(fila_preparo) == 0:
        return None
    return fila_preparo[0]


# ==============================================================================
# ÁRVORE BINÁRIA DE BUSCA (ABB) - BUSCA E ORDENAÇÃO POR CÓDIGO
# ==============================================================================

class No:
    """Nó da Árvore Binária de Busca indexado pelo código do pedido."""

    def __init__(self, codigo, pedido):
        self.codigo = codigo
        self.pedido = pedido
        self.esquerda = None
        self.direita = None


def inserir_arvore(no, codigo, pedido):
    """Insere recursivamente um pedido na ABB mantendo a propriedade de ordenação."""
    if no is None:
        return No(codigo, pedido)
    if codigo < no.codigo:
        no.esquerda = inserir_arvore(no.esquerda, codigo, pedido)
    elif codigo > no.codigo:
        no.direita = inserir_arvore(no.direita, codigo, pedido)
    return no


def buscar_arvore(raiz, codigo):
    """Busca um pedido pelo código na ABB e registra o caminho percorrido."""
    atual = raiz
    caminho = []

    while atual is not None:
        caminho.append(f"#{atual.codigo}")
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
    """Realiza o percurso em-ordem (esquerda, raiz, direita) para listar ordenado."""
    if no is not None:
        listar_em_ordem(no.esquerda, resultado)
        resultado.append(no.pedido)
        listar_em_ordem(no.direita, resultado)


# ==============================================================================
# REGRAS DE NEGÓCIO E OPERAÇÕES DO SISTEMA
# ==============================================================================

def definir_status(mensagem):
    """Atualiza a barra de status inferior com feedback não intrusivo."""
    if label_status_barra is not None:
        label_status_barra.config(text=f"  {mensagem}")


def gerar_proximo_codigo(dicionario):
    """Retorna o próximo código inteiro sequencial com base nas chaves existentes."""
    return max(dicionario, default=0) + 1


def validar_codigo(texto):
    """Valida se o texto informado corresponde a um código inteiro positivo."""
    try:
        codigo = int(texto)
        if codigo <= 0:
            raise ValueError
        return codigo
    except ValueError:
        messagebox.showerror("Erro", "O código deve ser um número inteiro maior que zero.")
        return None


def salvar_cliente(codigo, nome, telefone):
    """Persiste um cliente na lista e no dicionário indexado por código."""
    cliente = {
        "codigo": codigo,
        "nome": nome,
        "telefone": telefone if telefone != "" else "-",
    }
    clientes.append(cliente)
    clientes_por_codigo[codigo] = cliente


def cadastrar_cliente(event=None):
    """Valida os campos da aba Clientes e realiza o cadastro."""
    nome = campo_nome_cliente.get().strip()
    telefone = campo_tel_cliente.get().strip()

    if nome == "":
        messagebox.showwarning("Aviso", "Preencha o nome do cliente.")
        return

    codigo = gerar_proximo_codigo(clientes_por_codigo)
    salvar_cliente(codigo, nome, telefone)

    campo_nome_cliente.delete(0, tk.END)
    campo_tel_cliente.delete(0, tk.END)
    campo_nome_cliente.focus_set()

    atualizar_telas()
    definir_status(f"Cliente #{codigo} ({nome}) cadastrado no sistema.")


def salvar_produto(codigo, nome, preco):
    """Persiste um item do cardápio na lista e no dicionário por código."""
    produto = {
        "codigo": codigo,
        "nome": nome,
        "preco": preco,
    }
    produtos.append(produto)
    produtos_por_codigo[codigo] = produto


def cadastrar_produto(event=None):
    """Valida os campos da aba Cardápio e cadastra um novo produto."""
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
    campo_nome_produto.focus_set()

    atualizar_telas()
    definir_status(f"Item #{codigo} ({nome} — R$ {preco:.2f}) adicionado ao cardápio.")


def buscar_produto_por_nome(nome):
    """Busca um produto pelo nome exato na lista de produtos."""
    for prod in produtos:
        if prod["nome"] == nome:
            return prod
    return None


def criar_item_pedido(nome_produto, quantidade=1):
    """Cria o dicionário representando um item dentro de um pedido."""
    produto = buscar_produto_por_nome(nome_produto)
    preco = produto["preco"] if produto is not None else 0.0
    return {
        "nome": nome_produto,
        "quantidade": quantidade,
        "preco": preco,
    }


def formatar_itens(itens):
    """Formata a lista de itens em uma descrição legível (ex.: '2x X-Bacon, Suco')."""
    partes = []
    for item in itens:
        if item["quantidade"] > 1:
            partes.append(f"{item['quantidade']}x {item['nome']}")
        else:
            partes.append(item["nome"])
    return ", ".join(partes)


def calcular_total(itens):
    """Soma o valor total (preço * quantidade) dos itens de um pedido."""
    return sum(item["preco"] * item["quantidade"] for item in itens)


def formatar_pedido_linha(pedido):
    """Formata um resumo em linha única de um pedido."""
    return (
        f"#{pedido['codigo']} | {pedido['cliente']} - "
        f"{pedido['lanche']} (R$ {pedido['total']:.2f}) [{pedido['status']}]"
    )


def salvar_pedido(codigo, cliente, itens):
    """Registra o pedido em todas as estruturas: lista, dict, fila, ABB e pilha."""
    global raiz_arvore

    resumo = formatar_itens(itens)
    total = calcular_total(itens)
    pedido = {
        "codigo": codigo,
        "cliente": cliente,
        "itens": itens,
        "lanche": resumo,
        "total": total,
        "status": "Na fila",
    }

    pedidos.append(pedido)
    pedidos_por_codigo[codigo] = pedido
    enfileirar(pedido)
    raiz_arvore = inserir_arvore(raiz_arvore, codigo, pedido)
    empilhar({
        "tipo": "Cadastro",
        "codigo": codigo,
        "descricao": f"Cadastrou pedido #{codigo} ({cliente} - {resumo})",
    })


def ler_quantidade_item():
    """Lê e valida a quantidade informada no Spinbox do PDV."""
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
    """Agrupa quantidades de um mesmo produto ou insere novo item na comanda atual."""
    for item in itens_pedido_atual:
        if item["nome"] == nome_produto:
            item["quantidade"] += quantidade
            return
    itens_pedido_atual.append(criar_item_pedido(nome_produto, quantidade))


def resetar_campo_qtd():
    """Restaura o campo de quantidade para 1."""
    campo_qtd_item.delete(0, tk.END)
    campo_qtd_item.insert(0, "1")


def atualizar_itens_pedido():
    """Atualiza a comanda visual (cupom) e o total do pedido em montagem."""
    lista_itens_pedido.delete(0, tk.END)
    if not itens_pedido_atual:
        lista_itens_pedido.insert(tk.END, "  (Comanda vazia — clique nos itens ao lado)")
    else:
        for item in itens_pedido_atual:
            subtotal = item["preco"] * item["quantidade"]
            nome_curto = item["nome"][:22]
            linha = f" {item['quantidade']:>2}x {nome_curto:<22} R$ {subtotal:>6.2f}"
            lista_itens_pedido.insert(tk.END, linha)

    total = calcular_total(itens_pedido_atual)
    label_total_pedido.config(text=f"R$ {total:.2f}")


def adicionar_rapido_cardapio(nome_produto):
    """Adiciona 1 unidade diretamente pelo botão rápido do cardápio no PDV."""
    adicionar_item_na_lista(nome_produto, 1)
    atualizar_itens_pedido()
    definir_status(f"Adicionado 1x {nome_produto} à comanda atual.")


def adicionar_item_pedido():
    """Adiciona produto selecionado no Combobox com a quantidade escolhida."""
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
    definir_status(f"Adicionado {quantidade}x {nome_produto} à comanda atual.")


def remover_item_pedido():
    """Remove o item selecionado da comanda atual."""
    if not itens_pedido_atual:
        messagebox.showwarning("Aviso", "A comanda atual está vazia.")
        return

    selecao = lista_itens_pedido.curselection()
    if not selecao:
        messagebox.showwarning("Aviso", "Selecione um item da comanda para remover.")
        return

    removido = itens_pedido_atual.pop(selecao[0])
    atualizar_itens_pedido()
    definir_status(f"Item '{removido['nome']}' removido da comanda.")


def limpar_pedido_atual():
    """Limpa todos os itens da comanda atual antes de finalizar."""
    if not itens_pedido_atual:
        return
    itens_pedido_atual.clear()
    atualizar_itens_pedido()
    definir_status("Comanda atual limpa.")


def cadastrar():
    """Finaliza a comanda atual, grava o pedido e envia para a fila da cozinha."""
    cliente = campo_cliente.get().strip()
    if cliente == "":
        messagebox.showwarning("Aviso", "Selecione um cliente para fechar o pedido.")
        return

    lanche_selecionado = campo_lanche.get().strip()
    if lanche_selecionado != "":
        quantidade = ler_quantidade_item()
        if quantidade is None:
            return
        adicionar_item_na_lista(lanche_selecionado, quantidade)

    if len(itens_pedido_atual) == 0:
        messagebox.showwarning("Aviso", "Adicione pelo menos um produto à comanda.")
        return

    codigo = gerar_proximo_codigo(pedidos_por_codigo)
    itens = [item.copy() for item in itens_pedido_atual]
    salvar_pedido(codigo, cliente, itens)

    itens_pedido_atual.clear()
    campo_cliente.set("")
    campo_lanche.set("")
    resetar_campo_qtd()

    atualizar_telas()
    definir_status(f"Pedido #{codigo} ({cliente}) enviado para a fila da cozinha!")


def tag_status_pedido(status, idx=0):
    """Define a tag visual da linha da tabela de acordo com o status do pedido."""
    if status == "Na fila":
        return ("status_fila",)
    if status == "Pronto":
        return ("status_pronto",)
    if status == "Cancelado":
        return ("status_cancelado",)
    return ("zebra",) if idx % 2 == 1 else ()


def preencher_tabela_pedidos(tree, lista_dados):
    """Popula uma Treeview de pedidos com colunas formatadas e cores por status."""
    limpar_treeview(tree)
    for idx, p in enumerate(lista_dados):
        tree.insert(
            "",
            tk.END,
            values=(f"#{p['codigo']}", p["cliente"], p["lanche"], f"R$ {p['total']:.2f}", p["status"]),
            tags=tag_status_pedido(p["status"], idx),
        )


def buscar_na_lista(event=None):
    """Filtra a lista de pedidos pelo nome do cliente."""
    termo = campo_filtro.get().strip().lower()
    filtrados = [p for p in pedidos if termo == "" or termo in p["cliente"].lower()]
    preencher_tabela_pedidos(tree_pedidos, filtrados)

    if not filtrados:
        messagebox.showinfo("Busca", "Nenhum pedido encontrado para esse cliente.")
    else:
        definir_status(f"Filtro aplicado: {len(filtrados)} pedido(s) exibido(s).")


def mostrar_todos():
    """Limpa o filtro de cliente e volta a exibir todos os pedidos."""
    campo_filtro.delete(0, tk.END)
    atualizar_telas()
    definir_status("Exibindo todos os pedidos cadastrados.")


def preparar_proximo():
    """Desenfileira (FIFO) o próximo pedido, marca como Pronto e empilha a ação."""
    pedido = desenfileirar()
    if pedido is None:
        messagebox.showwarning("Fila vazia", "Não existe pedido na fila para preparar.")
        return

    pedido["status"] = "Pronto"
    empilhar({
        "tipo": "Preparo",
        "codigo": pedido["codigo"],
        "descricao": f"Preparou pedido #{pedido['codigo']} ({pedido['cliente']})",
    })

    msg = f"Pedido #{pedido['codigo']} ({pedido['cliente']}) pronto para retirada!"
    label_fila.config(text=msg)
    atualizar_telas()
    definir_status(msg)


def consultar_topo_pilha():
    """Consulta a última operação registrada no topo da pilha LIFO."""
    topo = ver_topo()
    if topo is None:
        messagebox.showinfo("Pilha vazia", "Não há ações registradas na pilha.")
        return
    msg = f"Topo da pilha: [{topo['tipo']}] {topo['descricao']}"
    label_pilha.config(text=msg)
    definir_status(msg)


def desfazer_ultima_acao():
    """Desempilha (LIFO) a última ação e reverte o estado do pedido afetado."""
    acao = desempilhar()
    if acao is None:
        messagebox.showwarning("Pilha vazia", "Não há ações para desfazer.")
        return

    pedido = pedidos_por_codigo[acao["codigo"]]

    if acao["tipo"] == "Preparo":
        pedido["status"] = "Na fila"
        enfileirar(pedido)
        msg = f"Desfeito: pedido #{pedido['codigo']} voltou para a fila de preparo."
    elif acao["tipo"] == "Cadastro":
        pedido["status"] = "Cancelado"
        if pedido in fila_preparo:
            fila_preparo.remove(pedido)
        msg = f"Desfeito: pedido #{pedido['codigo']} foi cancelado."
    else:
        msg = "Ação desfeita."

    label_pilha.config(text=msg)
    atualizar_telas()
    definir_status(msg)


def pesquisar_arvore(event=None):
    """Busca um pedido pelo código na ABB e exibe o caminho percorrido."""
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
    label_caminho.config(text="Caminho percorrido na ABB: " + "  →  ".join(caminho))

    if pedido is None:
        label_resultado_arvore.config(
            text=f"Pedido #{codigo} não encontrado na árvore.",
            fg=CORES["perigo"],
        )
        definir_status(f"Busca na ABB: pedido #{codigo} não encontrado.")
    else:
        label_resultado_arvore.config(
            text="Encontrado: " + formatar_pedido_linha(pedido),
            fg=CORES["sucesso"],
        )
        definir_status(f"Busca na ABB: pedido #{codigo} localizado com sucesso.")


def limpar_treeview(tree):
    """Remove todas as linhas existentes em um widget ttk.Treeview."""
    for item_id in tree.get_children():
        tree.delete(item_id)


def reconstruir_botoes_cardapio():
    """Gera botões clicáveis no PDV para cada produto cadastrado no cardápio."""
    for filho in frame_botoes_cardapio.winfo_children():
        filho.destroy()

    if not produtos:
        aviso = tk.Label(
            frame_botoes_cardapio,
            text="Nenhum item no cardápio ainda.\nCadastre itens na aba 'Cardápio'.",
            bg=CORES["bg_card"],
            fg=CORES["texto_suave"],
            font=("Arial", 10),
            justify="center",
            pady=18,
        )
        aviso.pack(fill="both", expand=True)
        return

    colunas = 3
    for col in range(colunas):
        frame_botoes_cardapio.columnconfigure(col, weight=1)

    for idx, prod in enumerate(produtos):
        linha = idx // colunas
        col = idx % colunas
        texto_btn = f"{prod['nome']}\nR$ {prod['preco']:.2f}"
        btn = tk.Button(
            frame_botoes_cardapio,
            text=texto_btn,
            command=lambda nome=prod["nome"]: adicionar_rapido_cardapio(nome),
            bg="#FFF7ED",
            activebackground="#FFEDD5",
            fg=CORES["texto"],
            activeforeground=CORES["bg_header"],
            font=("Arial", 9, "bold"),
            relief="solid",
            bd=1,
            highlightthickness=0,
            cursor="hand2",
            padx=8,
            pady=8,
        )
        btn.grid(row=linha, column=col, sticky="ew", padx=4, pady=4)

    frame_botoes_cardapio.update_idletasks()
    if canvas_cardapio is not None:
        canvas_cardapio.configure(scrollregion=canvas_cardapio.bbox("all"))


def atualizar_telas():
    """Sincroniza todas as abas, tabelas, KPIs e listas com as estruturas em memória."""
    # Indicadores do cabeçalho (KPIs)
    qtd_fila = len(fila_preparo)
    qtd_prontos = sum(1 for p in pedidos if p["status"] == "Pronto")
    faturamento = sum(p["total"] for p in pedidos if p["status"] != "Cancelado")
    label_kpi_fila.config(text=str(qtd_fila))
    label_kpi_prontos.config(text=str(qtd_prontos))
    label_kpi_faturamento.config(text=f"R$ {faturamento:.2f}")
    label_kpi_cardapio.config(text=str(len(produtos)))

    # Aba Caixa / Pedidos
    label_cod_pedido.config(text=f"Comanda #{gerar_proximo_codigo(pedidos_por_codigo)}")
    atualizar_itens_pedido()
    reconstruir_botoes_cardapio()
    preencher_tabela_pedidos(tree_pedidos, pedidos)

    # Aba Clientes
    limpar_treeview(tree_clientes)
    for idx, c in enumerate(clientes):
        tag = ("zebra",) if idx % 2 == 1 else ()
        tree_clientes.insert(
            "",
            tk.END,
            values=(f"#{c['codigo']}", c["nome"], c["telefone"]),
            tags=tag,
        )
    label_cod_cliente.config(text=f"Próximo código: #{gerar_proximo_codigo(clientes_por_codigo)}")

    # Aba Cardápio / Produtos
    limpar_treeview(tree_produtos)
    for idx, prod in enumerate(produtos):
        tag = ("zebra",) if idx % 2 == 1 else ()
        tree_produtos.insert(
            "",
            tk.END,
            values=(f"#{prod['codigo']}", prod["nome"], f"R$ {prod['preco']:.2f}"),
            tags=tag,
        )
    label_cod_produto.config(text=f"Próximo código: #{gerar_proximo_codigo(produtos_por_codigo)}")

    # Comboboxes do PDV
    campo_cliente["values"] = [c["nome"] for c in clientes]
    campo_lanche["values"] = [prod["nome"] for prod in produtos]

    # Aba Cozinha (KDS - Fila FIFO)
    proximo = ver_proximo()
    if proximo is None:
        label_kds_proximo_titulo.config(text="Chapa livre — Nenhum pedido na fila")
        label_kds_proximo_itens.config(text="Os novos pedidos cadastrados no caixa aparecerão aqui em ordem de chegada.")
    else:
        label_kds_proximo_titulo.config(
            text=f"PRÓXIMO NA CHAPA: Pedido #{proximo['codigo']} — {proximo['cliente']}"
        )
        label_kds_proximo_itens.config(
            text=f"Itens: {proximo['lanche']}   |   Total: R$ {proximo['total']:.2f}"
        )

    limpar_treeview(tree_fila)
    for idx, p in enumerate(fila_preparo, start=1):
        tag = ("proximo_fila",) if idx == 1 else (("zebra",) if idx % 2 == 0 else ())
        tree_fila.insert(
            "",
            tk.END,
            values=(f"{idx}º", f"#{p['codigo']}", p["cliente"], p["lanche"]),
            tags=tag,
        )

    # Pilha LIFO
    limpar_treeview(tree_pilha)
    for idx, acao in enumerate(reversed(pilha_acoes)):
        ordem = "TOPO" if idx == 0 else f"{idx + 1}º"
        tag = ("topo_pilha",) if idx == 0 else (("zebra",) if idx % 2 == 1 else ())
        tree_pilha.insert(
            "",
            tk.END,
            values=(ordem, acao["tipo"], acao["descricao"]),
            tags=tag,
        )

    # Aba Consulta na Árvore (ABB - Percurso em-ordem)
    ordenados = []
    listar_em_ordem(raiz_arvore, ordenados)
    preencher_tabela_pedidos(tree_arvore, ordenados)


# ==============================================================================
# CONSTRUÇÃO DA INTERFACE GRÁFICA (TKINTER + TTK)
# ==============================================================================

def configurar_estilos(root):
    """Configura o tema 'clam' e os estilos visuais de tabelas e abas."""
    estilo = ttk.Style(root)
    estilo.theme_use("clam")

    estilo.configure("TNotebook", background=CORES["bg_app"], borderwidth=0)
    estilo.configure(
        "TNotebook.Tab",
        background="#E7DFD5",
        foreground=CORES["texto"],
        font=("Arial", 10, "bold"),
        padding=(14, 8),
        borderwidth=0,
    )
    estilo.map(
        "TNotebook.Tab",
        background=[("selected", CORES["bg_header"]), ("active", "#D6CCC2")],
        foreground=[("selected", CORES["texto_claro"])],
    )

    estilo.configure(
        "Lanchonete.Treeview",
        background=CORES["bg_card"],
        fieldbackground=CORES["bg_card"],
        foreground=CORES["texto"],
        rowheight=28,
        font=("Arial", 10),
        borderwidth=0,
    )
    estilo.configure(
        "Lanchonete.Treeview.Heading",
        background="#EFE6DA",
        foreground=CORES["texto"],
        font=("Arial", 9, "bold"),
        relief="flat",
        padding=(8, 6),
    )
    estilo.map(
        "Lanchonete.Treeview",
        background=[("selected", "#FDE68A")],
        foreground=[("selected", CORES["texto"])],
    )


def criar_botao(parent, texto, comando, cor_bg, cor_hover, cor_fg=None, padx=12, pady=6, grande=False):
    """Cria um botão estilizado com efeito hover consistente."""
    if cor_fg is None:
        cor_fg = CORES["texto_claro"]
    fonte = ("Arial", 10, "bold") if grande else ("Arial", 9, "bold")
    return tk.Button(
        parent,
        text=texto,
        command=comando,
        bg=cor_bg,
        activebackground=cor_hover,
        fg=cor_fg,
        activeforeground=cor_fg,
        font=fonte,
        relief="flat",
        bd=0,
        cursor="hand2",
        padx=padx,
        pady=pady,
    )


def criar_card(parent, titulo=None, subtitulo=None, bg=None):
    """Cria um painel com borda sutil para organizar visualmente seções da tela."""
    fundo = bg or CORES["bg_card"]
    card = tk.Frame(
        parent,
        bg=fundo,
        highlightbackground=CORES["borda"],
        highlightthickness=1,
        padx=12,
        pady=10,
    )
    if titulo:
        topo = tk.Frame(card, bg=fundo)
        topo.pack(fill="x", pady=(0, 8))
        tk.Label(
            topo,
            text=titulo,
            bg=fundo,
            fg=CORES["texto"],
            font=("Arial", 11, "bold"),
        ).pack(side="left")
        if subtitulo:
            tk.Label(
                topo,
                text=subtitulo,
                bg=fundo,
                fg=CORES["texto_suave"],
                font=("Arial", 9),
            ).pack(side="right")
    return card


def criar_treeview_com_scroll(parent, colunas, larguras, ancoras=None, height=8):
    """Cria uma Treeview estilizada acompanhada de barra de rolagem vertical."""
    container = tk.Frame(parent, bg=CORES["bg_card"])
    tree = ttk.Treeview(
        container,
        columns=colunas,
        show="headings",
        style="Lanchonete.Treeview",
        height=height,
    )
    scroll = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)

    for idx, col in enumerate(colunas):
        ancora = ancoras[idx] if ancoras else "w"
        tree.heading(col, text=col, anchor=ancora)
        tree.column(col, width=larguras[idx], anchor=ancora, minwidth=60)

    tree.tag_configure("zebra", background=CORES["bg_zebra"])
    tree.tag_configure("status_fila", background=CORES["badge_fila_bg"], foreground=CORES["badge_fila_fg"])
    tree.tag_configure("status_pronto", background=CORES["badge_pronto_bg"], foreground=CORES["badge_pronto_fg"])
    tree.tag_configure("status_cancelado", background=CORES["badge_cancel_bg"], foreground=CORES["badge_cancel_fg"])
    tree.tag_configure("proximo_fila", background="#FEF3C7", foreground="#92400E")
    tree.tag_configure("topo_pilha", background="#FFEDD5", foreground="#9A3412")

    tree.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    return container, tree


def criar_kpi_card(parent, titulo):
    """Cria um card compacto de indicador no cabeçalho superior."""
    card = tk.Frame(parent, bg=CORES["bg_header_card"], padx=12, pady=6)
    card.pack(side="left", padx=4)
    lbl_valor = tk.Label(
        card,
        text="0",
        bg=CORES["bg_header_card"],
        fg=CORES["texto_claro"],
        font=("Arial", 13, "bold"),
    )
    lbl_valor.pack(anchor="center")
    tk.Label(
        card,
        text=titulo,
        bg=CORES["bg_header_card"],
        fg="#FECACA",
        font=("Arial", 8),
    ).pack(anchor="center")
    return lbl_valor


def criar_interface():
    """Constrói todos os componentes gráficos da janela principal."""
    global janela, abas
    global label_kpi_fila, label_kpi_prontos, label_kpi_faturamento, label_kpi_cardapio
    global label_status_barra
    global label_cod_pedido, campo_cliente, campo_lanche, campo_qtd_item
    global frame_botoes_cardapio, canvas_cardapio, lista_itens_pedido, label_total_pedido
    global campo_filtro, tree_pedidos
    global label_kds_proximo_titulo, label_kds_proximo_itens, label_fila, tree_fila
    global label_pilha, tree_pilha
    global campo_busca_arvore, label_resultado_arvore, label_caminho, tree_arvore
    global label_cod_produto, campo_nome_produto, campo_preco_produto, tree_produtos
    global label_cod_cliente, campo_nome_cliente, campo_tel_cliente, tree_clientes

    janela = tk.Tk()
    janela.title("Chapa & Cia — Sistema de Pedidos | Lanchonete PDV")
    janela.geometry("1120x740")
    janela.minsize(960, 640)
    janela.configure(bg=CORES["bg_app"])

    configurar_estilos(janela)

    # --------------------------------------------------------------------------
    # CABEÇALHO SUPERIOR (IDENTIDADE DA LANCHONETE + KPIs)
    # --------------------------------------------------------------------------
    header = tk.Frame(janela, bg=CORES["bg_header"], padx=16, pady=10)
    header.pack(fill="x")

    header_esq = tk.Frame(header, bg=CORES["bg_header"])
    header_esq.pack(side="left", fill="y")
    tk.Label(
        header_esq,
        text="CHAPA & CIA — LANCHONETE",
        bg=CORES["bg_header"],
        fg=CORES["texto_claro"],
        font=("Arial", 15, "bold"),
    ).pack(anchor="w")
    tk.Label(
        header_esq,
        text="Frente de Caixa (PDV) & Cozinha  •  Estrutura de Dados",
        bg=CORES["bg_header"],
        fg="#FECACA",
        font=("Arial", 9),
    ).pack(anchor="w")

    header_dir = tk.Frame(header, bg=CORES["bg_header"])
    header_dir.pack(side="right")

    label_kpi_fila = criar_kpi_card(header_dir, "Na Fila")
    label_kpi_prontos = criar_kpi_card(header_dir, "Prontos")
    label_kpi_faturamento = criar_kpi_card(header_dir, "Faturamento")
    label_kpi_cardapio = criar_kpi_card(header_dir, "Cardápio")

    # --------------------------------------------------------------------------
    # ABAS PRINCIPAIS
    # --------------------------------------------------------------------------
    abas = ttk.Notebook(janela)
    abas.pack(fill="both", expand=True, padx=12, pady=(10, 6))

    aba_clientes = tk.Frame(abas, bg=CORES["bg_app"])
    aba_produtos = tk.Frame(abas, bg=CORES["bg_app"])
    aba_pedidos = tk.Frame(abas, bg=CORES["bg_app"])
    aba_fila_pilha = tk.Frame(abas, bg=CORES["bg_app"])
    aba_arvore = tk.Frame(abas, bg=CORES["bg_app"])

    abas.add(aba_clientes, text="Clientes")
    abas.add(aba_produtos, text="Cardápio")
    abas.add(aba_pedidos, text="Caixa / Novo Pedido")
    abas.add(aba_fila_pilha, text="Cozinha & Histórico")
    abas.add(aba_arvore, text="Consulta de Comandas")

    # ==========================================================================
    # ABA 3: CAIXA / NOVO PEDIDO (PDV)
    # ==========================================================================
    topo_pdv = tk.Frame(aba_pedidos, bg=CORES["bg_app"])
    topo_pdv.pack(fill="x", padx=4, pady=(8, 6))
    topo_pdv.columnconfigure(0, weight=3)
    topo_pdv.columnconfigure(1, weight=2)

    # Coluna esquerda: montagem rápida
    card_montagem = criar_card(
        topo_pdv,
        titulo="Montar Pedido",
        subtitulo="Lista & Dicionário (pedidos / pedidos_por_codigo)",
    )
    card_montagem.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

    linha_cli = tk.Frame(card_montagem, bg=CORES["bg_card"])
    linha_cli.pack(fill="x", pady=(0, 8))
    tk.Label(
        linha_cli,
        text="Cliente:",
        bg=CORES["bg_card"],
        fg=CORES["texto"],
        font=("Arial", 10, "bold"),
    ).pack(side="left")
    campo_cliente = ttk.Combobox(linha_cli, width=30, state="readonly", font=("Arial", 10))
    campo_cliente.pack(side="left", padx=(8, 10), fill="x", expand=True)
    label_cod_pedido = tk.Label(
        linha_cli,
        text="Comanda #1",
        bg="#FEF3C7",
        fg="#92400E",
        font=("Arial", 9, "bold"),
        padx=8,
        pady=3,
    )
    label_cod_pedido.pack(side="right")

    tk.Label(
        card_montagem,
        text="Atalho do Cardápio (clique para adicionar 1 unidade):",
        bg=CORES["bg_card"],
        fg=CORES["texto_suave"],
        font=("Arial", 9, "bold"),
    ).pack(anchor="w", pady=(2, 4))

    container_cardapio = tk.Frame(
        card_montagem,
        bg=CORES["bg_card"],
        highlightbackground=CORES["borda"],
        highlightthickness=1,
    )
    container_cardapio.pack(fill="both", expand=True, pady=(0, 8))

    canvas_cardapio = tk.Canvas(
        container_cardapio,
        bg=CORES["bg_card"],
        height=135,
        highlightthickness=0,
    )
    scroll_cardapio = ttk.Scrollbar(
        container_cardapio, orient="vertical", command=canvas_cardapio.yview
    )
    frame_botoes_cardapio = tk.Frame(canvas_cardapio, bg=CORES["bg_card"], padx=4, pady=4)
    janela_canvas_id = canvas_cardapio.create_window((0, 0), window=frame_botoes_cardapio, anchor="nw")

    canvas_cardapio.configure(yscrollcommand=scroll_cardapio.set)
    canvas_cardapio.bind(
        "<Configure>",
        lambda e: canvas_cardapio.itemconfig(janela_canvas_id, width=e.width),
    )
    frame_botoes_cardapio.bind(
        "<Configure>",
        lambda e: canvas_cardapio.configure(scrollregion=canvas_cardapio.bbox("all")),
    )

    canvas_cardapio.pack(side="left", fill="both", expand=True)
    scroll_cardapio.pack(side="right", fill="y")

    # Seleção manual com quantidade
    linha_manual = tk.Frame(card_montagem, bg=CORES["bg_card"])
    linha_manual.pack(fill="x")
    tk.Label(
        linha_manual,
        text="Ou selecione:",
        bg=CORES["bg_card"],
        fg=CORES["texto"],
        font=("Arial", 9),
    ).pack(side="left")
    campo_lanche = ttk.Combobox(linha_manual, width=22, state="readonly")
    campo_lanche.pack(side="left", padx=(6, 8), fill="x", expand=True)
    tk.Label(linha_manual, text="Qtd:", bg=CORES["bg_card"], fg=CORES["texto"]).pack(side="left")
    campo_qtd_item = tk.Spinbox(linha_manual, from_=1, to=99, width=4, font=("Arial", 10))
    campo_qtd_item.pack(side="left", padx=(4, 8))
    criar_botao(
        linha_manual,
        "+ Adicionar",
        adicionar_item_pedido,
        CORES["primaria"],
        CORES["primaria_hover"],
        padx=10,
        pady=4,
    ).pack(side="left")

    # Coluna direita: Comanda / Cupom
    card_comanda = criar_card(
        topo_pdv,
        titulo="Comanda do Balcão",
        subtitulo="Resumo do pedido atual",
        bg=CORES["bg_comanda"],
    )
    card_comanda.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

    lista_itens_pedido = tk.Listbox(
        card_comanda,
        height=7,
        bg=CORES["bg_comanda"],
        fg=CORES["texto"],
        font=("Courier", 10),
        relief="flat",
        highlightbackground="#FDE68A",
        highlightthickness=1,
        selectbackground="#FDE68A",
        selectforeground=CORES["texto"],
    )
    lista_itens_pedido.pack(fill="both", expand=True, pady=(0, 8))

    linha_acoes_comanda = tk.Frame(card_comanda, bg=CORES["bg_comanda"])
    linha_acoes_comanda.pack(fill="x", pady=(0, 8))
    criar_botao(
        linha_acoes_comanda,
        "Remover Item",
        remover_item_pedido,
        CORES["neutra"],
        CORES["neutra_hover"],
        cor_fg=CORES["texto"],
        padx=8,
        pady=4,
    ).pack(side="left", padx=(0, 6))
    criar_botao(
        linha_acoes_comanda,
        "Limpar",
        limpar_pedido_atual,
        CORES["neutra"],
        CORES["neutra_hover"],
        cor_fg=CORES["texto"],
        padx=8,
        pady=4,
    ).pack(side="left")

    rodape_comanda = tk.Frame(card_comanda, bg=CORES["bg_comanda"])
    rodape_comanda.pack(fill="x")
    tk.Label(
        rodape_comanda,
        text="TOTAL:",
        bg=CORES["bg_comanda"],
        fg=CORES["texto_suave"],
        font=("Arial", 10, "bold"),
    ).pack(side="left")
    label_total_pedido = tk.Label(
        rodape_comanda,
        text="R$ 0.00",
        bg=CORES["bg_comanda"],
        fg=CORES["sucesso"],
        font=("Arial", 16, "bold"),
    )
    label_total_pedido.pack(side="right")

    criar_botao(
        card_comanda,
        "FINALIZAR PEDIDO (ENVIAR P/ COZINHA)",
        cadastrar,
        CORES["sucesso"],
        CORES["sucesso_hover"],
        padx=12,
        pady=9,
        grande=True,
    ).pack(fill="x", pady=(8, 0))

    # Parte inferior: Lista de pedidos realizados
    card_lista_pedidos = criar_card(
        aba_pedidos,
        titulo="Pedidos Registrados",
        subtitulo="Filtro por cliente na lista de pedidos",
    )
    card_lista_pedidos.pack(fill="both", expand=True, padx=4, pady=(0, 6))

    frame_busca = tk.Frame(card_lista_pedidos, bg=CORES["bg_card"])
    frame_busca.pack(fill="x", pady=(0, 8))
    tk.Label(
        frame_busca,
        text="Filtrar cliente:",
        bg=CORES["bg_card"],
        fg=CORES["texto"],
        font=("Arial", 9, "bold"),
    ).pack(side="left")
    campo_filtro = tk.Entry(frame_busca, width=28, font=("Arial", 10))
    campo_filtro.pack(side="left", padx=8)
    campo_filtro.bind("<Return>", buscar_na_lista)
    criar_botao(
        frame_busca,
        "Buscar",
        buscar_na_lista,
        CORES["primaria"],
        CORES["primaria_hover"],
        padx=10,
        pady=4,
    ).pack(side="left", padx=(0, 6))
    criar_botao(
        frame_busca,
        "Mostrar Todos",
        mostrar_todos,
        CORES["neutra"],
        CORES["neutra_hover"],
        cor_fg=CORES["texto"],
        padx=10,
        pady=4,
    ).pack(side="left")

    cont_ped, tree_pedidos = criar_treeview_com_scroll(
        card_lista_pedidos,
        colunas=("Código", "Cliente", "Itens do Pedido", "Total", "Status"),
        larguras=(75, 140, 480, 100, 100),
        ancoras=("center", "w", "w", "e", "center"),
        height=7,
    )
    cont_ped.pack(fill="both", expand=True)

    # ==========================================================================
    # ABA 4: COZINHA (FILA FIFO) & HISTÓRICO (PILHA LIFO)
    # ==========================================================================
    card_kds_destaque = criar_card(
        aba_fila_pilha,
        titulo="Painel da Chapa — Próximo Pedido da Fila (FIFO)",
        subtitulo="First-In, First-Out: quem pediu primeiro sai primeiro",
        bg=CORES["bg_kds"],
    )
    card_kds_destaque.pack(fill="x", padx=4, pady=(8, 8))

    kds_corpo = tk.Frame(card_kds_destaque, bg=CORES["bg_kds"])
    kds_corpo.pack(fill="x")

    kds_info = tk.Frame(kds_corpo, bg=CORES["bg_kds"])
    kds_info.pack(side="left", fill="x", expand=True)
    label_kds_proximo_titulo = tk.Label(
        kds_info,
        text="Chapa livre — Nenhum pedido na fila",
        bg=CORES["bg_kds"],
        fg=CORES["bg_header"],
        font=("Arial", 13, "bold"),
        anchor="w",
    )
    label_kds_proximo_titulo.pack(anchor="w")
    label_kds_proximo_itens = tk.Label(
        kds_info,
        text="",
        bg=CORES["bg_kds"],
        fg=CORES["texto"],
        font=("Arial", 10),
        anchor="w",
    )
    label_kds_proximo_itens.pack(anchor="w", pady=(2, 0))

    kds_botoes = tk.Frame(kds_corpo, bg=CORES["bg_kds"])
    kds_botoes.pack(side="right")
    criar_botao(
        kds_botoes,
        "MARCAR COMO PRONTO",
        preparar_proximo,
        CORES["sucesso"],
        CORES["sucesso_hover"],
        padx=14,
        pady=8,
        grande=True,
    ).pack(side="left")

    label_fila = tk.Label(
        card_kds_destaque,
        text="",
        bg=CORES["bg_kds"],
        fg=CORES["sucesso"],
        font=("Arial", 9, "bold"),
    )
    label_fila.pack(anchor="w", pady=(6, 0))

    # Colunas inferiores: Fila FIFO à esquerda | Pilha LIFO à direita
    corpo_cozinha = tk.Frame(aba_fila_pilha, bg=CORES["bg_app"])
    corpo_cozinha.pack(fill="both", expand=True, padx=4, pady=(0, 6))
    corpo_cozinha.columnconfigure(0, weight=1)
    corpo_cozinha.columnconfigure(1, weight=1)
    corpo_cozinha.rowconfigure(0, weight=1)

    card_fila = criar_card(
        corpo_cozinha,
        titulo="Fila de Espera (FIFO)",
        subtitulo="Ordem de saída na cozinha",
    )
    card_fila.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
    cont_fila, tree_fila = criar_treeview_com_scroll(
        card_fila,
        colunas=("Pos.", "Pedido", "Cliente", "Itens"),
        larguras=(50, 70, 120, 240),
        ancoras=("center", "center", "w", "w"),
        height=12,
    )
    cont_fila.pack(fill="both", expand=True)

    card_pilha = criar_card(
        corpo_cozinha,
        titulo="Histórico de Operações (Pilha LIFO)",
        subtitulo="Last-In, First-Out: desfaz a última ação",
    )
    card_pilha.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

    topo_pilha_btns = tk.Frame(card_pilha, bg=CORES["bg_card"])
    topo_pilha_btns.pack(fill="x", pady=(0, 6))
    criar_botao(
        topo_pilha_btns,
        "Ver Topo",
        consultar_topo_pilha,
        CORES["neutra"],
        CORES["neutra_hover"],
        cor_fg=CORES["texto"],
        padx=10,
        pady=5,
    ).pack(side="left", padx=(0, 8))
    criar_botao(
        topo_pilha_btns,
        "Desfazer Última Ação",
        desfazer_ultima_acao,
        CORES["perigo"],
        CORES["perigo_hover"],
        padx=12,
        pady=5,
    ).pack(side="left")

    label_pilha = tk.Label(
        card_pilha,
        text="",
        bg=CORES["bg_card"],
        fg=CORES["perigo"],
        font=("Arial", 9, "bold"),
        anchor="w",
    )
    label_pilha.pack(fill="x", pady=(0, 6))

    cont_pilha, tree_pilha = criar_treeview_com_scroll(
        card_pilha,
        colunas=("Pilha", "Tipo", "Descrição"),
        larguras=(60, 80, 340),
        ancoras=("center", "center", "w"),
        height=10,
    )
    cont_pilha.pack(fill="both", expand=True)

    # ==========================================================================
    # ABA 5: CONSULTA DE COMANDAS (ÁRVORE BINÁRIA DE BUSCA - ABB)
    # ==========================================================================
    card_busca_abb = criar_card(
        aba_arvore,
        titulo="Buscar Comanda por Código",
        subtitulo="Árvore Binária de Busca (ABB) — mostra o caminho percorrido",
    )
    card_busca_abb.pack(fill="x", padx=4, pady=(8, 8))

    frame_arvore = tk.Frame(card_busca_abb, bg=CORES["bg_card"])
    frame_arvore.pack(fill="x", pady=(0, 8))
    tk.Label(
        frame_arvore,
        text="Código do pedido:",
        bg=CORES["bg_card"],
        fg=CORES["texto"],
        font=("Arial", 10, "bold"),
    ).pack(side="left")
    campo_busca_arvore = tk.Entry(frame_arvore, width=16, font=("Arial", 10))
    campo_busca_arvore.pack(side="left", padx=8)
    campo_busca_arvore.bind("<Return>", pesquisar_arvore)
    criar_botao(
        frame_arvore,
        "Buscar na Árvore",
        pesquisar_arvore,
        CORES["primaria"],
        CORES["primaria_hover"],
        padx=12,
        pady=5,
    ).pack(side="left")

    caixa_resultado_abb = tk.Frame(
        card_busca_abb,
        bg="#F8FAFC",
        highlightbackground=CORES["borda"],
        highlightthickness=1,
        padx=10,
        pady=8,
    )
    caixa_resultado_abb.pack(fill="x")

    label_resultado_arvore = tk.Label(
        caixa_resultado_abb,
        text="Digite um código de comanda para buscar na Árvore Binária de Busca.",
        bg="#F8FAFC",
        fg=CORES["texto"],
        font=("Arial", 10, "bold"),
        anchor="w",
    )
    label_resultado_arvore.pack(fill="x")

    label_caminho = tk.Label(
        caixa_resultado_abb,
        text="Caminho percorrido na ABB: -",
        bg="#F8FAFC",
        fg=CORES["texto_suave"],
        font=("Courier", 9),
        anchor="w",
    )
    label_caminho.pack(fill="x", pady=(4, 0))

    card_lista_abb = criar_card(
        aba_arvore,
        titulo="Comandas Ordenadas por Código",
        subtitulo="Percurso Em-Ordem (esquerda → raiz → direita)",
    )
    card_lista_abb.pack(fill="both", expand=True, padx=4, pady=(0, 6))

    cont_abb, tree_arvore = criar_treeview_com_scroll(
        card_lista_abb,
        colunas=("Código", "Cliente", "Itens do Pedido", "Total", "Status"),
        larguras=(80, 140, 480, 100, 100),
        ancoras=("center", "w", "w", "e", "center"),
        height=13,
    )
    cont_abb.pack(fill="both", expand=True)

    # ==========================================================================
    # ABA 2: CARDÁPIO (PRODUTOS)
    # ==========================================================================
    card_form_prod = criar_card(
        aba_produtos,
        titulo="Cadastrar Item no Cardápio",
        subtitulo="Lista & Dicionário (produtos / produtos_por_codigo)",
    )
    card_form_prod.pack(fill="x", padx=4, pady=(8, 8))

    linha_prod = tk.Frame(card_form_prod, bg=CORES["bg_card"])
    linha_prod.pack(fill="x")

    tk.Label(
        linha_prod,
        text="Nome do Produto:",
        bg=CORES["bg_card"],
        fg=CORES["texto"],
        font=("Arial", 10, "bold"),
    ).pack(side="left")
    campo_nome_produto = tk.Entry(linha_prod, width=28, font=("Arial", 10))
    campo_nome_produto.pack(side="left", padx=(8, 14))

    tk.Label(
        linha_prod,
        text="Preço (R$):",
        bg=CORES["bg_card"],
        fg=CORES["texto"],
        font=("Arial", 10, "bold"),
    ).pack(side="left")
    campo_preco_produto = tk.Entry(linha_prod, width=12, font=("Arial", 10))
    campo_preco_produto.pack(side="left", padx=(8, 12))
    campo_preco_produto.bind("<Return>", cadastrar_produto)

    criar_botao(
        linha_prod,
        "Cadastrar Produto",
        cadastrar_produto,
        CORES["sucesso"],
        CORES["sucesso_hover"],
        padx=12,
        pady=5,
    ).pack(side="left")

    label_cod_produto = tk.Label(
        linha_prod,
        text="Próximo código: #1",
        bg="#FEF3C7",
        fg="#92400E",
        font=("Arial", 9, "bold"),
        padx=8,
        pady=3,
    )
    label_cod_produto.pack(side="right")

    card_tab_prod = criar_card(
        aba_produtos,
        titulo="Cardápio Atual",
        subtitulo="Todos os itens disponíveis aparecem como atalho no Caixa",
    )
    card_tab_prod.pack(fill="both", expand=True, padx=4, pady=(0, 6))

    cont_prod, tree_produtos = criar_treeview_com_scroll(
        card_tab_prod,
        colunas=("Código", "Produto", "Preço (R$)"),
        larguras=(90, 420, 140),
        ancoras=("center", "w", "e"),
        height=14,
    )
    cont_prod.pack(fill="both", expand=True)

    # ==========================================================================
    # ABA 1: CLIENTES
    # ==========================================================================
    card_form_cli = criar_card(
        aba_clientes,
        titulo="Cadastrar Cliente",
        subtitulo="Lista & Dicionário (clientes / clientes_por_codigo)",
    )
    card_form_cli.pack(fill="x", padx=4, pady=(8, 8))

    linha_form_cli = tk.Frame(card_form_cli, bg=CORES["bg_card"])
    linha_form_cli.pack(fill="x")

    tk.Label(
        linha_form_cli,
        text="Nome:",
        bg=CORES["bg_card"],
        fg=CORES["texto"],
        font=("Arial", 10, "bold"),
    ).pack(side="left")
    campo_nome_cliente = tk.Entry(linha_form_cli, width=30, font=("Arial", 10))
    campo_nome_cliente.pack(side="left", padx=(8, 14))

    tk.Label(
        linha_form_cli,
        text="Telefone (opcional):",
        bg=CORES["bg_card"],
        fg=CORES["texto"],
        font=("Arial", 10, "bold"),
    ).pack(side="left")
    campo_tel_cliente = tk.Entry(linha_form_cli, width=18, font=("Arial", 10))
    campo_tel_cliente.pack(side="left", padx=(8, 12))
    campo_tel_cliente.bind("<Return>", cadastrar_cliente)

    criar_botao(
        linha_form_cli,
        "Cadastrar Cliente",
        cadastrar_cliente,
        CORES["sucesso"],
        CORES["sucesso_hover"],
        padx=12,
        pady=5,
    ).pack(side="left")

    label_cod_cliente = tk.Label(
        linha_form_cli,
        text="Próximo código: #1",
        bg="#FEF3C7",
        fg="#92400E",
        font=("Arial", 9, "bold"),
        padx=8,
        pady=3,
    )
    label_cod_cliente.pack(side="right")

    card_tab_cli = criar_card(
        aba_clientes,
        titulo="Clientes Cadastrados",
        subtitulo="Disponíveis para seleção na montagem do pedido",
    )
    card_tab_cli.pack(fill="both", expand=True, padx=4, pady=(0, 6))

    cont_cli, tree_clientes = criar_treeview_com_scroll(
        card_tab_cli,
        colunas=("Código", "Nome", "Telefone"),
        larguras=(90, 360, 200),
        ancoras=("center", "w", "w"),
        height=14,
    )
    cont_cli.pack(fill="both", expand=True)

    # --------------------------------------------------------------------------
    # BARRA DE STATUS INFERIOR
    # --------------------------------------------------------------------------
    barra_status = tk.Frame(janela, bg=CORES["bg_status"], height=28)
    barra_status.pack(fill="x", side="bottom")
    label_status_barra = tk.Label(
        barra_status,
        text="  Pronto! Cadastre clientes e itens no cardápio ou registre um novo pedido.",
        bg=CORES["bg_status"],
        fg="#F5F5F4",
        font=("Arial", 9),
        anchor="w",
        pady=5,
    )
    label_status_barra.pack(fill="x")

    atualizar_telas()
    return janela


def iniciar_sistema():
    """Inicializa a interface gráfica e inicia o loop de eventos do Tkinter."""
    root = criar_interface()
    root.mainloop()


if __name__ == "__main__":
    iniciar_sistema()
