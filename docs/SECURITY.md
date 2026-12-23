# Segurança — Pocket AI Cloud

Auditoria da Fase 9 (23 de Dezembro de 2026) sobre o código e o notebook:

- **Sem shell nem código dinâmico:** nenhum `shell=True`, `eval` ou `exec`
  em `src/` ou no notebook. Os únicos subprocessos usam listas de
  argumentos: `nvidia-smi` (diagnóstico, só leitura) e `pip install` da
  versão fixada do backend a partir do índice oficial do projecto.
- **Sem segredos:** nenhuma credencial, token ou palavra-passe no código,
  notebook ou documentação. O MVP usa apenas modelos públicos do
  Hugging Face, sem token. Exportações e estado de sessão removem
  chaves que pareçam segredos.
- **Hosts externos (3):** `huggingface.co` (catálogo e download do
  ficheiro escolhido), `github.com` (bootstrap do código) e
  `abetlen.github.io` (wheel pré-compilada oficial do llama-cpp-python).
  Nenhum outro destino; nada é enviado para fora além dos pedidos a
  estes serviços.
- **Ficheiros:** nomes validados contra path traversal, download de um
  único ficheiro escolhido com verificação de tamanho e SHA-256,
  gravações que não sobrescrevem em silêncio.
- **Sem contornar limites:** nada de keep-alive, rotação de contas,
  túneis, SSH ou servidor exposto. O Drive só é usado com acção
  explícita do utilizador.
- **Erros accionáveis:** falhas são traduzidas em "o que aconteceu +
  próximo passo" (`utils/recovery.py`), sem esconder o erro original.
