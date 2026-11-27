# Chapa & Cia — Sistema de Pedidos para Lanchonete (PDV & Cozinha)

Aplicação desktop em Python (`tkinter` + `ttk`, **sem dependências externas**) desenvolvida para a disciplina de **Estrutura de Dados**, unindo uma interface com cara de **Frente de Caixa (PDV) e Tela de Cozinha (KDS)** ao uso explícito das principais estruturas clássicas de dados.

---

## Como executar

Você pode iniciar o sistema de duas formas a partir da raiz do projeto:

```bash
# Usando uv (entrypoint configurado no pyproject.toml)
uv run ultimo-trabalho
```

ou diretamente com Python:

```bash
python3 src/ultimo_trabalho/sistema.py
```

---

## Onde cada Estrutura de Dados aparece no sistema

| Estrutura | Onde está no código ([sistema.py](src/ultimo_trabalho/sistema.py)) | Onde aparece na interface | Papel na Lanchonete |
| :--- | :--- | :--- | :--- |
| **Lista** | `clientes`, `produtos`, `pedidos`, `itens_pedido_atual` | Abas **Clientes**, **Cardápio** e **Caixa / Novo Pedido** | Armazena cadastros, itens do cardápio, itens da comanda em montagem e histórico de pedidos. |
| **Dicionário (Hash Map)** | `clientes_por_codigo`, `produtos_por_codigo`, `pedidos_por_codigo` | Usado internamente em todas as abas | Permite localizar um registro pelo código em tempo constante $O(1)$ (ex.: ao desfazer uma ação). |
| **Fila (FIFO)** | `fila_preparo`, `enfileirar()`, `desenfileirar()`, `ver_proximo()` | Aba **Cozinha & Histórico** (Painel da Chapa + tabela esquerda) | Garante a ordem justa de preparo: o **primeiro pedido que entra** é o **primeiro a ser preparado**. |
| **Pilha (LIFO)** | `pilha_acoes`, `empilhar()`, `desempilhar()`, `ver_topo()` | Aba **Cozinha & Histórico** (tabela direita + botão *Desfazer*) | Registra cada cadastro e preparo. Ao desfazer, reverte **sempre a última operação realizada**: se foi preparo, o pedido volta para a fila; se foi cadastro, é cancelado. |
| **Árvore Binária de Busca (ABB)** | Classe `No`, `inserir_arvore()`, `buscar_arvore()`, `listar_em_ordem()` | Aba **Consulta de Comandas** | Indexa os pedidos pelo código numérico, mostra o **caminho percorrido** (`esquerda`/`direita`) na busca e lista todas as comandas em ordem crescente via **percurso em-ordem**. |

---

## Funcionalidades por aba

1. **Clientes:**
   * Cadastro simples de clientes com nome e telefone opcional.
2. **Cardápio:**
   * Cadastro de lanches, porções e bebidas com atualização instantânea dos botões rápidos do Caixa.
3. **Caixa / Novo Pedido (PDV):**
   * Seleção do cliente e **botões de atalho do cardápio** (1 clique adiciona 1 unidade na comanda).
   * Seleção manual com quantidade (`Spinbox`) para adicionar vários itens de uma vez.
   * **Comanda do Balcão** estilo cupom com cálculo automático do total e botão de finalizar pedido.
   * Tabela de pedidos com filtro por nome de cliente e destaque colorido por status (`Na fila`, `Pronto`, `Cancelado`).
4. **Cozinha & Histórico:**
   * Destaque do **Próximo Pedido na Chapa** (`ver_proximo()`) e botão **Marcar como Pronto** (`preparar_proximo()`).
   * Visualização lado a lado da **Fila de Preparo (FIFO)** e da **Pilha de Operações (LIFO)** com opção de **Ver Topo** e **Desfazer Última Ação**.
5. **Consulta de Comandas:**
   * Busca por código na **Árvore Binária de Busca**, exibindo cada desvio (`#50 → esquerda → #30 → ...`).
   * Tabela preenchida automaticamente pelo **percurso em-ordem** (códigos em ordem crescente).

---

## Roteiro rápido para apresentação em sala de aula

1. **Cadastrar clientes e cardápio (Lista/Dicionário):** Na aba **Clientes**, cadastre alguns clientes; em seguida, na aba **Cardápio**, cadastre os lanches e bebidas disponíveis.
2. **Mostrar o Caixa (Lista/Dicionário):** Na aba **Caixa / Novo Pedido**, escolha um cliente, clique nos botões do cardápio e clique em **FINALIZAR PEDIDO**. Mostre o código sequencial gerado e os indicadores no topo atualizando.
3. **Mostrar a Cozinha (Fila FIFO):** Vá para **Cozinha & Histórico**, observe o primeiro pedido como *Próximo na Chapa* e clique em **MARCAR COMO PRONTO**. Mostre que o próximo pedido assumiu o topo da fila.
4. **Mostrar o Desfazer (Pilha LIFO):** Ainda em **Cozinha & Histórico**, clique em **Ver Topo** e depois em **Desfazer Última Ação** — o último pedido preparado volta para a fila e seu status volta para `Na fila`.
5. **Mostrar a Árvore (ABB):** Vá para **Consulta de Comandas**, busque o código de uma comanda cadastrada e mostre o **caminho percorrido na ABB**, além da tabela inferior ordenada pelo **percurso em-ordem**.
