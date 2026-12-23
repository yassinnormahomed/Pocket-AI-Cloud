# Pocket AI Cloud

Ferramenta pessoal, **notebook-first**, para experimentar e executar modelos
públicos GGUF usando o runtime temporário do **Google Colab gratuito** —
sem pagar por GPU, alojamento, APIs comerciais ou subscrições, e sem
transformar o Colab gratuito num servidor (sem Gradio/Streamlit/FastAPI
expostos, túneis, SSH ou mecanismos para contornar limites).

## Estado

**Experimental — Fase 9 de 11.** Estrutura, bootstrap, diagnóstico,
catálogo GGUF, pré-verificação, download controlado e backend
llama.cpp (CPU provado localmente; Colab real por validar na Fase 11)
funcionais, com chat, benchmark, exportação e recuperação de estado;
notebook final e validação no Colab chegam nas fases seguintes. Estado detalhado e evidências em
[`docs/IMPLEMENTATION_STATUS.md`](docs/IMPLEMENTATION_STATUS.md).

## Abrir no Colab (branch de trabalho)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/yassinnormahomed/Pocket-AI-Cloud/blob/feat/pocket-ai-cloud-mvp/notebooks/pocket_ai_cloud.ipynb)

O link acima aponta para o branch de trabalho `feat/pocket-ai-cloud-mvp`
enquanto o Pull Request não for fundido; depois da fusão passa a apontar
para `main`.

A GPU do Colab gratuito **não é garantida**, o hardware varia por sessão e
o runtime é temporário: ficheiros guardados apenas no disco da sessão
podem desaparecer quando ela termina.

## Documentos de referência

- [`Pocket_AI_Cloud_Proposta_Free_First.md`](Pocket_AI_Cloud_Proposta_Free_First.md) — proposta e princípios.
- [`Pocket_AI_Cloud_Plano_Implementacao_Muse.md`](Pocket_AI_Cloud_Plano_Implementacao_Muse.md) — plano de implementação por fases.
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — arquitectura e responsabilidades.
- [`docs/DECISIONS.md`](docs/DECISIONS.md) — decisões técnicas registadas.
- [`docs/TEST_PLAN.md`](docs/TEST_PLAN.md) — plano de testes.

## Desenvolvimento local

```bash
python3 -m unittest discover -s tests/unit -v
```

## Licença

Por decidir pelo autor. Até lá, todos os direitos reservados.
