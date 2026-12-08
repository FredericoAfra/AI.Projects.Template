#!/bin/bash
# Modo autonomo: executa plano/plano.json sem supervisao com o /goal nativo do Claude Code.
# Uma sessao so; um modelo rapido confere a meta a cada turno; cada tarefa continua indo
# para o agente/modelo do plano (skill executar). Substitui o antigo ralph.sh.
# Uso: bash scripts/autonomo.sh [max_turnos=40] [max_usd=15]
# Roda em modo auto (o classificador bloqueia acoes perigosas). Mesmo assim: branch propria
# ou devcontainer. Nunca faz push.
set -e
MAX=${1:-40}
USD=${2:-15}
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
[ -f plano/plano.json ] || { echo "erro: plano/plano.json nao existe. Crie o plano com /ai-kit:planejar."; exit 1; }
mkdir -p .ai-kit
LOG=".ai-kit/autonomo-$(date +%Y%m%d-%H%M).log"
META="Modo autonomo, sem perguntas ao usuario. Siga a skill /ai-kit:executar ate nao haver tarefa pronta: \
tarefas comUsuario ou que precisem de decisao ficam como aguardando-usuario; commit local a cada tarefa verificada; nunca push. \
A cada tarefa, rode o script estado.py da skill retomar do plugin ai-kit com --conferir e mostre a saida. \
A meta esta cumprida quando essa saida mostrar prontas=0 e a revisao final tiver sido registrada em plano/progresso.md, ou apos $MAX turnos."
echo "Modo autonomo - ate $MAX turnos, teto US\$ $USD - log em $LOG"
echo "Acompanhe em plano/progresso.md. Ctrl+C para parar."
claude -p "/goal $META" --model sonnet --permission-mode auto --permission-prompts none \
  --max-budget-usd "$USD" | tee "$LOG"
