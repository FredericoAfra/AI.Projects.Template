#!/bin/bash
# Modo autonomo: executa plano/plano.json sem supervisao, em lotes.
# Cada lote = uma sessao NOVA (contexto limpo) com o /goal nativo do Claude Code:
# a sessao segue a skill executar ate concluir N tarefas, e um modelo rapido confere a meta.
# Entre lotes o script confere o plano; para quando nao ha tarefa pronta ou nada avancou.
# No fim, uma sessao faz a revisao final. Substitui o antigo ralph.sh.
# Uso: bash scripts/autonomo.sh [max_lotes=10] [usd_por_lote=5] [tarefas_por_lote=3]
# Modo auto (o classificador bloqueia acoes perigosas). Branch propria ou devcontainer. Nunca faz push.
set -e
LOTES=${1:-10}
USD=${2:-5}
POR_LOTE=${3:-3}
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PY="$(command -v python3 || command -v python)"
[ -f plano/plano.json ] || { echo "erro: plano/plano.json nao existe. Crie o plano com /ai-kit:planejar."; exit 1; }
mkdir -p .ai-kit
LOG=".ai-kit/autonomo-$(date +%Y%m%d-%H%M).log"
CLAUDE="${AIKIT_CLAUDE:-claude}"  # sobrescrevivel em testes
FLAGS=(--model sonnet --permission-mode auto --permission-prompts none --max-budget-usd "$USD")

# Mesma regra do estado.py (skill retomar): pendente/feito, sem comUsuario,
# dependencias em verificado/dispensada, sem as pendentes do dsh (motor dsh). Imprime os ids prontos separados por virgula.
prontas() {
  "$PY" - plano/plano.json <<'PYEOF'
import json, sys
t = json.load(open(sys.argv[1], encoding="utf-8")).get("tarefas", [])
ok = {x["id"] for x in t if x.get("status") in ("verificado", "dispensada")}
print(",".join(x["id"] for x in t if x.get("status") in ("pendente", "feito")
               and set(x.get("dependeDe", [])) <= ok and not x.get("comUsuario")
               and not (x.get("motor") == "dsh" and x.get("status") == "pendente")))
PYEOF
}

echo "Modo autonomo - ate $LOTES lotes de $POR_LOTE tarefas, US\$ $USD por lote - log em $LOG" | tee "$LOG"
ANTES=""
for i in $(seq 1 "$LOTES"); do
  AGORA="$(prontas)"
  if [ -z "$AGORA" ]; then echo "Nenhuma tarefa pronta." | tee -a "$LOG"; break; fi
  if [ "$AGORA" = "$ANTES" ]; then echo "Lote anterior nao avancou ($AGORA). Parando; veja plano/progresso.md." | tee -a "$LOG"; exit 2; fi
  ANTES="$AGORA"
  echo "" ; echo "=== Lote $i/$LOTES - prontas: $AGORA ===" | tee -a "$LOG"
  META="Modo autonomo, sem perguntas ao usuario. Siga a skill /ai-kit:executar, mas pule a revisao final (sera feita depois): \
conclua no maximo $POR_LOTE tarefas prontas (verificado, ou registrada como aguardando-usuario ou falhou). \
Tarefas comUsuario ou que precisem de decisao ficam como aguardando-usuario. Commit local a cada tarefa verificada; nunca push. \
A meta esta cumprida quando plano/plano.json e plano/progresso.md registrarem o resultado de $POR_LOTE tarefas deste lote \
(ou de todas as prontas, se forem menos), ou apos 30 turnos."
  "$CLAUDE" -p "/goal $META" "${FLAGS[@]}" < /dev/null 2>&1 | tee -a "$LOG" || true
done

if [ -n "$(prontas)" ]; then echo "Limite de $LOTES lotes atingido. Restam: $(prontas)." | tee -a "$LOG"; exit 1; fi
echo ""; echo "=== Revisao final ===" | tee -a "$LOG"
META="Modo autonomo, sem perguntas ao usuario. Faca a Revisao final da skill /ai-kit:executar (verificacaoGeral, verificador em opus \
sobre o git diff da branch, checklist de conferencia no ambiente real, resumo). Problemas ALTA viram tarefas pendentes no plano; nao as execute. \
A meta esta cumprida quando o resultado da revisao estiver registrado em plano/progresso.md, ou apos 20 turnos."
"$CLAUDE" -p "/goal $META" "${FLAGS[@]}" < /dev/null 2>&1 | tee -a "$LOG" || true
echo "Fim. Abra o Claude Code e use /ai-kit:retomar para ver o resultado."
