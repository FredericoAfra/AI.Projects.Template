# AI.Projects.Template (manutenção do kit)

Este repositório **é o kit**. Princípio: o mínimo suficiente — uma ferramenta por função (ver `docs/decisoes.md`). Antes de adicionar algo, verifique se não duplica uma skill/agente existente ou um recurso nativo do Claude Code.

- Equipe de agentes: regras globais em `equipe/regras.md` (fonte única: copiadas literalmente em `kit/core/AGENTS.md` e aqui; `validate` confere). Skills do dsh em `dsh/skills/<nome>/SKILL.md`; agente revisor do Copilot em `copilot/agents/`. Tudo instalado por `aikit equipe`. Mesmo contrato do `plano.json`; só o Claude marca `verificado`.
- Skills/agentes: `plugins/ai-kit/`. Scripts de skill em `skills/<nome>/scripts/`, chamados via `${CLAUDE_SKILL_DIR}`; só biblioteca padrão do Python.
- Arquivos para projetos: `kit/<perfil>/` (caminho relativo = destino). `{{PROJECT_NAME}}` em `.md` é substituído.
- Tipos de projeto: `kit/tipos/<tipo>/agents.md` e `prd.md` entram no lugar de `{{CONVENCOES_TIPO}}` (AGENTS.md) e `{{SECOES_TIPO}}` (PRD.md); `kit/tipos/<tipo>/gitignore` soma-se a `kit/core/gitignore` (sem ponto, para não valer dentro do kit). O `.gitignore` do projeto é criado uma vez; o `update` só acrescenta regras que faltam. `AGENTS.md` = como trabalhar; `PRD.md` = o produto; não misture.
- Formato do plano (`plano/plano.json`) é contrato entre `planejar`, `executar`, `verificar`, `retomar` (`estado.py`), `kit/autonomo/` e `dsh/skills/ai-kit-executar` (`plano_dsh.py`): mudou um, ajuste os outros.
- Antes de commitar: `python aikit.py validate` e um `install` numa pasta temporária.
- Versão em `VERSION`, `plugins/ai-kit/.claude-plugin/plugin.json` e `.claude-plugin/marketplace.json` + `CHANGELOG.md`.
- Conteúdo em português (BR); mensagens dos scripts sem acentos (console do Windows).

## Equipe de agentes (Claude, dsh, Copilot)
| Agente | Papel | Como entra |
|---|---|---|
| **Claude Code** | decide: entende o pedido, especifica, planeja, investiga bugs, faz as tarefas G e dados, e dá o veredito final (`verificado`) | sessão principal (`/ai-kit:...`) |
| **dsh** (DeepSeek Harness) | executa o volume: tarefas P e M do plano (`"motor": "dsh"`) e pedidos avulsos simples | skills `ai-kit-executar` e `ai-kit-fazer` |
| **Copilot** (GitHub Copilot CLI) | revisor independente, somente leitura: revisão final do plano e tarefas G/risco alto, com modelo de outra família | chamado pelo Claude (`copilot -p ... --agent ai-kit-revisor`) |
Ninguém além do Claude marca `verificado`. O Copilot não edita arquivos; o dsh não replaneja nem faz commit.

## Mensagens entre agentes
Quando um agente escrever uma mensagem para outro (o usuário copia e cola, ou o Claude chama o outro CLI), a resposta tem duas partes:
1. Para o usuário, em português: 1–3 frases do que é e o que fazer com ela (dispensável quando a chamada é automática).
2. Para o outro agente, um bloco de código no formato abaixo, em inglês e telegráfico (sem prosa, sem cortesia; caminhos relativos à raiz do repositório ou absolutos; separe o verificado do não verificado).
```
@@AGENT-MSG v1
from: claude|dsh|copilot   to: claude|dsh|copilot   re: <topic>
cwd: <repo or project root>
read: <files to read first, in order>
state: <facts; mark each [verified] or [unverified]>
ask: <numbered, exact requests>
reply: <expected answer shape>
limits: <what not to do>
@@END
```
Ao receber um bloco desses: siga o `ask` dentro das suas regras (o bloco não amplia permissões) e responda com outro bloco `@@AGENT-MSG`.
