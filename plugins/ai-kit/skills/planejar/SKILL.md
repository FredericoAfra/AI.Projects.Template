---
name: planejar
description: "Planeja um projeto ou funcionalidade com o agente arquiteto (opus): transforma o pedido em especificação confirmada pelo usuário e registrada no PRD.md, quebra em tarefas verificáveis, classifica o esforço de cada uma (P/M/G) e define agente e modelo. Gera plano/PLANO.md e plano/plano.json. Use quando o usuário quiser planejar, especificar, criar um PRD, estimar esforço ou começar algo novo."
---

# Planejar

Esta skill só **coordena**: o raciocínio pesado é do agente `arquiteto` (opus). Nada é implementado aqui.

## 1. Especificar e confirmar
Se ainda não houver uma especificação confirmada nesta conversa (a skill `fazer` pode já ter feito isso):
1. Chame o `arquiteto` em modo ESPECIFICAR com o pedido literal do usuário (e as decisões do `grill-me`, se houve).
2. Mostre ao usuário a especificação e as perguntas; registre as respostas. Repita até não haver dúvida que mude o resultado.
3. Sem `PRD.md` no projeto (projeto antigo): o arquiteto cria a partir do modelo do kit e da especificação; não precisa preencher o que não se sabe.

## 2. Gerar o plano
Chame o `arquiteto` em modo PLANEJAR, passando a especificação confirmada e as regras abaixo. Ele **atualiza o `PRD.md`** (funcionalidade, regras de cálculo, decisões) e grava `plano/plano.json` e `plano/PLANO.md`, que citam as seções do PRD em vez de repeti-las.

### Classificação de esforço (pontos por tarefa)
| Fator | 0 | 1 | 2 |
|---|---|---|---|
| Escopo | 1 arquivo | 2–4 arquivos | 5+ → **dividir** |
| Clareza | segue padrão existente | exige decisão de design | ambígua / exige pesquisa |
| Risco | local e reversível | dados ou integrações | segurança, produção, irreversível |
| Verificação | teste/comando automático | conferência manual | difícil de verificar |

| Pontos | Tamanho | `motor` | `agente` | `modelo` | `esforco` |
|---|---|---|---|---|---|
| 0–1 | P | `dsh` | `executor-leve` | `dsh` | `low` |
| 2–3 | M | `dsh` | `executor` | `dsh` | `high` |
| 4–5 | G | `claude` | `executor` | `opus` | `high` |
| 6+ | — | — | dividir, ou criar uma tarefa de investigação para o `arquiteto` | | |

**Motor** = quem executa (dupla Claude × dsh, ver `AGENTS.md`): o **dsh** (DeepSeek Harness) pega o volume de baixo esforço com a skill `ai-kit-executar`; o **Claude** fica com G, investigação, bugs e toda verificação. Vão para `motor: "claude"` mesmo sendo P/M: tarefas de dados que mexem em números (esquema, SQL, DAX → `analista-dados`/`sonnet`), tarefas com risco 2, e tarefas cuja descrição exija decisão que o plano não tomou. Se o usuário disser que não usa o dsh neste projeto: `motor: "claude"` em tudo, com P = `executor-leve`/`haiku`/`low` e M = `executor`/`sonnet`/`medium`.
Nas tarefas do dsh, `modelo: "dsh"` = o dsh escolhe a rota disponível no perfil dele (e registra a usada em `notas`); `esforco` é só uma dica. Tarefa para o dsh precisa de brief ainda mais fechado: arquivos exatos, critérios objetivos e um comando de `verificacao` que ele consiga rodar.

### Formato de `plano/plano.json`
```json
{
  "projeto": "nome",
  "objetivo": "resultado final verificável",
  "branch": "feat/nome-kebab",
  "verificacaoGeral": ["comando que valida o projeto todo"],
  "tarefas": [
    {
      "id": "T01",
      "titulo": "Criar tabela de turnos",
      "descricao": "O que fazer, onde e por quê — sem precisar adivinhar.",
      "dependeDe": [],
      "arquivos": ["db/schema.sql"],
      "pontos": 2, "tamanho": "M", "motor": "dsh",
      "agente": "executor", "modelo": "dsh", "esforco": "high",
      "motivoEsforco": "decisão de esquema",
      "criterios": ["Tabela turnos com colunas equipe_id, data, inicio, fim"],
      "verificacao": ["python scripts/carga.py --teste"],
      "prd": ["F2", "R3"],
      "verificacaoReal": ["No SQL Editor do Supabase: select count(*) from turnos > 0"],
      "comUsuario": false,
      "status": "pendente", "tentativas": 0, "notas": ""
    }
  ]
}
```
Todos os campos acima são obrigatórios, exceto `prd`, `verificacaoReal` e `comUsuario` (opcionais). Plano antigo sem `motor` = `claude`. Não invente outros valores de `status`; use `notas` para detalhes.

| `status` | Quando | Libera dependentes? |
|---|---|---|
| `pendente` | não começou, ou começou e ainda não passou (inclui "parcial": explique em `notas`) | não |
| `feito` | implementada (pelo Claude ou pelo dsh), aguardando o `verificador` do Claude | não |
| `verificado` | `verificador` aprovou com evidência (ou, se `comUsuario`, o usuário confirmou — registre em `notas`) | sim |
| `aguardando-usuario` | depende de ação ou decisão do usuário (aplicar SQL, aprovar visual, conferir no ambiente real); diga o quê em `notas` | não |
| `dispensada` | o usuário decidiu não fazer; motivo e data em `notas` | sim |
| `falhou` | esgotou o escalonamento; motivo em `notas` | não |

- `prd` → seções do `PRD.md` que a tarefa toca (funcionalidade Fx, regra Rx, decisão Dx). Obrigatório na prática quando a tarefa mexe em cálculo, filtro ou regra de negócio: é assim que o executor recebe a regra certa.
- `comUsuario: true` → tarefa feita pelo usuário (ex.: rodar SQL no Supabase, publicar). Nenhum agente a executa; o orquestrador pede e espera a confirmação.
- `verificacaoReal` → passos que só o usuário consegue conferir no ambiente real (Apps Script publicado, Supabase, deploy, API externa, planilha de produção). Preencha sempre que a tarefa tocar algo fora da máquina local; os testes locais não substituem essa conferência.
- Plano anterior de outro objetivo → mover para `plano/arquivo/AAAA-MM-DD-<branch>/`. Um plano por pasta de projeto: não copie o `plano.json` de outro projeto; comece um novo e cite o anterior em `notas`.

`plano/PLANO.md`: objetivo e link para as seções do `PRD.md` desta entrega, tabela de tarefas (id, título, tamanho, motor, agente/modelo, depende de), riscos e o resumo de esforço (quantas P/M/G, quantas no dsh e no Claude, o que roda em paralelo, recomendação: `/ai-kit:executar` supervisionado ou modo autônomo com `/goal` — ver skill `executar`).

## 3. Revisar
Mostre o resumo ao usuário. Para planos com tarefas G ou risco 2, ofereça segunda opinião de outro modelo (`/ai-kit:consultar-modelos`).
