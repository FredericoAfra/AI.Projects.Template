## Convenções do tipo: automação em Python (scripts, bots, relatórios, Agendador do Windows)
- Ambiente em `.venv` + `requirements.txt`; comandos com `.venv\Scripts\python.exe`. Só bibliotecas necessárias.
- Toda configuração num arquivo (`config.toml`); segredos só no `.env`. Nunca logue token, senha ou chat_id; segredo em URL: levante o erro fora do `except` (`raise ... from None` não limpa o `__context__`).
- Falha em qualquer etapa = nada é enviado, o administrador é notificado e o erro vai para `logs/`.
- Toda ação com efeito externo (enviar mensagem, gravar arquivo compartilhado, apagar) tem modo de teste/simulação (`--simular`, `executar-teste.bat`).
- Arquivos publicados (planilha, PNG) são gerados em temporário e trocados no fim (duas fases); execução com trava que tenha dono, para não rodar duas vezes.
- Testes com `pytest`; teste também o caminho real (log, arquivo, integração) sem mock quando der: monkeypatch pode esconder defeito de integração.
- PowerShell chamado pelo Python: passe argumentos como lista (sem montar string), cuidado com aspas curvas e caminhos do OneDrive (arquivo pode estar travado).
- Agendamento por script versionado (`agendar.py --simular | --listar | --remover`), nunca configurado à mão.
- Bots com navegador (Playwright): seletores em configuração, perfil próprio do bot, sessão preparada pelo usuário.
- Conferência real: uma execução de teste no horário/ambiente de produção, conferindo a mensagem/arquivo recebido.

