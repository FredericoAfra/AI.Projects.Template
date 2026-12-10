# Decisões do kit (2026-11-25)

Uma ferramenta por função. As alternativas ficam registradas para reavaliar quando o kit não bastar.

| Função | Escolhido | Por quê | Alternativas (quando considerar) |
|---|---|---|---|
| Planejar | skill `planejar` | Leve, sem dependências, e escolhe modelo/esforço por tarefa | [GitHub Spec Kit](https://github.github.com/spec-kit/) (projeto grande, várias pessoas); [BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD) (simular um time ágil completo); [Task Master](https://github.com/eyaltoledano/claude-task-master) |
| Entender o pedido | agente `arquiteto` (opus) + confirmação obrigatória na skill `fazer` | A maioria dos erros vem da interpretação; uma chamada de Opus antes evita refazer tudo | Modo plan do Claude Code sozinho (sem especificação estruturada) |
| Modelo por papel | agentes com `model`/`effort` fixos; sessão em `opusplan` | Opus só onde precisa pensar (entender, depurar, revisão final); haiku no simples | Sessão Sonnet + advisor Opus (experimental); Opus em tudo (caro e lento) |
| Equipe de harnesses | Claude Code (pensar, G, veredito) + DeepSeek Harness (P/M, campo `motor` no `plano.json`, skills em `dsh/skills/`) + Copilot CLI (revisor independente só leitura, agente `copilot/agents/ai-kit-revisor`); regras em `equipe/regras.md`, instaladas por `aikit equipe` | Copilot como revisor e não executor: roda sem interação com a assinatura (`copilot -p`), é de outra família de modelos (erros menos correlacionados) e o kit já o usava em `consultar-modelos`. | O dsh lê `AGENTS.md`/`CLAUDE.md` e skills `SKILL.md` no mesmo formato; o volume barato sai do Claude sem perder a verificação independente. Agentes do dsh viram papéis (`references/`) nos subagentes dele, porque os "presets" do dsh são composição de plugins no perfil, não arquivos por projeto | `dsh --profile headless` chamado pelo Claude (precisa de `DEEPSEEK_API_KEY`; não testado); o dsh chamando o Claude (`dsh-subagent-claude-code`) com o dsh orquestrando — inverteria quem decide |
| Retomar | skill `retomar` + `estado.py` + hook de início de sessão | O uso mais comum é continuar o dia anterior sem saber descrever o pedido; o estado já está em `plano/` e no git | `claude --continue` (retoma a conversa, não o estado do projeto) |
| Executar | skill `executar` + agente `executor` | Mesmo `plano.json` supervisionado ou autônomo; modelo barato onde dá | Agent teams do Claude Code; [Claude Squad](https://github.com/smtg-ai/claude-squad) (muitas sessões paralelas) |
| Modo autônomo | `/goal` nativo em lotes (perfil `autonomo`: uma sessão `claude -p "/goal ..."` por lote de N tarefas, modo auto, `--max-budget-usd`) | Oficial e mantido; meta conferida por modelo a cada turno; contexto limpo a cada lote (o `/goal` sozinho não reinicia sessão, só compacta); modo auto em vez de `--dangerously-skip-permissions`; teto de gasto por lote | Ralph loop em bash (até 3.1: contexto limpo por iteração, mas sem teto de gasto e com permissões liberadas); plugin oficial `ralph-loop` (promessa por texto exato; precisa de ajuste no Windows); [Dynamic Workflows](https://code.claude.com/docs/en/workflows) (`ultracode`: muitos agentes em paralelo, sem interação no meio); `/batch` (mudança mecânica em muitos arquivos) |
| Sabatina | skill `grill-me` | Afia o pedido antes do `arquiteto`; uma pergunta por vez com recomendação | agente `mentor-rigoroso` (crítica sem entrevista) |
| Economia de saída | skill `caveman` | Respostas enxutas sob demanda, sem afetar código e documentos | Nada (custo maior de saída) |
| Verificar | agente `verificador` + skill `verificar` | Evidência obrigatória; independente de quem implementou | Plugin oficial `/code-review` (revisão de PR em paralelo) |
| Outros modelos | skill `consultar-modelos` via CLIs (Codex, Gemini, Copilot) | Usa assinaturas existentes, sem chave de API, somente leitura | [PAL MCP server](https://github.com/beehiveinnovations/zen-mcp-server) (50+ modelos via API/OpenRouter); protocolo A2A (agentes como produto) |
| Melhorar | skill `diagnostico` (histórico de sessões) + `claude plugin eval` | Mede uso real e o efeito das skills | [ccusage](https://github.com/ryoppippi/ccusage) (só custos); Langfuse/promptfoo (agentes em produção) |
| Instruções | `AGENTS.md` (+ `CLAUDE.md` com `@AGENTS.md`): preferências + convenções do tipo (`kit/tipos/`) + regras do projeto | Padrão aberto lido pela maioria das ferramentas; curto porque é lido em toda sessão | [rulesync](https://github.com/dyoshikawa/rulesync) (se precisar de regras por ferramenta); `.claude/rules/` (só Claude Code) |
| Descrição do produto | `PRD.md` na raiz, atualizado pelo `arquiteto` a cada funcionalidade confirmada | Antes ficava misturado no `AGENTS.md` (estado, domínio, fórmulas: ~70 linhas no painel-indicadores, lidas em toda sessão) ou espalhado em `plano/ESPECIFICACAO.md` por entrega | Especificação por plano (some ao arquivar o plano); GitHub Spec Kit (`spec.md` por funcionalidade) |
| Distribuição | plugin + instalador mínimo | Skills/agentes num lugar só; projeto só recebe o que é dele | Copiar `.claude/` para cada projeto (offline) |

## Retirado na 3.2
- `ralph.sh` + `prompt.md` (perfil `ralph`) → perfil `autonomo` com `/goal`. `aikit install --profile ralph` ainda funciona (vira `autonomo`).

## Retirado na v3 (e por quê)
- `prd`, `ralph` (conversor), `orquestrar`, `handoff` → absorvidos por `planejar`/`executar` (o `plano.json` + `progresso.md` já são o handoff).
- `nova-regra`, `nova-skill`, `novo-agente` → uma skill `criar`.
- Agentes `planejador`, `pesquisador`, `revisor` → o Claude Code já tem `Plan`, `Explore` e `general-purpose`; revisão virou `verificador`.
- Biblioteca de regras e `aikit sync/new/add-rule` → regras ficam no `AGENTS.md` do projeto.

## Ferramentas úteis, fora do kit
- [Context7](https://github.com/upstash/context7) (MCP): documentação atualizada de bibliotecas.
- [Serena](https://github.com/oraios/serena) (MCP): navegação por símbolo em bases de código grandes.
- MCP de banco de dados: quando o projeto tiver banco, para o agente conferir números direto.
