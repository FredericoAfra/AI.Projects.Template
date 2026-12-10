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
