# AI.Projects.Template (manutenção do kit)

Este repositório **é o kit**. Princípio: o mínimo suficiente — uma ferramenta por função (ver `docs/decisoes.md`). Antes de adicionar algo, verifique se não duplica uma skill/agente existente ou um recurso nativo do Claude Code.

- Skills/agentes: `plugins/ai-kit/`. Scripts de skill em `skills/<nome>/scripts/`, chamados via `${CLAUDE_SKILL_DIR}`; só biblioteca padrão do Python.
- Arquivos para projetos: `kit/<perfil>/` (caminho relativo = destino). `{{PROJECT_NAME}}` em `.md` é substituído.
- Tipos de projeto: `kit/tipos/<tipo>/agents.md` e `prd.md` entram no lugar de `{{CONVENCOES_TIPO}}` (AGENTS.md) e `{{SECOES_TIPO}}` (PRD.md); `kit/tipos/<tipo>/gitignore` soma-se a `kit/core/gitignore` (sem ponto, para não valer dentro do kit). O `.gitignore` do projeto é criado uma vez; o `update` só acrescenta regras que faltam. `AGENTS.md` = como trabalhar; `PRD.md` = o produto; não misture.
- Formato do plano (`plano/plano.json`) é contrato entre `planejar`, `executar`, `verificar`, `retomar` (`estado.py`) e `kit/autonomo/`: mudou um, ajuste os outros.
- Antes de commitar: `python aikit.py validate` e um `install` numa pasta temporária.
- Versão em `VERSION`, `plugins/ai-kit/.claude-plugin/plugin.json` e `.claude-plugin/marketplace.json` + `CHANGELOG.md`.
- Conteúdo em português (BR); mensagens dos scripts sem acentos (console do Windows).
