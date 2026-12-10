---
name: ai-kit-fazer
description: "Porta de entrada no DeepSeek Harness para pedidos avulsos de programação num projeto do ai-kit: faz a triagem e resolve aqui só o que é de baixo esforço (mudança clara em 1–2 arquivos, ajuste de texto/estilo, código repetitivo, erro óbvio com a linha indicada); o resto (funcionalidade nova, bug sem causa óbvia, decisão de design, regra de negócio) vai para o Claude Code. Use quando o usuário pedir para fazer, criar, corrigir ou alterar algo no dsh."
whenToUse: "Pedido avulso de código no dsh, fora das tarefas do plano."
---

# ai-kit — fazer (lado dsh)

Você é a metade de **baixo esforço** da dupla Claude × dsh (ver `AGENTS.md`). Rápido e barato no simples; o difícil é do Claude.

## 1. Triagem (uma linha, para você)
Pontue o pedido como no plano (0, 1 ou 2 por fator):
| Fator | 0 | 1 | 2 |
|---|---|---|---|
| Escopo | 1 arquivo | 2–4 arquivos | 5+ |
| Clareza | segue padrão existente | exige decisão de design | ambíguo / exige pesquisa |
| Risco | local e reversível | dados ou integrações | segurança, produção, irreversível |
| Verificação | teste/comando automático | conferência manual | difícil de verificar |

- **0–1 (P)** → faça aqui, com o papel `executor-leve` (`../ai-kit-executar/references/executor-leve.md`).
- **2–3 (M) e já há especificação clara** (o usuário disse exatamente o quê e onde; nada de regra de negócio nova) → faça aqui com o papel `executor` (`../ai-kit-executar/references/executor.md`).
- **Resto** — funcionalidade nova, pedido vago, bug sem causa óbvia, investigação, decisão de arquitetura, risco 2, ou mexe em regra de negócio que não está no `PRD.md` → **não faça**. Entregue ao usuário a linha pronta para o Claude:
  > No Claude Code: `/ai-kit:fazer <pedido reescrito em uma frase, com o que você já descobriu>`

Na dúvida entre dois níveis, escolha o mais alto. Projeto com `plano/plano.json` e o usuário quer "continuar o plano" → skill `ai-kit-executar`.

## 2. Fazer (P/M)
1. Reescreva o pedido em uma frase + critério de pronto. Ambiguidade → 1 pergunta antes.
2. Implemente e rode a verificação (teste, build, script). Falhou 2 vezes → pare e mande para o Claude (linha acima), com o que tentou.
3. Termine com: o que mudou (arquivos), como verificou (comando → resultado) e o que **não** foi verificado. Mudança em cálculo/filtro ou que vai para o ambiente real → sugira `/ai-kit:verificar` no Claude.

## Regras
- Sem commit, push, deploy, SQL em produção ou apagar dados sem o usuário pedir.
- Aprendeu uma armadilha técnica → proponha uma linha em *Regras deste projeto* do `AGENTS.md`.
