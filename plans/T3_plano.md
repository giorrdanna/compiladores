# Plano — T3: Analisador Sintático LR(1) + Tradução para Python

**Entrega:** 01/12/2026 (Plataforma Turing) · **Peso:** 45% da nota de TI
**Base:** enunciado em `T3/2026-2 - Compiladores 1 - EC - Trabalho nr 03.pdf`, slides `docs/03.2` e `docs/03.3` (Análise Ascendente / LR(1)), léxico do T2 (`compiladores/lexer.py`, `tokens.py`).

---

## 1. Ideia geral (o que explicar na apresentação)

```
código-fonte ──► LEXER (T2) ──► lista de tokens ──► PARSER LR(1) ──► tradução Python
                    │                                   │
               erros léxicos                     erros sintáticos
```

- O **lexer do T2 é reaproveitado sem alteração**.
- O **parser** é um analisador *shift-reduce* guiado por uma tabela ACTION/GOTO.
- A **tabela é gerada pelo próprio programa**, implementando os algoritmos dos slides (`Closure`, `Goto`, coleção canônica LR(1)). Montar à mão seria inviável: já verificamos que a gramática gera **61 estados e 0 conflitos**.
- A **tradução** é *dirigida pela sintaxe*: a cada **redução**, a regra reduzida produz linhas de Python. Quando o parser aceita, o programa traduzido está pronto.

Cada etapa exigida no enunciado (1.1 a 1.5) vira **uma função/arquivo identificável**, o que facilita mostrar ao professor.

---

## 2. Etapas do enunciado → onde ficam no código

| Etapa do enunciado | Implementação | Arquivo |
|---|---|---|
| 1.1 Gramática aumentada | `S' → programa` + regras do enunciado | `gramatica.py` |
| 1.2 Enumerar produções | lista `PRODUCOES` (índice = número da regra) | `gramatica.py` |
| 1.3 Autômato LR(1) | `first()`, `closure()`, `goto()`, `colecao_canonica()` | `lr1.py` |
| 1.4 Tabela de análise | `construir_tabela()` → `ACTION[estado][terminal]`, `GOTO[estado][nao_terminal]` | `lr1.py` |
| 1.5 Realização da análise | laço shift/reduce/accept/error com pilha | `parser.py` |
| 2. Validar programas | `main.py` + arquivos de `exemplos/` | `main.py` |
| 3. Mensagens de erro | léxico (já existe) + sintático (novo) | `lexer.py` / `parser.py` |
| 4. Tradução para Python | ações semânticas por produção | `tradutor.py` |

---

## 3. Estrutura de arquivos proposta

```
T3/
├── tokens.py        (cópia do T2, sem mudanças)
├── lexer.py         (cópia do T2, sem mudanças)
├── gramatica.py     NOVO – gramática aumentada e produções numeradas
├── lr1.py           NOVO – FIRST, Closure, Goto, autômato e tabela
├── parser.py        NOVO – algoritmo shift-reduce
├── tradutor.py      NOVO – ações semânticas (tradução para Python)
├── main.py          ATUALIZADO – lexer → parser → tradução
└── exemplos/
    ├── ok_simples.txt
    ├── ok_completo.txt      (repetir, se/senao, obstaculo, comentários)
    ├── erro_lexico.txt
    └── erro_sintatico.txt   (ex.: falta ';', falta '}', senao sem se)
```

---

## 4. Detalhamento de cada etapa

### 4.1 Gramática aumentada e enumerada (`gramatica.py`)

Os terminais usam **os mesmos nomes de token do lexer do T2** (`TK_NUM`, `TK_ABRE_CHAVE`, `TK_FECHA_CHAVE`, `TK_PONTO_VIRGULA`...). Assim não é preciso converter nada entre lexer e parser. O fim da entrada é `TK_EOF`, que faz o papel do `$` dos slides.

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

Em Python, a gramática é só uma lista de tuplas `(cabeça, [corpo])`, com o número da regra igual ao índice:
```python
PRODUCOES = [
    ("S'", ["programa"]),
    ("programa", ["TK_PROGRAMA", "TK_ID", "TK_INICIO", "lista_comandos", "TK_FIM"]),
    ...
]
```

> **"Nova regra adicionada anteriormente":** a extensão do T1 (sensor `obstaculo`) já está nas regras 11 e 13, e os comentários `//` são descartados pelo lexer. Se o grupo quiser destacar algo próprio, a extensão mais simples é acrescentar uma regra como `sensor → TK_LIVRE` ou um comando novo. Basta adicionar uma linha na lista; a tabela é regenerada sozinha (um bom argumento na apresentação).

### 4.2 Autômato LR(1) (`lr1.py`)

Transcrição direta dos algoritmos do slide 03.3:

- **Item LR(1):** tupla `(num_producao, posicao_do_ponto, lookahead)`. Exemplo: `(10, 2, "TK_MOVER")` = `[comando → SE sensor . bloco , MOVER]`.
- **`first(sequencia)`:** conjunto FIRST, tratando ε (por causa de `lista_comandos → ε`).
- **`closure(I)`:** para cada item `[A → α . B β , a]` com `B` não terminal, acrescenta `[B → . γ , b]` para cada `b ∈ FIRST(β a)`, até nada mudar.
- **`goto(I, X)`:** move o ponto para depois de `X` e aplica `closure`.
- **`colecao_canonica()`:** começa em `closure({[S' → . programa , TK_EOF]})` e aplica `goto` com todos os símbolos até não surgir estado novo. Resultado: **61 estados**.

Uma função `imprimir_automato()` lista os estados e itens, para mostrar ao professor.

### 4.3 Tabela de análise (`lr1.py`)

Regras clássicas:
- `[A → α . a β , b]` e `goto(Ii, a) = Ij` → `ACTION[i][a] = ("shift", j)`
- `[A → α . , a]` com A ≠ S' → `ACTION[i][a] = ("reduce", n_producao)`
- `[S' → programa . , TK_EOF]` → `ACTION[i][TK_EOF] = ("accept",)`
- `goto(Ii, A) = Ij` com A não terminal → `GOTO[i][A] = j`
- Se uma célula receber duas ações diferentes, o programa **avisa o conflito**. Já verificamos que não há nenhum: o `senao` não gera conflito porque o LR(1) só reduz `comando → SE sensor bloco` quando o lookahead **não** é `TK_SENAO`.

Uma função `imprimir_tabela()` mostra a tabela (ou exporta para CSV), útil para o relatório e a apresentação.

### 4.4 Realização da análise (`parser.py`)

Algoritmo do slide, quase literal:

```
pilha = [0]
loop:
    s = topo da pilha; a = token atual
    acao = ACTION[s].get(a.tipo)
    se acao é None       → ERRO SINTÁTICO (ver 4.6)
    se shift j           → empilha (token, j); avança
    se reduce n          → desempilha |corpo| itens; executa ação semântica n;
                           empilha (cabeça, GOTO[topo][cabeça])
    se accept            → retorna o valor traduzido
```

A pilha guarda pares `(estado, valor)`. O *valor* é usado pela tradução. Opção `--passos` imprime a cada passo **Pilha | Entrada | Ação**, no mesmo formato das tabelas de execução dos slides. É o melhor recurso para a apresentação.

### 4.5 Tradução para Python (`tradutor.py`)

Cada produção tem uma função que recebe os valores dos filhos e devolve **uma lista de linhas Python**:

| Produção | Tradução |
|---|---|
| 4–8 `MOVER ;` etc. | `["robo.mover()"]`, `["robo.direita()"]`, … `["robo.voltar_base()"]` |
| 12 / 13 `sensor` | `"robo.sujo()"` / `"robo.obstaculo()"` |
| 14 `bloco` | linhas de `lista_comandos` (ou `["pass"]` se vazio) |
| 9 `REPETIR n bloco` | `["for _ in range(n):"] + indentar(bloco)` |
| 10 `SE s bloco` | `["if s:"] + indentar(bloco)` |
| 11 `SE s b1 SENAO b2` | `["if s:"] + indentar(b1) + ["else:"] + indentar(b2)` |
| 2 / 3 `lista_comandos` | concatena listas / `[]` |
| 1 `programa` | **padrão:** só as linhas de `lista_comandos`, no nível raiz · **`--completo`:** cabeçalho + `def <id>(robo):` + corpo indentado + chamada |

**Saída padrão (formato do enunciado).** São só as linhas `robo.xxx()`, com `for`/`if` indentados a partir do nível raiz. Para `mover; direita; limpar;`, a saída fica exatamente igual à do enunciado:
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

**Com `--completo` (opcional).** Envolve o mesmo corpo num programa executável. A tradução das regras 2 a 14 não muda; só a regra 1 acrescenta o cabeçalho:
```python
# Programa: rotina_limpeza (traduzido pelo compilador do robô)
from robo import Robo

def rotina_limpeza(robo):
    for _ in range(2):
        robo.mover()
        if robo.sujo():
            robo.limpar()
        if robo.obstaculo():
            robo.esquerda()
        else:
            robo.direita()
    robo.voltar_base()

rotina_limpeza(Robo())
```
O resultado é impresso na tela e gravado em `<arquivo>.py`. Programa vazio (`inicio fim`): no modo padrão a saída é vazia; com `--completo`, o corpo do `def` vira `pass`. **Extra opcional (barato e impressiona):** um `robo.py` com uma classe `Robo` que só imprime as ações e sorteia os sensores. Com `--completo`, o programa traduzido pode ser **executado de verdade** na apresentação.

### 4.6 Mensagens de erro

- **Léxico:** reaproveita o `tokenizar()` do T2, que já junta todos os erros com linha e coluna. Se houver erro léxico, eles são exibidos e a análise sintática **não é executada** (regra simples e fácil de justificar).
- **Sintático:** quando `ACTION[estado][token]` está vazia, mostra a linha, a coluna, o token encontrado e os tokens esperados (as chaves de `ACTION[estado]`):
  ```
  ERRO sintático na linha 5, coluna 9: encontrado 'limpar' (TK_LIMPAR),
  esperado: ';'
  ```
  - **Nomes legíveis:** um dicionário `NOME_LEGIVEL` em `gramatica.py` converte cada terminal para exibição. Os esperados aparecem só com o nome legível, nunca como `TK_*`:
    `TK_PONTO_VIRGULA → ';'`, `TK_ABRE_CHAVE → '{'`, `TK_FECHA_CHAVE → '}'`, `TK_NUM → número`, `TK_ID → identificador`, `TK_EOF → fim do arquivo` e as palavras reservadas entre aspas (`'fim'`, `'senao'`...). Os nomes legíveis das palavras reservadas saem do inverso de `PALAVRAS_RESERVADAS` (`tokens.py`). Se houver vários esperados, eles são separados por vírgula, em ordem alfabética, para a saída ser sempre a mesma.
  - **Fim do arquivo:** o lexer cria o `TK_EOF` com lexema `""`. Por isso, quando o token encontrado é `TK_EOF`, a mensagem diz **`encontrado fim do arquivo`** em vez de `encontrado ''`:
    ```
    ERRO sintático na linha 9, coluna 1: encontrado fim do arquivo,
    esperado: 'direita', 'esquerda', 'fim', 'limpar', 'mover', 'repetir', 'se', 'voltar_base'
    ```
  A análise **para no primeiro erro sintático**. Recuperação de erros (modo pânico) não é exigida e só complicaria a explicação. Se der tempo, fica como extra.

### 4.7 `main.py`

```
python main.py arquivo.txt              # lexer → parser → tradução no formato do enunciado (gera arquivo.py)
python main.py arquivo.txt --completo   # tradução com cabeçalho + def + chamada (executável com robo.py)
python main.py arquivo.txt --passos     # mostra a pilha passo a passo
python main.py --tabela               # imprime estados do autômato + tabela ACTION/GOTO
python main.py --demo                 # roda todos os exemplos/
```

---

## 5. Cronograma (até 01/12)

| Dia | Tarefa | Pronto quando… |
|---|---|---|
| 24–25/11 | `gramatica.py` + `lr1.py` (FIRST, closure, goto, coleção) | imprime 61 estados, 0 conflitos |
| 26/11 | Tabela ACTION/GOTO + `parser.py` (só valida) | `teste.txt` é aceito; `--passos` funciona |
| 27/11 | Erros sintáticos + arquivos de `exemplos/` | cada exemplo dá a mensagem esperada |
| 28/11 | `tradutor.py` + gravação do `.py` (+ `robo.py` opcional) | saída padrão igual à do enunciado; com `--completo`, o `.py` roda sem erro |
| 29/11 | Atualizar README, revisar e ensaiar a apresentação | os dois membros sabem explicar cada arquivo |
| 30/11 | Folga / ajustes | — |
| 01/12 | Entrega (zip igual ao do T2) | — |

**Divisão sugerida:** uma pessoa cuida de `lr1.py` + `parser.py` (núcleo sintático); a outra, de `tradutor.py` + exemplos + erros + README. As duas revisam o trabalho uma da outra para conseguir explicar tudo.

---

## 6. Casos de teste mínimos

| Arquivo | Esperado |
|---|---|
| `ok_simples.txt` (`mover; direita; limpar;`) | aceito; saída padrão **exatamente** `robo.mover()` / `robo.direita()` / `robo.limpar()` |
| `ok_completo.txt` (repetir aninhado, se/senao, obstaculo, comentário) | aceito; com `--completo`, o `.py` executa |
| programa com `inicio fim` vazio | aceito (testa `lista_comandos → ε`); saída padrão vazia |
| `mover` sem `;` | erro sintático: esperado `;` |
| `se sujo limpar;` (sem chaves) | erro sintático: esperado `{` |
| `senao { ... }` sem `se` | erro sintático |
| `repetir { ... }` sem número | erro sintático: esperado número |
| falta `fim` | erro sintático: `encontrado fim do arquivo`, esperados com nomes legíveis (incluindo `'fim'`) |
| `mover @;` | erro léxico; parser não roda |

---

## 7. Roteiro da apresentação (≈5 min)

1. Mostrar a gramática aumentada e numerada (`gramatica.py`).
2. `python main.py --tabela`: os estados do autômato e a tabela, ligando ao Closure/Goto dos slides.
3. `python main.py exemplos/ok_simples.txt --passos`: a pilha shift/reduce, terminando na tradução igual à do enunciado.
4. `ok_completo.txt`: mostrar a tradução padrão e depois rodar com `--completo` para executar o `.py` gerado.
5. Exemplos de erro léxico e sintático.
