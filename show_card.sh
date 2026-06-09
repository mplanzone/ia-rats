#!/bin/bash
# Renderiza o cartao numa janela (Windows Terminal) e a mantem viva pra captura.
# Sai com codigo 0 pra a janela fechar sozinha (closeOnExit=graceful).
# Uso: show_card.sh <card.json> <segundos> <titulo>
printf '\033]0;%s\007' "${3:-ia-rats-card}"   # titulo da janela (a captura acha por ele)
clear
python3 "$HOME/.claude/skills/ia-rats/render_card.py" "${1:-/tmp/ia-rats-card.json}"
read -t "${2:-8}" -rsn1 _ 2>/dev/null
exit 0
