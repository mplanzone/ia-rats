# ia-rats

Skill do **Claude Code** que transforma o que você acabou de fazer numa sessão em material pronto pro canal **#ai-rats**: um **texto de post** no tom do canal e um **cartão-síntese visual** da tarefa. Os dois são salvos direto no seu **Desktop** - é só colar o texto e anexar a imagem.

A ideia: a gente se enche de tarefas e esquece de postar no #ai-rats. Com `/ia-rats`, o resumo sai pronto em segundos.

## O que ela faz

Ao chamar `/ia-rats`, a skill:

1. Olha a conversa atual do Claude Code e identifica a tarefa principal.
2. Escreve um **post** no estilo do #ai-rats (foco na ideia/solução, tom de gente, 1ª pessoa) e mostra pra você aprovar.
3. Renderiza um **cartão-síntese** num terminal (nítido, colorido) e tira um print.
4. Salva no Desktop: `ia-rats_post_<data>.txt` e `ia-rats_card_<data>.png`.

## Rotação de modos (pra não ficar tudo igual)

O cartão tem **6 modos visuais** e a skill **alterna** entre eles - assim seus posts diários não ficam com a mesma cara. Ela escolhe o modo que melhor casa com a sessão e evita repetir o do dia anterior.

| modo | bom pra | cara |
|---|---|---|
| `process` | passo a passo de uma construção | etapas numeradas + componentes + fluxo |
| `pipeline` | trabalho com fontes/transformações | fluxograma com caixas e ramificações |
| `dashboard` | sessão cheia de números | KPIs + gráfico de barras + sparkline |
| `timeline` | sessão cronológica | linha do tempo com horários e status |
| `comparison` | automatizou algo manual | antes x depois, com o ganho |
| `tree` | investigação / achar causa raiz | árvore hierárquica com valores |

<table>
<tr>
<td><img src="examples/mode-process.png" width="380"><br><sub><b>process</b></sub></td>
<td><img src="examples/mode-pipeline.png" width="380"><br><sub><b>pipeline</b></sub></td>
</tr>
<tr>
<td><img src="examples/mode-dashboard.png" width="380"><br><sub><b>dashboard</b></sub></td>
<td><img src="examples/mode-timeline.png" width="380"><br><sub><b>timeline</b></sub></td>
</tr>
<tr>
<td><img src="examples/mode-comparison.png" width="380"><br><sub><b>comparison</b></sub></td>
<td><img src="examples/mode-tree.png" width="380"><br><sub><b>tree</b></sub></td>
</tr>
</table>

> Os exemplos acima usam **dados fictícios**, só pra ilustrar os formatos.

## Como usar

```
/ia-rats
```

Com argumentos pra direcionar o post:

```
/ia-rats destaque o uso do MCP da Nekt e não deixe passar informações sigilosas de remuneração
```

A skill mostra o rascunho do texto antes de salvar, pra você ajustar.

## Instalação

Copie a pasta inteira pra `~/.claude/skills/ia-rats/` (a skill é autossuficiente):

```bash
git clone https://github.com/mplanzone/ia-rats ~/.claude/skills/ia-rats
```

Ou, se vocês usam o repo de configs, puxe pelo `/sync-claude`.

## Requisitos

- **Windows + WSL** com **Windows Terminal** (`wt.exe`) - o cartão é um print de um terminal de verdade, que é específico de Windows.
- **`python3`** (já vem no WSL) - usa só a biblioteca-padrão.
- **Sem `pip install`**: a captura e tudo mais usam built-ins do Windows + Python stdlib. Tudo que a skill precisa está nesta pasta.

## Arquivos

| arquivo | papel |
|---|---|
| `SKILL.md` | instruções da skill (fluxo, tom do post, esquema dos modos) |
| `render_card.py` | monta o cartão (6 modos) em ANSI - Python stdlib |
| `print_terminal.ps1` | captura a janela do terminal via `PrintWindow` (PowerShell, sem libs) |
| `show_card.sh` | abre a janela discreta (fora da tela) que renderiza o cartão |
| `samples/` | um exemplo de JSON por modo (o esquema de cada um) |

---

Feito com Claude Code.
