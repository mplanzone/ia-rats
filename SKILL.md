---
name: ia-rats
description: Cria um post pro canal #ai-rats da Seazone sobre a tarefa atual da sessão e gera um cartão-síntese visual (print de terminal nítido, 6 modos). Salva o texto do post (.txt) e o cartão (.png) no Desktop. Windows/WSL; autossuficiente (sem pip install). Use quando o usuário disser "/ia-rats" ou "faz um post de ai-rats".
disable-model-invocation: true
allowed-tools: Bash, Write, Read, mcp__claude_ai_Slack__slack_send_message
argument-hint: [foco do post, opcional - ex "destaca o MCP da Nekt"]
---

# /ia-rats — gerar post do canal #ai-rats + cartão

Objetivo: a partir do que foi feito NESTA sessão do Claude Code, montar um post no estilo do canal `#ai-rats` e um cartão-síntese visual (cores e gráficos, em 6 MODOS que se alternam pra não ficar robótico). Salvar o texto num `.txt` e o cartão num `.png`, na pasta `Desktop\IA Rats`.

O cartão é renderizado num terminal de verdade (nítido) e fotografado. Plataforma: **Windows + WSL** (usa `wt.exe` e PowerShell, que já vêm no Windows). **Autossuficiente**: não precisa `pip install` nada - a captura e o recorte usam só built-ins do Windows (System.Drawing), e a renderização usa só `python3` stdlib. Tudo que a skill precisa está na própria pasta (dá pra subir no GitHub / `/sync-claude` e usar na hora).

Arquivos da skill: `render_card.py` (monta o cartão, 6 modos, ANSI), `samples/` (1 exemplo de JSON por modo), `show_card.sh` (abre a janela discreta), `print_terminal.ps1` (captura a janela inteira via PrintWindow, sem PIL), `.last_mode` (último modo usado, pra variar).

O canal `#ai-rats` (Seazone) é onde a galera compartilha usos práticos de IA no dia a dia. O post é de quem rodou a skill, em 1ª pessoa.

## Passo 1 — Definir a tarefa do post

Olhar o histórico DESTA conversa e identificar a entrega/tarefa principal em que trabalhamos. Não inventar: usar só o que de fato foi feito na sessão.

- Se `$ARGUMENTS` não estiver vazio, usar como foco/ângulo do post (ex: "destaca o MCP da Nekt", "foca no tempo que economizou").
- Se a sessão tiver feito várias coisas, escolher a de maior impacto prático.
- Se NÃO der pra identificar nenhuma tarefa concreta na conversa, NÃO inventar: avisar o usuário ("Não consegui identificar uma tarefa desta sessão pra virar post. Me diz em uma frase o que você quer destacar.") e aguardar, sem gerar arquivos.

## Passo 2 — Escrever o texto do post

Seguir o estilo dos posts campeões do canal (os que mais ganham `:ai-first-medal:`):

**Foco do post (o que importa)**: o post é sobre a IDEIA - usar IA pra resolver um problema do dia a dia - e sobre a SOLUÇÃO que saiu disso. NÃO é um relatório técnico nem um changelog. A graça que o canal valoriza é "olha que problema chato eu tinha e como a IA me ajudou a resolver", não a lista de passos ou de features.

- Liderar pela dor do dia a dia e pela ideia de jogar isso pra IA: que problema real (manual, repetitivo, demorado) motivou.
- Contar a solução em alto nível: o que a IA ajudou a destravar e por que isso muda o dia a dia. Foco no "antes x depois" da rotina, não no "como" técnico.
- Citar a ferramenta pelo nome - **Claude Code** (apelido "Claudinho"/"Cláudio" é bem-vindo). Mencionar integrações (MCP da Nekt, gws, etc.) só de passagem, se ajudar a entender a ideia. Nada de detalhar configuração, etapas ou lista de ajustes.
- Deixar implícito o convite: "dá pra usar IA pra esse tipo de coisa". É isso que faz o post inspirar os colegas.

**Pouco detalhe, muita ideia**: no máximo 1 ou 2 dados concretos pra dar credibilidade (um número, um nome de relatório/imóvel), e só se reforçarem a história. Cortar minúcia técnica, lista de etapas e termo difícil. Se estiver na dúvida entre explicar "como funciona" e contar "que problema isso resolve", escolher sempre o problema/solução.

**Tom e formato**:
- Informal, caloroso, brasileiro. Pode usar bullets `•` ou emoji-marcadores temáticos (`:bar_chart:`, `:dart:`, `:rocket:`) no início dos itens.
- Tamanho médio: 4 a 10 linhas. Nem telegrama, nem textão.
- Fechar com um toque otimista e emoji (`:rocket:`, `:blue_heart:`).
- SEM hashtags (o canal não usa).

**Soar humana, não robô (regra principal do texto)**:
O post tem que parecer que o autor escreveu, não que uma IA gerou. Natural e na voz do autor, mas sem exagerar na informalidade: é um post de trabalho, lido pelos colegas. Mais "colega contando o que fez numa boa" do que "post de rede social".
- Escrever como gente escreve, sem rigidez: pode variar o tamanho das frases e abrir uma ou outra com "E", "Aí", "Então". Um parêntese de pensamento ou uma reticência pontual tudo bem, mas com parcimônia.
- Um toque de personalidade é bom, sem forçar: "achei que ia demorar mais", "tava perdendo um tempão com isso na mão". Evitar "kkk", excesso de gíria e emoji em rajada - no máximo um detalhe leve, quando couber natural.
- Mostrar o lado real do trabalho de forma contida: o tempo que sumiu, a conferência manual que acabou, a decisão que ficou mais fácil. Sem dramatizar.
- NÃO usar molde de IA: nada de "Compartilho com vocês", "Segue abaixo", "Vale ressaltar", "Em resumo", "Espero que ajude", listas perfeitas demais, adjetivo triplo ("robusto, escalável e eficiente"). Não começar todo item de bullet com a mesma palavra/estrutura.
- Variar a abertura entre posts: nem todo post começa com "Hoje". Pode abrir pela dor ("Precisava conferir X na mão...") ou pelo resultado.
- Um detalhe concreto bem escolhido (um número, o nome do relatório, o tempo que levava antes) ajuda a soar de verdade - mas só um ou dois, a serviço da história. Não virar lista de dados.
- Não precisa ser texto de revista, mas também não precisa parecer conversa de WhatsApp. O ponto é soar gente, com naturalidade e um pouco de cuidado.
- Respeitar as regras de escrita do canal: nada de travessão longo (`—`/`–`), usar hífen `-`, dois pontos, vírgula ou parênteses. Sem "Claro!", "Ótima pergunta!".

Mostrar o rascunho do texto pro usuário ANTES de salvar e perguntar se quer ajustar. Se aprovar (ou pedir ajustes e aprovar), seguir. Se o rascunho sair com cara de IA, reescrever antes de mostrar.

## Passo 3 — Salvar o texto no Desktop

Salvar direto na raiz do Desktop (sem criar pasta):

```bash
TS=$(date +%Y-%m-%d_%H%M)
DESK_WIN=$(powershell.exe -NoProfile -Command "[Environment]::GetFolderPath('Desktop')" | tr -d '\r')
DESK=$(wslpath "$DESK_WIN")
TXT="$DESK/ia-rats_post_${TS}.txt"
echo "TXT=$TXT"
```

Escrever o texto aprovado em `$TXT` com a ferramenta Write (UTF-8, acentos corretos).


## Passo 4 — Gerar o cartão-síntese visual (print nítido)

O cartão é renderizado num terminal de verdade (Windows Terminal) e fotografado - sai nítido. Pra não aparecer popup, a janela abre **discreta, fora da tela** (`--pos -3000,-3000`), dimensionada pro tamanho do cartão, é capturada INTEIRA via `PrintWindow` e fecha sozinha. Tudo com built-ins do Windows (System.Drawing) - sem PIL, sem recorte.

Como funciona (tudo nos arquivos da skill):
- `render_card.py <json>` monta o cartão (ANSI truecolor), em 6 MODOS visuais (ver 4.1).
- `show_card.sh <json> <segundos> <titulo>` renderiza numa janela e a mantém viva alguns segundos; sai com código 0 (a janela fecha sozinha).
- `print_terminal.ps1 <png> <delay_ms> <titulo> <closeAfter>` acha a janela pelo título via `PrintWindow` (pega o conteúdo mesmo fora da tela) e salva a janela inteira. `closeAfter=1` fecha a janela depois (seguro: é janela separada, não a da conversa).

### 4.1 — Escolher o MODO e montar o JSON do cartão

Foco do cartão (diferente do post): o post foca na ideia/dor do dia a dia; o cartão foca na **SOLUÇÃO e no PROCESSO** - o que foi construído e COMO foi feito. É a parte técnica / "making of".

**Variabilidade (importante)**: o cartão tem 6 MODOS visuais. NÃO usar sempre o mesmo - os posts diários não podem ficar robóticos/idênticos. Cada modo tem uma cara própria:

| modo | quando usar | cara |
|---|---|---|
| `process` | passo a passo de uma construção | etapas numeradas ①②③ + componentes + fluxo + barras |
| `pipeline` | trabalho com fontes/transformações | fluxograma com caixas conectadas e ramificações (fontes → processamento → saídas) |
| `dashboard` | sessão cheia de números | KPIs em destaque + gráfico de barras + sparkline |
| `timeline` | sessão cronológica | linha do tempo com horários e status |
| `comparison` | automatizou algo manual | antes x depois lado a lado, com ganho |
| `tree` | investigação/decomposição (achar causa raiz, abrir um total) | árvore hierárquica com valores e status |

**Como escolher o modo a cada run** (pra garantir variação):

```bash
LAST=$(cat "$HOME/.claude/skills/ia-rats/.last_mode" 2>/dev/null)
echo "ultimo modo usado: $LAST"
```

Escolher o modo que MELHOR casa com a sessão de hoje; em empate ou dúvida, escolher um DIFERENTE do `$LAST`. Depois de decidir, registrar:

```bash
echo "<modo_escolhido>" > "$HOME/.claude/skills/ia-rats/.last_mode"
```

**Montar o JSON**: cada modo tem campos próprios. Ler o exemplo do modo escolhido pra ver o esquema exato e preencher com os dados REAIS da sessão:

```bash
cat "$HOME/.claude/skills/ia-rats/samples/<modo>.json"
```

Os exemplos estão em `samples/` (`process.json`, `pipeline.json`, `dashboard.json`, `timeline.json`, `comparison.json`, `tree.json`). Copiar a estrutura, trocar o conteúdo. Campos comuns a todos: `mode` (o modo escolhido), `title`, `date` (hoje, DD/MM/AAAA), `rodape`. Escrever o resultado em `/tmp/ia-rats-card.json` com a ferramenta Write (UTF-8, acentos corretos).

Regras: não inventar números nem etapas (usar só o que houve na sessão). Listas são limitadas automaticamente (ex: ~5 etapas/stages) - manter conciso. Cores das barras/status: `coral`, `green`, `amber`, `ice`. Notas/mensagens longas quebram linha (não somem); mas rótulos dentro de caixas/KPIs/chips são curtos por design (texto muito longo neles é cortado) - manter rótulos enxutos.

### 4.2 — Dimensionar a janela ao cartão, renderizar (fora da tela) e capturar

A janela é dimensionada pro tamanho EXATO do cartão (largura fixa 84 colunas - cabe os 80 do cartão sem quebrar; altura = nº de linhas + 2). Assim a janela inteira já é o cartão justo: nada de recorte e nada de espaço vazio sobrando.

```bash
CARD=/tmp/ia-rats-card.json
WT="ia-rats-card-${TS}"                 # titulo unico por run (nao confundir com sobras)
PNG_WSL="$DESK/ia-rats_card_${TS}.png"
PNG_WIN="${DESK_WIN}\\ia-rats_card_${TS}.png"
# altura do cartao = nº de linhas renderizadas (+2 de folga)
ROWS=$(python3 "$HOME/.claude/skills/ia-rats/render_card.py" "$CARD" | sed 's/\x1b\[[0-9;]*m//g' | wc -l)
WROWS=$((ROWS + 2))
# guarda a janela da conversa (em foco) pra devolver o foco no fim
FG=$(powershell.exe -NoProfile -Command "Add-Type 'using System;using System.Runtime.InteropServices;public class F{[DllImport(\"user32.dll\")]public static extern IntPtr GetForegroundWindow();}'; [F]::GetForegroundWindow().ToInt64()" | tr -d '\r')
# 1) renderiza o cartao numa janela DISCRETA fora da tela, do tamanho do cartao
wt.exe --window new --pos -3000,-3000 --size 84,${WROWS} --title "$WT" wsl.exe -d "$WSL_DISTRO_NAME" -e bash "$HOME/.claude/skills/ia-rats/show_card.sh" "$CARD" 8 "$WT" &
# 2) captura a janela INTEIRA por titulo (espera ~2,3s o render) e fecha a janela
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$(wslpath -w "$HOME/.claude/skills/ia-rats/print_terminal.ps1")" "$PNG_WIN" 2300 "$WT" 1
# 3) devolve o foco pra janela da conversa
powershell.exe -NoProfile -Command "Add-Type 'using System;using System.Runtime.InteropServices;public class F{[DllImport(\"user32.dll\")]public static extern bool SetForegroundWindow(IntPtr h);}'; [void][F]::SetForegroundWindow([IntPtr]$FG)" 2>/dev/null
ls -la "$PNG_WSL" 2>/dev/null && echo "CARD OK"
```

Roda como comando normal (o `&` solta a janela; o `Start-Sleep` da captura é Windows-side) - retorna em ~4s.

### 4.3 — Conferir com visão e refazer se preciso

Abrir o `$PNG_WSL` com a ferramenta Read (visão) e avaliar:
- Renderizou completo (cabeçalho no topo + todas as seções)?
- Nada de texto cortado nas bordas; sem grande faixa vazia.

Se o cartão for muito alto (raro: a janela passa da altura do monitor e o topo rola pra fora), encurtar itens/texto no JSON e repetir 4.2. Até 1-2 tentativas; se persistir, avisar o usuário.

## Passo 5 — Fechar

Reportar pro usuário, curto:
- Caminho do `.txt` salvo (no Desktop).
- Caminho do `.png` (cartão) salvo (no Desktop).
- Lembrar: "Texto e cartão prontos no Desktop. É só colar o texto no #ai-rats e anexar o cartão."

NÃO postar no Slack automaticamente (ação externa). Se o usuário pedir explicitamente "posta lá", aí sim usar a ferramenta de envio do Slack pro canal `#ai-rats` (achar pelo nome via slack_search_channels), anexando/mencionando o cartão.
