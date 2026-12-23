# Changelog

## Não lançado — MVP (branch `feat/pocket-ai-cloud-mvp`)

Implementado por fases a 23 de Dezembro de 2026, seguindo
`Pocket_AI_Cloud_Plano_Implementacao_Muse.md`. Estado e evidências por
fase em `docs/IMPLEMENTATION_STATUS.md`.

- Fases 0–4 `VALIDATED`: inspecção, estrutura, diagnóstico do runtime,
  catálogo GGUF do Hugging Face, pré-verificação de recursos e download
  controlado com verificação SHA-256.
- Fases 5–10 `IMPLEMENTED` (provadas localmente; validação num Colab
  real pendente na Fase 11): backend llama.cpp com instalação sob
  demanda, chat no notebook com fallback de texto, benchmark com
  condições registadas, exportação da sessão em Markdown/JSON com Drive
  opcional, recuperação de estado após reinício e notebook final de
  12 secções.
- Ainda não validado: execução completa num Google Colab real (CPU e
  GPU), widgets e uso móvel. O MVP só será declarado validado após a
  Fase 11.
