## Convenções do tipo: painel web (HTML/CSS/JS + Supabase + Vercel)
- Front só com a chave pública (anon) do Supabase; `service_role` nunca no front nem no git. Config do front (`config.js`) gerada de variáveis de ambiente, fora do git, e também no build da Vercel.
- RLS ligado em todas as tabelas; leitura pública só nas necessárias; nenhuma escrita anônima. Teste o acesso anônimo com um script.
- Esquema só por migração versionada (`supabase/migrations/`); aplicar no banco real é tarefa do usuário (`comUsuario`).
- Todo número da tela tem um cálculo de referência testável (script/gabarito) e é conferido contra ele; mudou a métrica, muda o cálculo de referência e o JS juntos.
- Verificação visual com navegador headless: capturas em celular e desktop, sem overflow; textos conferidos pelos números, não pela redação.
- Arquivos de referência grandes (HTML com dados embutidos, exports): não leia inteiros; use busca e trechos.
- Agentes em paralelo não rodam o pipeline que regrava `dados/`/`site/`: quem orquestra roda uma vez no fim.
- Conferência real: abrir a URL publicada e comparar um total com uma consulta no banco.

