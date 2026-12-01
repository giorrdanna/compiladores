# Plano — T3: Analisador Sintático LR(1) + Tradução para Python

**Entrega:** 01/12/2026 (Plataforma Turing) · **Peso:** 45% da nota de TI
**Base:** enunciado em `docs/2026-2 - Compiladores 1 - EC - Trabalho nr 03.pdf`, slides `docs/03.2` e `docs/03.3` (Análise Ascendente / LR(1)), léxico do T2 (`lexer.py`, `tokens.py`).

**Princípio:** o programa mais simples possível que cumpra **todos** os requisitos do enunciado. Nada de extras.

---

## 1. Ideia geral

```
código-fonte ──► LEXER (T2) ──► tokens ──► PARSER LR(1) ──► tradução Python
                    │                          │
               erros léxicos            erros sintáticos
```

- O **lexer do T2 é reaproveitado sem alteração**.
- O **parser** é *shift-reduce*, guiado por uma tabela ACTION/GOTO.
- A **tabela é gerada pelo programa** com os algoritmos dos slides (FIRST, Closure, Goto, coleção canônica LR(1)). Já verificamos que a gramática gera **61 estados e 0 conflitos**.
- A **tradução** acontece nas **reduções**: cada regra devolve suas linhas de Python.

---

## 2. Requisitos do enunciado → onde ficam

| Requisito | Implementação | Arquivo |
|---|---|---|
| 1.1 Gramática aumentada | `S' → programa` + regras do enunciado | `gramatica.py` |
| 1.2 Enumerar produções | lista `PRODUCOES` (índice = número da regra) | `gramatica.py` |
| 1.3 Autômato LR(1) | `first()`, `closure()`, `goto()`, `colecao_canonica()` | `lr1.py` |
| 1.4 Tabela de análise | `construir_tabela()` → `ACTION`, `GOTO` | `lr1.py` |
| 1.5 Realização da análise | laço shift/reduce/accept/erro | `parser.py` |
| 2. Validar programas | `python main.py arquivo.txt` | `main.py` |
| 3. Mensagens de erro | léxico (já existe no T2) + sintático | `lexer.py` / `parser.py` |
| 4. Tradução para Python | uma ação por produção | `tradutor.py` |

---

## 3. Arquivos

Os arquivos novos ficam **na raiz do repositório**, ao lado do lexer do T2 (sem cópias).

```
tokens.py      (T2, sem mudanças)
lexer.py       (T2, sem mudanças)
gramatica.py   NOVO – produções numeradas + nomes legíveis dos terminais
lr1.py         NOVO – FIRST, Closure, Goto, autômato e tabela
parser.py      NOVO – algoritmo shift-reduce + erro sintático
tradutor.py    NOVO – tradução de cada produção
main.py        ATUALIZADO – lexer → parser → tradução
exemplos/      arquivos .txt de teste (seção 6)
```

O `main.py` do T2 continua disponível no histórico do git e no zip entregue.

---

## 4. Cada etapa

### 4.1 Gramática aumentada e enumerada (`gramatica.py`)

Os terminais usam **os mesmos nomes de token do lexer** (`TK_NUM`, `TK_ABRE_CHAVE`...), então nada precisa ser convertido. `TK_EOF` faz o papel do `$` dos slides.

```
 0) S'             → programa
 1) programa       → TK_PROGRAMA TK_ID TK_INICIO lista_comandos TK_FIM
 2) lista_comandos → comando lista_comandos
 3) lista_comandos → ε
 4) comando        → TK_MOVER TK_PONTO_VIRGULA
 5) comando        → TK_DIREITA TK_PONTO_VIRGULA
 6) comando        → TK_ESQUERDA TK_PONTO_VIRGULA
 7) comando        → TK_LIMPAR TK_PONTO_VIRGULA
 8) comando        → TK_VOLTAR_BASE TK_PONTO_VIRGULA
 9) comando        → TK_REPETIR TK_NUM bloco
10) comando        → TK_SE sensor bloco
11) comando        → TK_SE sensor bloco TK_SENAO bloco
12) sensor         → TK_SUJO
13) sensor         → TK_OBSTACULO
14) bloco          → TK_ABRE_CHAVE lista_comandos TK_FECHA_CHAVE
```

```python
PRODUCOES = [
    ("S'", ["programa"]),
    ("programa", ["TK_PROGRAMA", "TK_ID", "TK_INICIO", "lista_comandos", "TK_FIM"]),
    ...
]
```

**"Nova regra adicionada anteriormente":** é a extensão do T1, o sensor `obstaculo` (regra 13), que já está na gramática. Não é preciso criar outra.

Também fica aqui o dicionário `NOME_LEGIVEL`, usado nas mensagens de erro (seção 4.6).

### 4.2 Autômato LR(1) (`lr1.py`)

Transcrição dos algoritmos do slide 03.3:

- **Item LR(1):** tupla `(num_producao, posicao_do_ponto, lookahead)`.
- **`first(sequencia)`:** FIRST com ε (por causa de `lista_comandos → ε`).
- **`closure(I)`:** para `[A → α . B β , a]`, acrescenta `[B → . γ , b]` para cada `b ∈ FIRST(β a)`, até nada mudar.
- **`goto(I, X)`:** avança o ponto sobre `X` e aplica `closure`.
- **`colecao_canonica()`:** parte de `closure({[S' → . programa , TK_EOF]})` e aplica `goto` até não surgir estado novo (**61 estados**).

### 4.3 Tabela de análise (`lr1.py`)

- `[A → α . a β , b]` e `goto(Ii, a) = Ij` → `ACTION[i][a] = ("shift", j)`
- `[A → α . , a]`, A ≠ S' → `ACTION[i][a] = ("reduce", n)`
- `[S' → programa . , TK_EOF]` → `ACTION[i][TK_EOF] = ("accept",)`
- `goto(Ii, A) = Ij`, A não terminal → `GOTO[i][A] = j`
- Se uma célula receber duas ações, o programa **acusa conflito** (não há nenhum: o LR(1) só reduz `SE sensor bloco` quando o lookahead não é `TK_SENAO`).

`imprimir_tabela()` mostra os estados e a tabela no terminal (`--tabela`), para comprovar as etapas 1.3 e 1.4.

### 4.4 Realização da análise (`parser.py`)

```
pilha = [(0, None)]                       # pares (estado, valor)
loop:
    s = estado do topo; a = token atual
    acao = ACTION[s].get(a.tipo)
    None       → ERRO SINTÁTICO (4.6)
    shift j    → empilha (j, token); avança
    reduce n   → desempilha |corpo| itens; valor = traduzir(n, valores);
                 empilha (GOTO[topo][cabeça], valor)
    accept     → retorna o valor (a tradução)
```

`--passos` imprime cada passo como **Pilha | Entrada | Ação**, igual às tabelas de execução dos slides (comprova a etapa 1.5).

### 4.5 Tradução para Python (`tradutor.py`)

A saída segue **o formato do enunciado**: só as linhas `robo.xxx()`, com `for`/`if` indentados a partir do nível raiz. Cada produção devolve uma **lista de linhas**:

| Produção | Tradução |
|---|---|
| 4–8 `MOVER ;` etc. | `["robo.mover()"]`, … `["robo.voltar_base()"]` |
| 12 / 13 `sensor` | `"robo.sujo()"` / `"robo.obstaculo()"` |
| 14 `bloco` | linhas de `lista_comandos` (ou `["pass"]` se vazio) |
| 9 `REPETIR n bloco` | `["for _ in range(n):"] + indentar(bloco)` |
| 10 `SE s bloco` | `["if s:"] + indentar(bloco)` |
| 11 `SE s b1 SENAO b2` | `["if s:"] + indentar(b1) + ["else:"] + indentar(b2)` |
| 2 / 3 `lista_comandos` | concatena / `[]` |
| 1 `programa` | as linhas de `lista_comandos` |

Para `mover; direita; limpar;` a saída é exatamente a do enunciado:
```python
robo.mover()
robo.direita()
robo.limpar()
```
Para o programa do README:
```python
for _ in range(2):
    robo.mover()
    if robo.sujo():
        robo.limpar()
    if robo.obstaculo():
        robo.esquerda()
    else:
        robo.direita()
robo.voltar_base()
```
A tradução é impressa na tela e gravada em `<arquivo>.py`.

### 4.6 Mensagens de erro

- **Léxico:** usa o `tokenizar()` do T2, que já junta todos os erros com linha e coluna. Se houver erro léxico, ele é exibido e a análise sintática **não roda**.
- **Sintático:** quando `ACTION[estado][token]` está vazia, mostra linha, coluna, o token encontrado e os esperados (as chaves de `ACTION[estado]`). A análise **para no primeiro erro**.
  - Os esperados aparecem com **nomes legíveis** (`NOME_LEGIVEL`), nunca `TK_*`: `';'`, `'{'`, `'}'`, `número`, `identificador`, `fim do arquivo` e as palavras reservadas entre aspas (tiradas do inverso de `PALAVRAS_RESERVADAS`). Em ordem alfabética, separados por vírgula.
  - O `TK_EOF` tem lexema `""`. Quando ele é o token encontrado, a mensagem diz **`encontrado fim do arquivo`**.

```
ERRO sintático na linha 5, coluna 9: encontrado 'limpar', esperado: ';'
ERRO sintático na linha 9, coluna 1: encontrado fim do arquivo,
esperado: 'direita', 'esquerda', 'fim', 'limpar', 'mover', 'repetir', 'se', 'voltar_base'
```

### 4.7 `main.py`

```
python main.py arquivo.txt            # valida e traduz (gera arquivo.py)
python main.py arquivo.txt --passos   # mostra também a pilha passo a passo
python main.py --tabela               # mostra o autômato e a tabela ACTION/GOTO
```

---

## 5. Ordem de trabalho (30/11 → entrega 01/12)

| # | Tarefa | Pronto quando… |
|---|---|---|
| 1 | `gramatica.py` | imprime as 15 regras |
| 2 | `lr1.py` | 61 estados, 0 conflitos |
| 3 | `parser.py` (só valida) + `--passos` | `teste.txt` aceito; `;` faltando é rejeitado |
| 4 | Mensagens de erro + `exemplos/` | cada caso da seção 6 dá a saída esperada |
| 5 | `tradutor.py` + `main.py` | `ok_simples.txt` gera exatamente a saída do enunciado |
| 6 | README + ensaio da apresentação | as duas sabem explicar cada arquivo |

**Divisão:** uma pessoa faz 1–3 (núcleo sintático); a outra faz `tradutor.py`, os exemplos e o README (a numeração das regras já está fixada). Juntas fazem 4 e revisam tudo.

---

## 6. Casos de teste (`exemplos/`)

| Entrada | Esperado |
|---|---|
| `mover; direita; limpar;` | aceito; saída **exatamente** `robo.mover()` / `robo.direita()` / `robo.limpar()` |
| repetir aninhado, se/senao, obstaculo, comentário | aceito; tradução indentada correta |
| `inicio fim` vazio | aceito; saída vazia |
| `mover` sem `;` | erro: esperado `';'` |
| `se sujo limpar;` (sem chaves) | erro: esperado `'{'` |
| `senao { ... }` sem `se` | erro sintático |
| `repetir { ... }` sem número | erro: esperado `número` |
| falta `fim` | erro: `encontrado fim do arquivo`, esperados incluem `'fim'` |
| `mover @;` | erro léxico; parser não roda |

---

## 7. Roteiro da apresentação (≈5 min)

1. Gramática aumentada e numerada (`gramatica.py`).
2. `python main.py --tabela`: autômato e tabela, ligando ao Closure/Goto dos slides.
3. `python main.py exemplos/ok_simples.txt --passos`: pilha shift/reduce e tradução igual à do enunciado.
4. Exemplo completo: tradução com `for`/`if`/`else`.
5. Exemplos de erro léxico e sintático.
