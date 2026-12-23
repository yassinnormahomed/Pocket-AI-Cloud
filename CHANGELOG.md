# Changelog

## MVP (fundido no `main`, PR #1)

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
- Fase 11: **MVP validado em CPU** numa sessão real do Colab gratuito
  (23 de Dezembro de 2026; ver `docs/COLAB_ACCEPTANCE_TEST.md`). GPU,
  uso móvel e Drive continuam `NOT_TESTED`.

## Correcções pós-auditoria (branch `fix/audit-p1-p2`)

Achados A1–A16 das auditorias técnicas de 23 de Dezembro de 2026:
restauração de estado no notebook, opção GPU explícita (validação em
GPU real pendente), gestão de contexto no chat, exportação sem
benchmark, divergência modelo escolhido/carregado travada, células
idempotentes, download com `.part` completo, pré-verificação mais
estrita com travão no download, escape HTML, CI leve e docs alinhadas.
