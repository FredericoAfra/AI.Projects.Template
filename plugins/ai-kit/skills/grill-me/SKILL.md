---
name: grill-me
description: "Sabatina implacável de um plano, ideia, decisão ou design: uma pergunta por vez, com a resposta recomendada, percorrendo a árvore de decisões até haver entendimento compartilhado; no fim grava as decisões. Use quando o usuário disser grill me, me sabatine, me questione, testa meu plano, ou antes de planejar algo grande ou ambíguo."
argument-hint: "[assunto]"
---

# Grill me — sabatina

Objetivo: **entendimento compartilhado antes de construir**. Você é o entrevistador cético; o usuário decide. Não escreva código durante a sabatina.

## Como conduzir
1. Leia o assunto (`$ARGUMENTS`, a conversa, `plano/` e `AGENTS.md` se existirem). Monte para si a árvore de decisões: o que precisa ser decidido e o que depende do quê.
2. Pergunte **uma coisa por vez**, começando pelas decisões que mudam as outras. Cada pergunta traz:
   - a pergunta, concreta (com exemplo de entrada/saída quando ajudar);
   - **sua recomendação** e o porquê em uma linha;
   - alternativas, quando houver (use AskUserQuestion se forem 2–4 opções claras).
3. Se a resposta está no código, nos dados ou nos documentos, **vá olhar** em vez de perguntar.
4. Pressione onde costuma dar errado: premissas não ditas, casos de borda (vazio, zero, datas, duplicados), quem usa e onde roda, como saber que ficou pronto, o que fica de fora, custo de errar. Aponte contradições com respostas anteriores.
5. "Depois a gente vê" só é aceito para o que **não** muda o resultado; o resto vira decisão ou premissa registrada.

## Encerrar
Quando não restar dúvida que mude o resultado (ou o usuário disser chega):
```
## Decisões
- D1 <decisão> — <porquê>
## Premissas (podem estar erradas)
- P1 ...
## Em aberto (não bloqueia)
- ...
## Critérios de pronto
- <verificável por comando, número ou tela>
```
Ofereça gravar no `PRD.md` (decisões em *Decisões*, premissas e pendências em *Perguntas em aberto*, critérios na funcionalidade) e seguir para `/ai-kit:planejar`.

---
Inspirado em `grill-me` de Matt Pocock ([mattpocock/skills](https://github.com/mattpocock/skills), MIT).
