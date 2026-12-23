# Arquitectura — Pocket AI Cloud

## Visão geral

```text
Telefone / PC (navegador)
        │  abre e executa
        ▼
Google Colab gratuito (runtime temporário, interface Jupyter)
        │  notebook/pocket_ai_cloud.ipynb (bootstrap + controlos)
        ▼
Pocket AI Core (src/pocket_ai_cloud/, Python)
        │  fases seguintes: diagnóstico → modelos HF → pré-verificação
        │  → backend GGUF (llama.cpp) → chat → benchmark → exportação
        ▼
CPU / RAM / GPU atribuídos pelo Colab nessa sessão
```

O Colab fornece a máquina temporária e a interface do notebook. O projecto
fornece o código, a organização e a experiência dentro do notebook. Não há
servidor externo, túnel nem endpoint público (plano, §1.2/§1.3).

## Estrutura actual (MVP validado + correcções de auditoria)

```text
/
├── Pocket_AI_Cloud_Proposta_Free_First.md
├── Pocket_AI_Cloud_Plano_Implementacao_Muse.md
├── README.md
├── pyproject.toml
├── .gitignore
├── notebooks/
│   └── pocket_ai_cloud.ipynb     # porta de entrada no Colab
├── src/
│   └── pocket_ai_cloud/
│       ├── __init__.py           # versão do pacote
│       ├── config.py             # valores por defeito validados, sem segredos
│       └── diagnostics/          # Fase 2: só leitura, estados normalizados
│           ├── __init__.py
│           ├── runtime.py        # collect_runtime_diagnostics()
│           ├── memory.py         # RAM (/proc/meminfo) e disco (shutil)
│           └── gpu.py            # GPU NVIDIA via nvidia-smi
│       └── models/               # Fase 3: catálogo Hugging Face, sem download
│           ├── __init__.py
│           ├── huggingface.py    # API REST oficial, erros accionáveis
│           ├── metadata.py       # metadados normalizados, sem inventar
│           ├── preflight.py      # Fase 4: estimativa conservadora
│           ├── files.py          # Fase 4: download confirmado/retoma/SHA
│       └── backends/             # Fase 5: inferência GGUF no runtime
│           ├── __init__.py
│           ├── base.py           # contrato, estados e erros
│           └── llama_cpp.py      # llama-cpp-python, instalação sob demanda
│       ├── chat/                 # Fase 6: conversa em memória + motor
│       │   ├── conversation.py
│       │   └── engine.py
│       ├── ui/                   # Fase 6: widgets do notebook + fallback
│       │   └── colab.py
│       ├── benchmarks/           # Fase 7: métricas com condições
│       │   └── runner.py
│       ├── storage/              # Fase 8: exportação da sessão
│       │   └── exporters.py
│       └── utils/                # Fase 9: recuperação e erros accionáveis
│           └── recovery.py
├── tests/
│   └── unit/
│       ├── test_config.py
│       ├── test_diagnostics.py
│       ├── test_models.py
│       ├── test_preflight_download.py
│       ├── test_backends.py
│       ├── test_chat.py
│       ├── test_benchmarks.py
│       ├── test_storage.py
│       └── test_recovery.py
└── docs/
    ├── ARCHITECTURE.md
    ├── DECISIONS.md
    ├── TEST_PLAN.md
    └── IMPLEMENTATION_STATUS.md
```

Módulos futuros (`chat/`,
`benchmarks/`, `storage/`, `ui/`, `utils/`) só nascem na fase em que tiverem
responsabilidade real — sem pastas vazias nem camadas por antecipação
(plano, §3.2). As responsabilidades previstas de cada um estão na tabela da
secção 3.1 do plano de implementação.

## Bootstrap (plano, §3.3)

A primeira célula do notebook:

1. Tenta importar `pocket_ai_cloud` (sessão já preparada).
2. Se falhar, clona o repositório público (branch configurável no
   formulário da célula) para a pasta de trabalho do runtime, ou actualiza
   o clone existente com `fetch` + `checkout` + `pull --ff-only`.
3. Coloca `src/` no caminho de importação e importa o pacote.
4. Mostra versão, branch e commit carregados.
5. Falha com mensagem accionável se não conseguir obter o código.

Sem tokens guardados no notebook: o repositório é público.
