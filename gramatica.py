"""
Etapas 1.1 e 1.2 do T3: gramática aumentada e produções enumeradas.

Os terminais têm os mesmos nomes dos tokens do lexer (T2), então os tokens
vão direto para o parser. TK_EOF faz o papel do '$' dos slides.
"""

from tokens import PALAVRAS_RESERVADAS

# O número de cada produção é o seu índice na lista.
# A produção 0 (S' → programa) é a que torna a gramática aumentada.
PRODUCOES = [
    ("S'", ["programa"]),                                                            # 0
    ("programa", ["TK_PROGRAMA", "TK_ID", "TK_INICIO", "lista_comandos", "TK_FIM"]),  # 1
    ("lista_comandos", ["comando", "lista_comandos"]),                               # 2
    ("lista_comandos", []),                                                          # 3 (ε)
    ("comando", ["TK_MOVER", "TK_PONTO_VIRGULA"]),                                   # 4
    ("comando", ["TK_DIREITA", "TK_PONTO_VIRGULA"]),                                 # 5
    ("comando", ["TK_ESQUERDA", "TK_PONTO_VIRGULA"]),                                # 6
    ("comando", ["TK_LIMPAR", "TK_PONTO_VIRGULA"]),                                  # 7
    ("comando", ["TK_VOLTAR_BASE", "TK_PONTO_VIRGULA"]),                             # 8
    ("comando", ["TK_REPETIR", "TK_NUM", "bloco"]),                                  # 9
    ("comando", ["TK_SE", "sensor", "bloco"]),                                       # 10
    ("comando", ["TK_SE", "sensor", "bloco", "TK_SENAO", "bloco"]),                  # 11
    ("sensor", ["TK_SUJO"]),                                                         # 12
    ("sensor", ["TK_OBSTACULO"]),  # 13 - extensão do T1 (desvio de obstáculo)
    ("bloco", ["TK_ABRE_CHAVE", "lista_comandos", "TK_FECHA_CHAVE"]),                # 14
]

SIMBOLO_INICIAL = "S'"
FIM = "TK_EOF"

# Não terminais: cabeças das produções. Terminais: o resto (mais o TK_EOF).
NAO_TERMINAIS = {cabeca for cabeca, _ in PRODUCOES}
TERMINAIS = {s for _, corpo in PRODUCOES for s in corpo if s not in NAO_TERMINAIS} | {FIM}

# Nomes legíveis dos terminais, usados nas mensagens de erro.
NOME_LEGIVEL = {tipo: f"'{palavra}'" for palavra, tipo in PALAVRAS_RESERVADAS.items()}
NOME_LEGIVEL.update({
    "TK_PONTO_VIRGULA": "';'",
    "TK_ABRE_CHAVE": "'{'",
    "TK_FECHA_CHAVE": "'}'",
    "TK_NUM": "número",
    "TK_ID": "identificador",
    "TK_EOF": "fim do arquivo",
})


def producao_str(n):
    """Texto da produção n, ex.: 'comando → TK_MOVER TK_PONTO_VIRGULA'."""
    cabeca, corpo = PRODUCOES[n]
    return f"{cabeca} → {' '.join(corpo) if corpo else 'ε'}"


def imprimir_gramatica():
    print("GRAMÁTICA AUMENTADA (produções numeradas)")
    for n in range(len(PRODUCOES)):
        print(f"{n:>3}) {producao_str(n)}")
