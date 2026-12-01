"""
Requisito 4 do T3: tradução para Python, dirigida pela sintaxe.

A cada redução, o parser chama traduzir(n, valores), em que valores são os
valores dos símbolos do corpo da produção n (tokens para terminais, o que
foi traduzido antes para não terminais). Comandos viram listas de linhas
Python; sensores viram a expressão da condição.
"""


def indentar(linhas):
    return ["    " + linha for linha in linhas]


def traduzir(n, v):
    if n == 1:                  # programa → PROGRAMA ID INICIO lista_comandos FIM
        return v[3]
    if n == 2:                  # lista_comandos → comando lista_comandos
        return v[0] + v[1]
    if n == 3:                  # lista_comandos → ε
        return []
    if 4 <= n <= 8:             # comando → MOVER ; | DIREITA ; | ... (lexema = nome do método)
        return [f"robo.{v[0].lexema}()"]
    if n == 9:                  # comando → REPETIR NUM bloco
        return [f"for _ in range({v[1].lexema}):"] + indentar(v[2])
    if n == 10:                 # comando → SE sensor bloco
        return [f"if {v[1]}:"] + indentar(v[2])
    if n == 11:                 # comando → SE sensor bloco SENAO bloco
        return [f"if {v[1]}:"] + indentar(v[2]) + ["else:"] + indentar(v[4])
    if n in (12, 13):           # sensor → SUJO | OBSTACULO
        return f"robo.{v[0].lexema}()"
    if n == 14:                 # bloco → { lista_comandos }
        return v[1] or ["pass"]
    raise ValueError(f"Produção sem tradução: {n}")
