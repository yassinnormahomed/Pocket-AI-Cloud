# Decisões técnicas — Pocket AI Cloud

Registo conforme o plano, §15.1: problema, decisão, alternativas, razão,
limitações, data e fase.

## D1 — Repositório público para bootstrap sem token

- **Problema:** o notebook aberto a partir do GitHub precisa de obter o
  código no runtime do Colab; repositório privado exigiria token manual.
- **Decisão:** tornar `yassinnormahomed/Pocket-AI-Cloud` público
  (decisão do utilizador, 23 de Dezembro de 2026).
- **Alternativas:** token manual sem persistir; notebook autónomo com
  todo o código em células.
- **Razão:** bootstrap simples e reproduzível, link "Open in Colab"
  directo, auditoria externa fácil.
- **Limitações:** todo o código e documentação são visíveis; nunca
  guardar segredos no repositório (reforçado pelo `.gitignore`).
- **Data/fase:** 2026-12-23, Fase 0.

## D2 — `pyproject.toml` com setuptools, zero dependências na Fase 1

- **Problema:** definir o pacote sem impor instalações pesadas no arranque
  do notebook (plano, §7.3: dependências pesadas só sob demanda).
- **Decisão:** `pyproject.toml` mínimo (setuptools, layout `src/`),
  `dependencies = []`; o bootstrap usa apenas `git` + `sys.path`.
- **Alternativas:** `requirements.txt`; instalar o pacote com `pip -e .`
  no bootstrap.
- **Razão:** importação rápida e sem rede extra além do clone; dependências
  reais (Hugging Face, backend GGUF) entram nas fases que as usam, com
  versões fixadas após teste.
- **Limitações:** fora do notebook, quem clonar precisa de `PYTHONPATH=src`
  ou `pip install -e .`.
- **Data/fase:** 2026-12-23, Fase 1.

## D3 — Testes com `unittest` da biblioteca padrão

- **Problema:** testar sem acrescentar dependências de desenvolvimento.
- **Decisão:** `unittest` + descoberta em `tests/unit/`.
- **Alternativas:** pytest.
- **Razão:** custo zero, corre em qualquer Python ≥3.10, incluindo Colab.
- **Limitações:** menos conveniências que pytest; reavaliar se a suite crescer.
- **Data/fase:** 2026-12-23, Fase 1.

## D4 — Diagnóstico só com biblioteca padrão, `psutil` opcional

- **Problema:** detectar CPU/RAM/disco/GPU sem instalar dependências no
  arranque nem falhar quando faltam ferramentas (plano, §4.2/§4.4).
- **Decisão:** `/proc/meminfo` + `/proc/cpuinfo` + `shutil.disk_usage` +
  `nvidia-smi` (subprocesso com lista de argumentos, `shell=False`);
  `psutil` só complementa se já estiver instalado. Valor não detectado é
  `None` com estado normalizado, nunca zero.
- **Alternativas:** depender de `psutil`; usar `torch.cuda` para GPU.
- **Razão:** custo zero, sem instalação, funciona com e sem GPU; presença
  de `nvidia-smi` não é tratada como prova de uso da GPU pelo backend.
- **Limitações:** `/proc` é Linux (o Colab é Linux); fora dele, RAM pode
  ficar indisponível sem `psutil`. Só GPU NVIDIA é detectada.
- **Data/fase:** 2026-12-23, Fase 2.

## D5 — Catálogo Hugging Face via API REST oficial, sem biblioteca nova

- **Problema:** consultar repositórios e ficheiros GGUF com tamanho e
  licença antes de qualquer download (plano, §5), sem instalar
  dependências pesadas no arranque.
- **Decisão:** API REST oficial documentada
  (`GET /api/models/{id}?blobs=true`) com `urllib` da biblioteca padrão,
  sem token para repositórios públicos; fetcher injectável para testes
  com mocks. A biblioteca `huggingface_hub` fica para a Fase 4 se o
  download com retoma/cache a justificar.
- **Alternativas:** instalar `huggingface_hub` já na Fase 3.
- **Razão:** zero dependências, resposta verificada ao vivo num
  repositório real, erros HTTP traduzidos em mensagens accionáveis.
- **Limitações:** repositórios privados/gated ficam fora do âmbito;
  limites de pedidos da API pública aplicam-se (HTTP 429 tratado).
- **Data/fase:** 2026-12-23, Fase 3.

## D6 — Download com biblioteca padrão, retoma Range e SHA-256

- **Problema:** descarregar só o ficheiro escolhido, com confirmação,
  retoma e verificação de integridade, sem dependências pesadas (§6.3).
- **Decisão:** `urllib` em streaming para ficheiro `.part`, retoma com
  cabeçalho `Range` (HTTP 206), verificação de tamanho e SHA-256
  publicado, renomeação atómica no fim. `huggingface_hub` continua por
  instalar; só entra se uma necessidade real o justificar.
- **Alternativas:** `huggingface_hub.hf_hub_download` com cache própria.
- **Razão:** controlo total do destino (disco temporário), zero
  dependências, comportamento testável com mocks e provado num download
  real pequeno.
- **Limitações:** sem downloads paralelos por chunks; retoma depende de
  o servidor honrar `Range` (se responder 200, recomeça do zero).
- **Data/fase:** 2026-12-23, Fase 4.

## D7 — Backend llama-cpp-python com wheel CPU pré-compilada, versão fixada

- **Problema:** executar GGUF dentro do runtime sem compilar do código
  (compilação via PyPI demorou >4 min sem terminar na prova local) e sem
  assumir GPU (plano, §7.2/§7.3).
- **Decisão:** `llama-cpp-python==0.3.38` da wheel CPU pré-compilada do
  índice oficial do projecto
  (`https://abetlen.github.io/llama-cpp-python/whl/cpu`), instalação sob
  demanda na célula do motor. Variante CUDA (`whl/cu124`) preparada mas
  `NOT_TESTED` até prova num Colab com GPU; falha GPU → caminho CPU.
- **Alternativas:** compilar do PyPI; binário llama.cpp solto; Ollama.
- **Razão:** instalação local medida em ~28 s, API Python estável
  (`Llama`, `create_chat_completion`), carga/descarga controláveis.
- **Limitações:** wheel CPU não usa GPU; contexto acima do treino do
  modelo gera aviso do llama.cpp; prova em Colab real pendente (Fase 11).
- **Data/fase:** 2026-12-23, Fase 5.
