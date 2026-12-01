"""
Etapa 1.5 do T3: realização da análise (algoritmo shift-reduce LR(1)).

A pilha guarda tuplas (estado, símbolo, valor). O valor carrega a tradução
(requisito 4): tokens nos shifts e o resultado de traduzir() nas reduções.
"""

from gramatica import PRODUCOES, NOME_LEGIVEL
from lr1 import ACTION, GOTO, acao_str
from tradutor import traduzir


class ErroSintatico(Exception):
    def __init__(self, token, esperados):
        encontrado = "fim do arquivo" if token.tipo == "TK_EOF" else f"'{token.lexema}'"
        nomes = ", ".join(sorted(NOME_LEGIVEL[t] for t in esperados))
        super().__init__(
            f"ERRO sintático na linha {token.linha}, coluna {token.coluna}: "
            f"encontrado {encontrado}, esperado: {nomes}"
        )


def analisar(tokens, mostrar_passos=False):
    """Analisa a lista de tokens (terminada em TK_EOF) e devolve a tradução."""
    pilha = [(0, None, None)]
    pos = 0

    if mostrar_passos:
        print(f"{'PILHA':<60} {'ENTRADA':<30} AÇÃO")

    while True:
        estado = pilha[-1][0]
        token = tokens[pos]
        acao = ACTION[estado].get(token.tipo)

        if mostrar_passos:
            imprimir_passo(pilha, tokens[pos:], acao)

        if acao is None:
            raise ErroSintatico(token, ACTION[estado].keys())

        if acao[0] == "shift":
            pilha.append((acao[1], token.tipo, token))
            pos += 1

        elif acao[0] == "reduce":
            n = acao[1]
            cabeca, corpo = PRODUCOES[n]
            valores = [v for (_, _, v) in pilha[len(pilha) - len(corpo):]]
            del pilha[len(pilha) - len(corpo):]
            novo_estado = GOTO[pilha[-1][0]][cabeca]
            pilha.append((novo_estado, cabeca, traduzir(n, valores)))

        else:  # accept
            return pilha[-1][2]


def imprimir_passo(pilha, entrada, acao):
    texto_pilha = "0 " + " ".join(f"{simbolo.replace('TK_', '')} {e}" for e, simbolo, _ in pilha[1:])
    texto_entrada = " ".join(t.lexema or "$" for t in entrada)
    if len(texto_pilha) > 60:
        texto_pilha = "..." + texto_pilha[-57:]
    if len(texto_entrada) > 30:
        texto_entrada = texto_entrada[:27] + "..."
    print(f"{texto_pilha:<60} {texto_entrada:<30} {acao_str(acao) if acao else 'ERRO'}")
