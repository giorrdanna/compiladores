"""
T3 - Analisador sintático LR(1) e tradução para Python.

    python main.py arquivo.txt            valida e traduz (gera arquivo.py)
    python main.py arquivo.txt --passos   mostra também a pilha passo a passo
    python main.py --tabela               mostra a gramática, o autômato e a tabela
"""

import os
import sys

from gramatica import imprimir_gramatica
from lexer import Lexer
from lr1 import imprimir_automato, imprimir_tabela
from parser import ErroSintatico, analisar

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQUIVOS_DO_COMPILADOR = {
    os.path.join(PASTA, nome)
    for nome in ("main.py", "lexer.py", "tokens.py", "gramatica.py", "lr1.py", "parser.py", "tradutor.py")
}


def compilar(caminho, mostrar_passos):
    with open(caminho, encoding="utf-8") as f:
        codigo = f.read()

    # 1) Análise léxica (T2). Se houver erro léxico, o parser não roda.
    tokens, erros = Lexer(codigo).tokenizar()
    if erros:
        print("Erros léxicos encontrados:")
        for e in erros:
            print(f"  - {e}")
        return 1

    # 2) Análise sintática LR(1) + tradução.
    try:
        linhas = analisar(tokens, mostrar_passos)
    except ErroSintatico as e:
        print(e)
        return 1

    traducao = "\n".join(linhas)
    saida = os.path.splitext(caminho)[0] + ".py"
    if os.path.abspath(saida) in ARQUIVOS_DO_COMPILADOR:
        print(f"Tradução não gravada: {saida} é um arquivo do próprio compilador.")
        return 1
    with open(saida, "w", encoding="utf-8") as f:
        f.write(traducao + "\n" if traducao else "")

    print("Programa aceito: nenhum erro léxico ou sintático.\n")
    print("Tradução para Python:")
    print(traducao if traducao else "(programa vazio)")
    print(f"\n(tradução gravada em {saida})")
    return 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # para imprimir → e ε no Windows
    args = sys.argv[1:]
    if args == ["--tabela"]:
        imprimir_gramatica()
        print()
        imprimir_automato()
        imprimir_tabela()
        return 0
    if len(args) in (1, 2) and not args[0].startswith("--") and args[1:] in ([], ["--passos"]):
        return compilar(args[0], mostrar_passos=len(args) == 2)
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
