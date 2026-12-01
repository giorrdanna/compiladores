# Compilador 1 — INF0033 (UFG)

Repositório com os trabalhos práticos da disciplina **Compilador 1**, do curso de Engenharia da Computação da UFG (Instituto de Informática), sob orientação do professor **Rubens de Castro Pereira**.

**Equipe:** Ana Beatriz Borges Cordeiro e Giordanna Santos

## Sobre a disciplina

Os trabalhos são sequenciais: cada um constrói uma fase de um compilador para uma **linguagem simplificada de controle de um robô de limpeza**, criada especificamente para a disciplina. A ideia é que cada fase reaproveite a anterior — o analisador léxico do T2 alimenta a análise sintática do T3, e assim por diante.

## Trabalhos

| Trabalho | Descrição | Status |
|---|---|---|
| **T1** — Especificação Léxica | Definição dos 18 tokens + `TK_EOF` da linguagem do robô, incluindo a extensão de detecção e desvio de obstáculos | ✅ Concluído |
| **T2** — Analisador Léxico | Implementação do lexer como máquina de estados (autômato), em Python | ✅ Concluído |
| **T3** — Análise Sintática e Tradução | Analisador sintático LR(1) (shift-reduce) com tradução para Python | ✅ Implementado |
| T4+ | *(a definir)* | 🔜 Planejado |

> À medida que novos trabalhos forem entregues, adicione uma linha na tabela acima e uma seção correspondente abaixo.

## A linguagem do robô

DSL (linguagem de domínio específico) imperativa: comandos de movimento (`mover`, `direita`, `esquerda`, `voltar_base`), limpeza (`limpar`), sensores (`sujo`, `obstaculo`), estruturas de controle (`repetir`, `se`/`senao`) e blocos delimitados por `{ }`. Exemplo:

```
programa rotina_limpeza
inicio
    repetir 2 {
        mover;
        se sujo { limpar; }
        se obstaculo { esquerda; } senao { direita; }
    }
    voltar_base;
fim
```

## T2 — Analisador Léxico

### Estrutura

```
tokens.py   -> especificação léxica (palavras reservadas, Token, ErroLexico)
lexer.py    -> o autômato de estados (classe Lexer)
main.py     -> ponto de entrada (interativo, arquivo ou exemplos fixos)
```

### Como rodar

Requisito: Python 3.x

> A partir do T3, o `main.py` é o do T3 (lexer + parser + tradução). O `main.py` do T2 com os comandos abaixo está no zip entregue e no histórico do git (commit `ad2be47`).

```bash
python main.py                 # modo interativo: digite o código no terminal
python main.py arquivo.txt     # roda o lexer sobre um arquivo
python main.py --demo          # roda os exemplos de demonstração embutidos
```

### Saída esperada

Uma tabela com `LINHA`, `COLUNA`, `LEXEMA` e `TOKEN` para cada elemento reconhecido, seguida da lista de erros léxicos encontrados (caractere, linha e coluna) — ou a confirmação de que nenhum erro foi encontrado.

## T3 — Analisador Sintático LR(1) e Tradução para Python

O lexer do T2 gera os tokens; o parser LR(1) valida o programa (shift-reduce, guiado pela tabela ACTION/GOTO) e, a cada redução, monta a tradução para Python. O plano detalhado está em `plans/T3_plano.md`.

### Estrutura

| Etapa do enunciado | Arquivo |
|---|---|
| 1.1 Gramática aumentada · 1.2 Produções enumeradas | `gramatica.py` |
| 1.3 Autômato LR(1) (FIRST, Closure, Goto) · 1.4 Tabela de análise | `lr1.py` (61 estados, 0 conflitos) |
| 1.5 Realização da análise · 3. Erros sintáticos | `parser.py` |
| 4. Tradução para Python | `tradutor.py` |
| 2. Validar programas · 3. Erros léxicos | `main.py` (usa `lexer.py` do T2) |

### Como rodar

```bash
python main.py exemplos/ok_simples.txt            # valida e traduz (grava exemplos/ok_simples.py)
python main.py exemplos/ok_simples.txt --passos   # mostra também a pilha (Pilha | Entrada | Ação)
python main.py --tabela                           # mostra a gramática, os estados do autômato e a tabela
```

### Exemplo

`mover; direita; limpar;` é traduzido para:

```python
robo.mover()
robo.direita()
robo.limpar()
```

Mensagens de erro (a análise para no primeiro erro sintático; com erro léxico, o parser não roda):

```
ERRO sintático na linha 4, coluna 5: encontrado 'limpar', esperado: ';'
ERRO sintático na linha 5, coluna 1: encontrado fim do arquivo, esperado: 'direita', 'esquerda', 'fim', ...
ERRO léxico: caractere inválido '@' na linha 3, coluna 11
```

A pasta `exemplos/` tem um arquivo para cada caso de teste do plano (`ok_*` são aceitos, `erro_*` mostram cada tipo de erro).
