"""
Etapas 1.3 e 1.4 do T3: autômato LR(1) e tabela de análise.

Transcrição dos algoritmos dos slides (Análise Sintática Parte 3):
FIRST, Closure, Goto e coleção canônica de itens LR(1).

Um item LR(1) é a tupla (n, ponto, lookahead):
    (10, 2, "TK_MOVER")  =  [comando → TK_SE sensor . bloco , TK_MOVER]
"""

from gramatica import PRODUCOES, NAO_TERMINAIS, TERMINAIS, SIMBOLO_INICIAL, FIM

EPSILON = "ε"


# ----------------------------------------------------------------------------
# FIRST
# ----------------------------------------------------------------------------
def calcular_first_nao_terminais():
    """FIRST de cada não terminal, repetindo até nenhum conjunto mudar."""
    first = {A: set() for A in NAO_TERMINAIS}
    mudou = True
    while mudou:
        mudou = False
        for cabeca, corpo in PRODUCOES:
            novo = first_de_sequencia(corpo, first)
            if not novo <= first[cabeca]:
                first[cabeca] |= novo
                mudou = True
    return first


def first_de_sequencia(simbolos, first):
    """FIRST de uma sequência X1 X2 ... Xn (contém ε se todos derivam ε)."""
    resultado = set()
    for X in simbolos:
        if X not in NAO_TERMINAIS:          # terminal: ele mesmo e para
            resultado.add(X)
            return resultado
        resultado |= first[X] - {EPSILON}
        if EPSILON not in first[X]:         # X não some: para aqui
            return resultado
    resultado.add(EPSILON)                  # todos podem sumir (ou sequência vazia)
    return resultado


FIRST = calcular_first_nao_terminais()


# ----------------------------------------------------------------------------
# Closure e Goto
# ----------------------------------------------------------------------------
def closure(itens):
    """
    Para cada item [A → α . B β , a] com B não terminal,
    acrescenta [B → . γ , b] para cada b em FIRST(β a), até nada mudar.
    """
    itens = set(itens)
    pendentes = list(itens)
    while pendentes:
        n, ponto, a = pendentes.pop()
        corpo = PRODUCOES[n][1]
        if ponto < len(corpo) and corpo[ponto] in NAO_TERMINAIS:
            B = corpo[ponto]
            beta = corpo[ponto + 1:]
            for b in first_de_sequencia(beta + [a], FIRST) - {EPSILON}:
                for m, (cabeca, _) in enumerate(PRODUCOES):
                    if cabeca == B and (m, 0, b) not in itens:
                        itens.add((m, 0, b))
                        pendentes.append((m, 0, b))
    return frozenset(itens)


def goto(itens, X):
    """Move o ponto para depois de X nos itens [A → α . X β , a] e aplica closure."""
    movidos = {
        (n, ponto + 1, a)
        for (n, ponto, a) in itens
        if ponto < len(PRODUCOES[n][1]) and PRODUCOES[n][1][ponto] == X
    }
    return closure(movidos)


# ----------------------------------------------------------------------------
# Coleção canônica (os estados do autômato)
# ----------------------------------------------------------------------------
def colecao_canonica():
    """
    Começa em closure({[S' → . programa , TK_EOF]}) e aplica goto com todos
    os símbolos até não surgir estado novo.
    Retorna (estados, transicoes), com transicoes[(i, X)] = j.
    """
    inicial = closure({(0, 0, FIM)})
    estados = [inicial]
    indice = {inicial: 0}
    transicoes = {}
    simbolos = sorted(TERMINAIS) + sorted(NAO_TERMINAIS)

    i = 0
    while i < len(estados):                 # a lista cresce durante o laço
        for X in simbolos:
            destino = goto(estados[i], X)
            if not destino:
                continue
            if destino not in indice:
                indice[destino] = len(estados)
                estados.append(destino)
            transicoes[(i, X)] = indice[destino]
        i += 1
    return estados, transicoes


# ----------------------------------------------------------------------------
# Tabela ACTION / GOTO
# ----------------------------------------------------------------------------
def construir_tabela():
    """
    ACTION[i][a] = ("shift", j) | ("reduce", n) | ("accept",)
    GOTO[i][A]   = j
    Acusa conflito se uma célula receber duas ações diferentes.
    """
    estados, transicoes = colecao_canonica()
    ACTION = [dict() for _ in estados]
    GOTO = [dict() for _ in estados]

    def definir(i, a, acao):
        if a in ACTION[i] and ACTION[i][a] != acao:
            raise ValueError(f"Conflito no estado {i} com {a}: {ACTION[i][a]} x {acao}")
        ACTION[i][a] = acao

    for i, itens in enumerate(estados):
        for (n, ponto, a) in itens:
            cabeca, corpo = PRODUCOES[n]
            if ponto < len(corpo):
                X = corpo[ponto]
                if X in TERMINAIS:                          # [A → α . a β , b]
                    definir(i, X, ("shift", transicoes[(i, X)]))
            elif cabeca == SIMBOLO_INICIAL:                 # [S' → programa . , $]
                definir(i, FIM, ("accept",))
            else:                                           # [A → α . , a]
                definir(i, a, ("reduce", n))

    for (i, X), j in transicoes.items():
        if X in NAO_TERMINAIS:
            GOTO[i][X] = j

    return estados, ACTION, GOTO


ESTADOS, ACTION, GOTO = construir_tabela()


# ----------------------------------------------------------------------------
# Impressão (para mostrar ao professor: python main.py --tabela)
# ----------------------------------------------------------------------------
def item_str(item):
    n, ponto, a = item
    cabeca, corpo = PRODUCOES[n]
    simbolos = corpo[:ponto] + ["."] + corpo[ponto:]
    return f"[{cabeca} → {' '.join(simbolos)} , {a}]"


def acao_str(acao):
    if acao[0] == "shift":
        return f"s{acao[1]}"
    if acao[0] == "reduce":
        return f"r{acao[1]}"
    return "acc"


def imprimir_automato():
    print(f"AUTÔMATO LR(1): {len(ESTADOS)} estados")
    for i, itens in enumerate(ESTADOS):
        print(f"\nI{i}:")
        for item in sorted(itens):
            print(f"    {item_str(item)}")


def imprimir_tabela():
    terminais = sorted(TERMINAIS - {FIM}) + [FIM]
    nao_terminais = sorted(NAO_TERMINAIS - {SIMBOLO_INICIAL})
    nomes = [t.replace("TK_", "") for t in terminais] + nao_terminais
    largura = [max(len(nome), 4) for nome in nomes]

    print("\nTABELA DE ANÁLISE (sN = shift para N, rN = reduce pela regra N, acc = aceita)")
    print("EST  " + " ".join(nome.ljust(w) for nome, w in zip(nomes, largura)))
    for i in range(len(ESTADOS)):
        celulas = [acao_str(ACTION[i][t]) if t in ACTION[i] else "" for t in terminais]
        celulas += [str(GOTO[i].get(A, "")) for A in nao_terminais]
        print(f"{i:<4} " + " ".join(c.ljust(w) for c, w in zip(celulas, largura)))
