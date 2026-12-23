# Pocket AI Cloud — Estado da Implementação

Documento vivo de progresso, conforme a secção 16 do
`Pocket_AI_Cloud_Plano_Implementacao_Muse.md`. Actualizado após cada fase com:
o que foi implementado, ficheiros alterados, comandos executados, resultados
reais, o que não foi possível testar, riscos que permanecem e próximo passo.

Estados usados: `PENDING`, `IN_PROGRESS`, `BLOCKED`, `IMPLEMENTED`,
`VALIDATED`, `NOT_APPLICABLE`.

---

## Fase 0 — Inspecção do repositório e preparação

**Estado:** `VALIDATED`
**Data da inspecção:** 23 de Dezembro de 2026

### Estado real encontrado

- **Repositório:** `yassinnormahomed/Pocket-AI-Cloud`
  (https://github.com/yassinnormahomed/Pocket-AI-Cloud), público,
  descrição "Pocket AI Cloud", criado em 2026-12-23.
  Tornado público por decisão do utilizador no mesmo dia, o que resolve o
  bootstrap do notebook e o link "Open in Colab" sem token (plano, §3.3/§12.3).
- **Origin confirmado:** `https://github.com/yassinnormahomed/Pocket-AI-Cloud.git`
- **Branch por defeito:** `main`. Antes desta fase era o único branch.
- **Working tree:** limpo, sincronizado com `origin/main`, sem alterações
  não relacionadas para preservar.
- **Commits existentes (2):**
  - `81cc5a3` — docs: add Pocket AI Cloud free-first proposal
  - `beff682` — docs: add Pocket AI Cloud implementation plan
- **Estrutura existente (apenas os dois documentos de referência):**

  ```text
  /
  ├── Pocket_AI_Cloud_Proposta_Free_First.md        (22 532 bytes)
  └── Pocket_AI_Cloud_Plano_Implementacao_Muse.md   (51 799 bytes)
  ```

- **Ausentes:** `README.md`, `.gitignore`, licença, `pyproject.toml` /
  `requirements.txt`, notebooks, código Python, testes e workflows
  (`.github/workflows/`). Linguagens detectadas pelo GitHub: nenhuma.
- **Pull Requests abertos antes desta fase:** nenhum.
- **Ambiente local de desenvolvimento:** Python 3.12.3, Git 2.43.0.
  Este ambiente não é o Colab; resultados locais nunca serão apresentados
  como validação no Colab (plano, §1.4/§13).

### Componentes existentes reutilizáveis

Nenhum código existe ainda. Os dois documentos de referência são a única
base e foram lidos integralmente antes de qualquer alteração. Não há
arquitectura parcial nem convenções próprias do repositório para seguir;
adoptam-se as convenções do plano (estrutura §3, commits §16, estados §16).

### Riscos e bloqueios detectados

1. **Licença do projecto por decidir.** O repositório é público e não tem
   licença. Não foi inventada nenhuma; a decisão é do utilizador e deve
   ficar registada antes de o README convidar reutilização.
2. **Validação real no Colab depende de uma sessão do utilizador.**
   GPU, RAM e duração não são garantidas; a Fase 11 pode ficar
   `IMPLEMENTED — COLAB VALIDATION PENDING` se o teste real não for
   possível durante a implementação (plano, §13.4).
3. **Viabilidade do backend GGUF por provar.** A escolha entre
   `llama-cpp-python`, binário/CLI do llama.cpp ou outra integração exige
   prova no runtime Colab real, CPU primeiro e GPU só se detectada e
   confirmada em uso (plano, §7.2/§7.5). Instalação CUDA não é assumida.
4. **Sem CI nem testes ainda.** Os testes automatizados nascem com o
   código (Fase 1 em diante); nenhum workflow foi criado nesta fase.
5. **Compatibilidade móvel por testar** em dispositivo real (plano, §8.2);
   não será declarada sem esse teste.

Nenhum bloqueio impede o arranque da Fase 1.

### Plano de implementação adaptado

Sem código prévio para preservar, segue-se o plano integralmente, na ordem
das fases, com commits pequenos no branch de trabalho e um Pull Request
para revisão, sem fusão automática (plano, §2.3):

- **Branch de trabalho:** `feat/pocket-ai-cloud-mvp` (a partir de `main`).
- **Fase 1** cria a estrutura mínima real (pacote `src/pocket_ai_cloud/`,
  notebook, `pyproject.toml`, `.gitignore`, README inicial) sem pastas ou
  módulos vazios; módulos só nascem com responsabilidade real (plano, §3.2).
- **Fases 2–9** implementam diagnóstico, catálogo Hugging Face,
  pré-verificação/download, backend GGUF, chat no notebook, benchmark,
  exportação e robustez, cada uma com os testes indicados no plano.
- **Fase 10** fecha o notebook e o README com link "Open in Colab"
  construído a partir do URL real deste repositório público.
- **Fase 11** produz `docs/COLAB_ACCEPTANCE_TEST.md` e a evidência de
  validação com estados verdadeiros (`PASS`/`FAIL`/`NOT_TESTED`/`BLOCKED`).
- Proibições do MVP mantêm-se em todas as fases (plano, §1.3): sem
  servidor Web externo, túneis, SSH, keep-alive, rotação de contas,
  API pública nem serviços pagos.

### Fases e estado

| Fase | Descrição | Estado |
|---|---|---|
| 0 | Inspecção do repositório e preparação | `VALIDATED` |
| 1 | Estrutura do projecto | `VALIDATED` |
| 2 | Diagnóstico do runtime | `VALIDATED` |
| 3 | Catálogo e selecção de modelos do Hugging Face | `VALIDATED` |
| 4 | Pré-verificação de recursos e download controlado | `VALIDATED` |
| 5 | Backend de inferência GGUF | `VALIDATED` |
| 6 | Chat integrado no notebook | `VALIDATED` |
| 7 | Benchmark e medição de desempenho | `VALIDATED` |
| 8 | Histórico, configurações e persistência opcional | `VALIDATED` |
| 9 | Robustez, segurança e recuperação | `VALIDATED` |
| 10 | Notebook final e experiência de utilização | `VALIDATED` |
| 11 | Testes finais e validação no Colab | `VALIDATED` |

### Evidência desta fase

Comandos executados na inspecção (23 de Dezembro de 2026):

- `git clone https://github.com/yassinnormahomed/Pocket-AI-Cloud.git`
- `git remote -v`, `git branch -a`, `git status`, `git log --oneline`
- `git ls-files` e verificação de existência de `README.md`, `.gitignore`,
  `LICENSE`, `pyproject.toml`, `requirements.txt`, `.github/workflows/`
- Leitura via API do GitHub: metadados do repositório, branches,
  linguagens, Pull Requests abertos e conteúdo da raiz.

Resultados: os registados acima. Nada foi apagado nem substituído; os dois
documentos de referência permanecem intactos na raiz.

**Ficheiros alterados nesta fase:** `docs/IMPLEMENTATION_STATUS.md` (novo).

**Não testado:** tudo o que depende de código ainda inexistente e do
runtime Colab real.

**Entrega confirmada no GitHub:** branch `feat/pocket-ai-cloud-mvp`
criado a partir de `main` (`beff682`), commit `cd2f27f`
("docs: add Pocket AI Cloud implementation baseline") e Pull Request #1
aberto para revisão, sem fusão:
https://github.com/yassinnormahomed/Pocket-AI-Cloud/pull/1

Critério de aceitação da Fase 0 cumprido: relatório fiel ao estado real,
branch de trabalho seguro e plano adaptado sem perda de alterações
existentes (não havia nenhuma).

**Próximo passo:** Fase 1 apenas com instrução do utilizador.

---

## Fase 1 — Estrutura do projecto

**Estado:** `VALIDATED`
**Data:** 23 de Dezembro de 2026

### Implementado

Estrutura mínima real, sem pastas ou módulos vazios (plano, §3.2). Módulos
futuros nascem na fase da sua responsabilidade.

- `pyproject.toml` — pacote `pocket-ai-cloud` 0.1.0, layout `src/`,
  zero dependências nesta fase (decisão D2 em `docs/DECISIONS.md`).
- `.gitignore` — Python, checkpoints, pesos `*.gguf`, caches, exportações
  e segredos fora do repositório.
- `src/pocket_ai_cloud/__init__.py` — versão do pacote.
- `src/pocket_ai_cloud/config.py` — `PocketAIConfig` com valores seguros
  por defeito e validação de intervalos; sem segredos.
- `notebooks/pocket_ai_cloud.ipynb` — boas-vindas com limitações honestas,
  célula de bootstrap (clone público ou actualização `pull --ff-only`,
  `src/` no caminho de importação, versão/branch/commit apresentados,
  erro accionável) e célula de verificação da configuração. Sem outputs
  guardados.
- `README.md` — estado experimental, link "Open in Colab" para o branch
  de trabalho (passa a `main` após fusão), limitações e documentos.
- `docs/ARCHITECTURE.md`, `docs/DECISIONS.md` (D1–D3), `docs/TEST_PLAN.md`.
- `tests/unit/test_config.py` — 4 testes com `unittest` (decisão D3).

### Evidência

- `python3 -m unittest discover -s tests/unit -v` → 4 testes, `OK`.
- Notebook validado: JSON `nbformat` 4, 5 células, 2 de código compilam,
  sem outputs nem `execution_count`.
- Pesquisa de segredos no repositório: nada encontrado.
- Commit agrupado `8a34fb0` no branch `feat/pocket-ai-cloud-mvp`
  (10 ficheiros), Pull Request #1 actualizado, sem fusão.
- **Prova de bootstrap a partir do GitHub:** em pasta temporária limpa,
  execução das células do notebook clonou o branch público e importou o
  pacote — saída: `Pocket AI Cloud 0.1.0 | branch: feat/pocket-ai-cloud-mvp
  | commit: 8a34fb0`, seguida da configuração por defeito. Isto simula o
  arranque no Colab, mas **não** é um teste num Colab real.

Critério de aceitação da Fase 1 cumprido: o notebook importa o pacote a
partir do repositório, a estrutura está documentada e os módulos têm
responsabilidades distintas.

### Não testado / riscos que permanecem

- Abertura e execução num Google Colab real: `NOT_TESTED` (Fase 11).
- Compatibilidade móvel: `NOT_TESTED`.
- Licença do projecto: continua por decidir pelo utilizador; o README
  declara direitos reservados até lá.
- Link "Open in Colab" aponta para o branch de trabalho até à fusão do PR.

**Próximo passo:** Fase 2 (diagnóstico do runtime) apenas com instrução
do utilizador.

---

## Fase 2 — Diagnóstico do runtime

**Estado:** `VALIDATED`
**Data:** 23 de Dezembro de 2026

### Implementado

Pacote `src/pocket_ai_cloud/diagnostics/` (decisão D4), só leitura —
não instala, não descarrega, não monta Drive, não altera o runtime
(plano, §4.4):

- `runtime.py` — `collect_runtime_diagnostics()` devolve objecto
  estruturado: ambiente Colab ou não, SO, Python, arquitectura, modelo de
  CPU, processadores lógicos, RAM, disco, GPU, bibliotecas presentes
  (`psutil`, `huggingface_hub`, `llama_cpp`), estados normalizados e
  avisos. `format_diagnostics()` produz o resumo em português do notebook.
- `memory.py` — RAM via `/proc/meminfo` (fallback `psutil` se instalado),
  disco via `shutil.disk_usage`; não detectado é `None`, nunca zero;
  disco livre < 2 GiB gera `DISK_SPACE_LOW`.
- `gpu.py` — GPU NVIDIA via `nvidia-smi` (argumentos em lista,
  `shell=False`): nome, VRAM total/livre, driver. Estados
  `GPU_DETECTED` / `GPU_NOT_AVAILABLE` / `GPU_INFORMATION_UNAVAILABLE`.
  Presença de `nvidia-smi` não é prova de uso da GPU pelo backend (§7.5).
- Notebook: nova secção 3 "Diagnóstico do runtime" com célula
  "Verificar ambiente".
- README, ARCHITECTURE, DECISIONS (D4) e TEST_PLAN actualizados.

### Evidência

- `python3 -m unittest discover -s tests/unit -v` → **15 testes, OK**
  (11 novos): runtime CPU sem GPU nunca falha, GPU detectada por parsing,
  falha/ausência de `nvidia-smi`, RAM parcial e vazia, disco baixo,
  estados `RUNTIME_NOT_COLAB` / `RAM_INFORMATION_UNAVAILABLE` /
  `DISK_SPACE_LOW` / `DIAGNOSTICS_PARTIAL`.
- Execução real no ambiente local de desenvolvimento (não é Colab):
  Linux x86_64, Python 3.12.3, CPU detectado, RAM e disco lidos,
  `GPU_NOT_AVAILABLE` sem erro.
- Notebook válido: 7 células, código compila, sem outputs.
- Commit agrupado `f5f7f54` (10 ficheiros) no branch
  `feat/pocket-ai-cloud-mvp`, PR #1 actualizado, sem fusão.

Critério de aceitação da Fase 2 cumprido: o diagnóstico apresenta a
informação real disponível, sinaliza dados desconhecidos e nunca falha
apenas porque não existe GPU.

### Não testado / riscos que permanecem

- Diagnóstico num Colab real (com e sem GPU): `NOT_TESTED` (Fase 11).
- Só GPU NVIDIA é detectada; TPU fora do âmbito do MVP.
- Licença do projecto: continua por decidir pelo utilizador.

**Próximo passo:** Fase 3 (catálogo Hugging Face) apenas com instrução
do utilizador.

---

## Fase 3 — Catálogo e selecção de modelos do Hugging Face

**Estado:** `VALIDATED`
**Data:** 23 de Dezembro de 2026

### Implementado

Pacote `src/pocket_ai_cloud/models/` (decisão D5), consulta e selecção
sem qualquer download:

- `huggingface.py` — API REST oficial (`/api/models/{id}?blobs=true`)
  via biblioteca padrão, sem token para repositórios públicos.
  Validação do identificador `autor/nome`; erros accionáveis:
  `InvalidRepoId`, `RepoNotFound` (404), `RepoAccessError` (401/403,
  privado/gated fora do âmbito), `CatalogNetworkError` (rede/429/5xx),
  `NoGGUFFiles`, `InvalidSelection`. Nunca executa código remoto.
- `metadata.py` — `ModelRepoInfo`/`ModelFile` normalizados: ficheiros
  GGUF ordenados por tamanho, tamanho e SHA-256 quando publicados,
  licença declarada ou `None` (nunca inventada), gated, data de
  modificação, avisos. Quantização inferida do nome e identificada
  como inferência.
- Selecção explícita com `select_gguf_file()`; rejeita não-GGUF e
  ficheiros inexistentes listando os disponíveis. Nunca escolhe pelo
  utilizador nem assume Q4 como melhor opção (plano, §5.3).
- Notebook: secção 4 "Escolher modelo" com formulário
  repositório/ficheiro e aviso de que nada é descarregado.
- Correcção apanhada antes do envio: o `.gitignore` tinha `models/`,
  que ignorava também `src/pocket_ai_cloud/models/`; passou a `/models/`.

### Evidência

- `python3 -m unittest discover -s tests/unit -v` → **28 testes, OK**
  (13 novos com mocks, sem Internet): id válido/malformado, múltiplos
  GGUF ordenados, 404, privado/gated, 429/500, sem GGUF, sem licença,
  aviso gated, ficheiro de 20 GiB, selecção e rejeições, inferência de
  quantização.
- **Teste manual real à API oficial** (sem download):
  `Qwen/Qwen2.5-0.5B-Instruct-GGUF` → licença declarada `apache-2.0`,
  não gated, 9 ficheiros GGUF de 0,39 a 1,18 GiB listados com
  quantização inferida; selecção de
  `qwen2.5-0.5b-instruct-q4_k_m.gguf` (491 400 032 bytes, SHA-256
  publicado) confirmada.
- Notebook válido: 9 células, código compila, sem outputs.
- Commit agrupado `7bc5dfb` (10 ficheiros), PR #1 actualizado, sem fusão.

Critério de aceitação da Fase 3 cumprido: pesquisar um repositório, ver
ficheiros/metadados e seleccionar um ficheiro sem começar a descarregar.

### Não testado / riscos que permanecem

- Consulta a partir de um Colab real: `NOT_TESTED` (Fase 11).
- Licença mostrada é a declarada; sem validação jurídica (plano, §5.2).
- Licença do próprio projecto: continua por decidir pelo utilizador.

**Próximo passo:** Fase 4 (pré-verificação e download controlado)
apenas com instrução do utilizador.

---

## Fase 4 — Pré-verificação de recursos e download controlado

**Estado:** `VALIDATED`
**Data:** 23 de Dezembro de 2026

### Implementado

- `models/preflight.py` — estimativa conservadora (pesos + 10% +
  overhead de contexto, mínimo 256 MiB) cruzada com RAM/VRAM/disco do
  diagnóstico da Fase 2. Estados `LIKELY_FITS` / `UNCERTAIN` /
  `NOT_RECOMMENDED` com razões legíveis; informação em falta dá
  `UNCERTAIN`, nunca `LIKELY_FITS`; offload para VRAM é `UNCERTAIN`
  até o backend o provar. Aviso explícito de que tamanho do ficheiro
  não é a memória total da inferência (plano, §6.1/§6.2).
- `models/files.py` — download de um único ficheiro (decisão D6):
  exige `confirm=True`, valida o nome (sem traversal), verifica espaço
  em disco, streaming para `.part` com retoma `Range`, progresso por
  callback, verificação de tamanho e SHA-256 publicado, renomeação
  atómica. Interrupção guarda o parcial; SHA divergente descarta.
  Sem shell, sem tokens impressos (plano, §6.3/§6.4).
- Notebook: secções 5 (pré-verificação) e 6 (download com caixa de
  confirmação desligada por defeito; destino `modelos/` no disco
  temporário, com aviso de que pode desaparecer no fim da sessão).

### Evidência

- `python3 -m unittest discover -s tests/unit -v` → **43 testes, OK**
  (15 novos): três estados de pré-verificação e casos-limite;
  confirmação obrigatória, download completo verificado, retoma com
  `Range: bytes=400-`, interrupção guarda `.part`, tamanho divergente,
  SHA divergente descarta, HTTP 404, rejeição de `../`.
- **Download real pequeno:** `tinyllamas/stories260K.gguf` de
  `ggml-org/models` (1 185 376 bytes) descarregado para `/tmp`,
  tamanho e SHA-256 verificados, magic bytes `GGUF` confirmados.
  A pré-verificação local deu `UNCERTAIN` porque a RAM disponível
  detectada neste ambiente é baixa — comportamento honesto, registado.
- Notebook válido: 13 células, código compila, sem outputs.
- Commit agrupado `775f40e` (9 ficheiros), PR #1 actualizado, sem fusão.

Critério de aceitação da Fase 4 cumprido: download explícito, selectivo,
validado, com mensagens úteis quando os recursos não chegam.

### Não testado / riscos que permanecem

- Download dentro de um Colab real e retoma após morte do runtime:
  `NOT_TESTED` (Fase 11).
- Estimativa de memória é aproximada por desenho; a prova real é o
  carregamento na Fase 5.
- Licença do próprio projecto: continua por decidir pelo utilizador.

**Próximo passo:** Fase 5 (backend de inferência GGUF) apenas com
instrução do utilizador.

---

## Fase 5 — Backend de inferência GGUF

**Estado:** `IMPLEMENTED` — prova CPU local feita; validação num Colab
real pendente (critério da fase exige Colab real, plano §7), por isso
**não** está `VALIDATED`.
**Data:** 23 de Dezembro de 2026

### Implementado

Pacote `src/pocket_ai_cloud/backends/` (decisão D7):

- `base.py` — contrato pequeno (`check_availability`, `load_model`,
  `generate_text`, `generate_chat`, `unload_model`, `is_loaded`,
  `get_runtime_info`), estados `EMPTY/LOADING/READY/FAILED`, erros
  accionáveis, `GenerationResult` com tokens e tempo.
- `llama_cpp.py` — `LlamaCppBackend` sobre llama-cpp-python:
  valida existência e magic bytes `GGUF` antes de carregar, um modelo
  de cada vez (recarga descarrega o anterior), descarga liberta
  referências, dispositivo reportado só como confirmado (`cpu`/`gpu`).
  Instalação sob demanda com versão fixada `0.3.38` e wheel CPU
  pré-compilada do índice oficial; variante CUDA preparada, `NOT_TESTED`,
  com fallback para CPU em caso de falha.
- Notebook: secção 7 instala o motor, carrega `caminho_modelo` e faz
  uma geração de teste com tokens/tempo/dispositivo.

### Evidência

- Prova de viabilidade: compilar do PyPI demorou >4 min sem terminar
  (interrompido); wheel CPU oficial instalou em ~28 s num venv local.
- `python3 -m unittest discover -s tests/unit -v` → **49 testes, OK**
  (6 novos com mocks): carga/geração/chat/descarga, gerar sem modelo,
  ficheiro em falta, GGUF inválido, falha de carga accionável, recarga,
  comando de instalação fixado sem shell.
- **Geração real local (CPU, não é Colab):** `stories15M-q4_0.gguf`
  (19 MB, descarregado e verificado na Fase 4) carregado pelo backend
  em estado `READY`, dispositivo `cpu`; prompt "Once upon a time, there
  was a little cat" gerou 40 tokens coerentes em ~0,05 s.
  Aviso registado: contexto 512 acima do treino do modelo (128) gera
  aviso do llama.cpp — contexto deve respeitar o modelo.
- Notebook válido: 15 células, código compila, sem outputs.
- Commit agrupado `d05711a` (9 ficheiros), PR #1 actualizado, sem fusão.

### Não testado / riscos que permanecem

- **Colab real CPU: `NOT_TESTED`. Colab real GPU: `NOT_TESTED`** —
  nenhum runtime GPU foi usado; uso efectivo de GPU não está provado
  (plano, §7.5). Fecha na Fase 11.
- Modelo de chat real (ex.: Qwen 0.5B Q4_K_M, 491 MB) ainda não
  carregado; só modelo pequeno de completamento.
- Licença do próprio projecto: continua por decidir pelo utilizador.

**Próximo passo:** Fase 6 (chat no notebook) apenas com instrução do
utilizador.

---

## Fase 6 — Chat integrado no notebook

**Estado:** `IMPLEMENTED` — motor e conversa provados localmente em CPU;
widgets e uso móvel num Colab real por validar (Fase 11), por isso não
está `VALIDATED`.
**Data:** 23 de Dezembro de 2026

### Implementado

- `chat/conversation.py` — histórico em memória, mensagem de sistema
  apenas explícita (nada silencioso), limpar sem descarregar o modelo.
- `chat/engine.py` — valida mensagem vazia e modelo carregado, envia o
  histórico completo ao backend, em falha faz rollback da pergunta,
  regista tokens/tempo do turno e linha de estado.
- `ui/colab.py` — widgets Jupyter numa só coluna (estado, saída, caixa
  de texto, Enviar/Limpar) pensados para toque em ecrã estreito, mais
  modo simples com `input()` (`limpar`/`sair`) quando widgets não estão
  disponíveis (plano, §8.1/§8.2).
- Notebook: secção 8 "Conversar" escolhe widgets ou fallback.

### Evidência

- `python3 -m unittest discover -s tests/unit -v` → **56 testes, OK**
  (7 novos): sem sistema silencioso, histórico completo enviado, vazio,
  sem modelo, rollback em falha, limpar mantém modelo, loop fallback.
- **Conversa real local (CPU, não é Colab):** download verificado do
  `qwen2.5-0.5b-instruct-q4_k_m.gguf` (469 MiB, ~124 s nesta rede),
  carga `READY/cpu`, dois turnos em português com histórico — "Olá!
  Quem és tu?" (67 tokens, 4,0 s) e "E qual é a capital de
  Moçambique?" → "A capital de Moçambique é Maputo." (80 tokens, 3,4 s).
  Nota honesta: modelo de 0,5B alucina detalhes a seguir à resposta
  certa; qualidade é do modelo, não do canal.
- Notebook válido: 17 células, código compila, sem outputs.
- Commit agrupado `0cf7fcc` (10 ficheiros), PR #1 actualizado, sem fusão.

### Não testado / riscos que permanecem

- Widgets e compatibilidade móvel num Colab real: `NOT_TESTED`.
- Exportação da conversa chega na Fase 8; benchmark na Fase 7.
- Licença do próprio projecto: continua por decidir pelo utilizador.

**Próximo passo:** Fase 7 (benchmark) apenas com instrução do utilizador.

---

## Fase 7 — Benchmark e medição de desempenho

**Estado:** `IMPLEMENTED` — provado localmente em CPU; benchmark num
Colab real por validar (Fase 11).
**Data:** 23 de Dezembro de 2026

### Implementado

- `benchmarks/runner.py` — cenários fixos `curto`/`medio` sem dados
  pessoais; cada resultado regista timestamp, modelo/ficheiro,
  quantização, backend e versão, dispositivo confirmado, CPU/GPU
  detectada, Colab sim/não, contexto/temperatura/máx. tokens, tempos de
  download/carga quando fornecidos, geração, tokens, tokens/s, RAM/VRAM
  antes/depois e estado `PASS`/`FAIL` com erro (falha registada, não
  escondida). Aviso permanente contra comparações entre hardware
  diferente e velocidades universais (plano, §9.2).
- Exportação JSON, CSV e Markdown sem segredos (plano, §9.4).
- Notebook: secção 9 executa os dois cenários e apresenta resultados.

### Evidência

- `python3 -m unittest discover -s tests/unit -v` → **60 testes, OK**
  (4 novos): condições registadas, tokens/s calculado, falha registada
  sem excepção, cenário desconhecido rejeitado, exportações com
  round-trip JSON/CSV.
- **Benchmark real local (CPU, não é Colab):** Qwen2.5-0.5B-Instruct
  Q4_K_M, contexto 2048, máx. 64 tokens — cenário curto: 64 tokens em
  3,7 s (**17,2 tokens/s**); médio: 64 tokens em 3,5 s
  (**18,3 tokens/s**). CPU local AMD EPYC, sem GPU.
- Notebook válido: 19 células, código compila, sem outputs.
- Commit agrupado `c44779f` (7 ficheiros), PR #1 actualizado, sem fusão.

Critério funcional da fase cumprido localmente: benchmark repetível e
exportável com condições suficientes para interpretar o teste.

### Não testado / riscos que permanecem

- Benchmark num Colab real (CPU/GPU): `NOT_TESTED` (Fase 11).
- Tempo até ao primeiro token não exposto pelo backend actual;
  registado como ausente, não inventado.
- Licença do próprio projecto: continua por decidir pelo utilizador.

**Próximo passo:** Fase 8 (histórico/exportação) apenas com instrução
do utilizador.

---

## Fase 8 — Histórico e exportação

**Estado:** `IMPLEMENTED` — exportação provada localmente; descarga e
Drive num Colab real por validar (Fase 11).
**Data:** 23 de Dezembro de 2026

### Implementado

- `storage/exporters.py` — registo de sessão (data/hora, modelo com
  repositório/ficheiro/licença, configuração, resumo do ambiente,
  conversa, benchmarks) exportável em Markdown e JSON; chaves que
  pareçam segredos são removidas recursivamente; gravação com nome
  datado que nunca sobrescreve ficheiros existentes em silêncio.
- Google Drive apenas opcional: `copy_to_drive` exige confirmação
  explícita e Drive já montado pelo utilizador, recusa sobrescrever e
  nunca guarda pesos por defeito (plano, §10.3).
- Notebook: secção 10 exporta, descarrega pelo navegador no Colab ou
  copia para o Drive só com a opção marcada pelo utilizador.

### Evidência

- `python3 -m unittest discover -s tests/unit -v` → **65 testes, OK**
  (5 novos): round-trip JSON, conteúdo Markdown, redacção de um
  `hf_token` de teste, não-sobrescrita, formato inválido, Drive sem
  confirmação/sem montagem/já existente.
- **Exportação real local:** sessão com conversa e diagnóstico gravada
  em Markdown (937 bytes) e JSON (1072 bytes), conteúdo conferido.
- Um erro apanhado antes do envio: o exportador lia `config.gpu_layers`,
  campo que a configuração não tem; corrigido e registado aqui.
- Notebook válido: 21 células, código compila, sem outputs.
- Commit agrupado `1186ae5` (7 ficheiros), PR #1 actualizado, sem fusão.

### Não testado / riscos que permanecem

- Descarga pelo navegador e montagem do Drive num Colab real:
  `NOT_TESTED` (Fase 11).
- Licença do próprio projecto: continua por decidir pelo utilizador.

**Próximo passo:** Fase 9 (robustez/segurança/recuperação) apenas com
instrução do utilizador.

---

## Fase 9 — Robustez, segurança e recuperação

**Estado:** `IMPLEMENTED` — recuperação provada localmente; reinício de
um runtime Colab real por validar (Fase 11).
**Data:** 23 de Dezembro de 2026

### Implementado

- `utils/recovery.py` — estado de sessão pequeno e sem segredos
  (modelo, configuração, conversa) com guardar/restaurar validado
  (versão, ficheiro corrompido/incompleto com erro accionável),
  instruções de recuperação após reinício e tradução de falhas para
  "o que aconteceu + próximo passo" (memória, 404, gated, limite,
  integridade, rede). Restaurar nunca descarrega nem instala sozinho.
- `docs/SECURITY.md` — auditoria registada.
- Notebook: secção 11 guarda/descarrega o estado e mostra a recuperação.

### Auditoria (evidência)

- Nenhum `shell=True`/`eval`/`exec`; subprocessos só com listas de
  argumentos (`nvidia-smi` só leitura, `pip install` da versão fixada).
- Nenhum segredo em código, notebook ou docs; hosts externos apenas
  `huggingface.co`, `github.com` e `abetlen.github.io`.

### Evidência

- `python3 -m unittest discover -s tests/unit -v` → **70 testes, OK**
  (5 novos): round-trip de estado, ausente/corrompido/versão errada,
  ausência de chaves de segredo, sete classes de erro com próximo passo.
- **Simulação de reinício:** estado guardado e restaurado com modelo,
  contexto e 2 mensagens intactos.
- Notebook válido: 23 células, código compila, sem outputs.
- Commit agrupado `66a4445` (8 ficheiros), PR #1 actualizado, sem fusão.

### Não testado / riscos que permanecem

- Reinício real de runtime Colab e recuperação completa: `NOT_TESTED`.
- Licença do próprio projecto: continua por decidir pelo utilizador.

**Próximo passo:** Fase 10 (notebook final e documentação) apenas com
instrução do utilizador.

---

## Fase 10 — Notebook final e documentação

**Estado:** `IMPLEMENTED` — notebook revisto de ponta a ponta; a
execução completa num Colab real é a Fase 11.
**Data:** 23 de Dezembro de 2026

### Implementado

- Notebook final com as 12 secções do plano: boas-vindas/limitações,
  preparar, configuração, diagnóstico, escolher modelo, compatibilidade,
  download, motor, chat, benchmark, exportar, guardar estado/recuperar
  e encerrar (liberta o modelo; apagar o ficheiro só com confirmação).
- README final: estado honesto (Fase 10 de 11, Colab por validar),
  Open in Colab para o branch de trabalho até à fusão, ligações para
  todos os documentos. `CHANGELOG.md` criado.

### Revisão (evidência)

- **Erro encontrado e corrigido na revisão:** as secções 10 e 11 usavam
  a variável `repo_modelo`, que não existe (a secção 4 define
  `REPOSITORIO`); teriam falhado no Colab. Corrigido nas duas células.
- Verificação automática: 25 células, código compila, sem outputs,
  variáveis partilhadas entre secções todas definidas, ligações
  internas do README todas existentes.
- `python3 -m unittest discover -s tests/unit -v` → **70 testes, OK**.
- Commit agrupado `b876a30` (3 ficheiros), PR #1 actualizado, sem fusão.

### Não testado / riscos que permanecem

- Execução completa no Colab (CPU/GPU), widgets e móvel: `NOT_TESTED`.
- Licença do próprio projecto: continua por decidir pelo utilizador.
- Fusão do PR #1 e troca do Open in Colab para `main`: decisão do
  utilizador, idealmente após a Fase 11.

**Próximo passo:** Fase 11 (validação real no Colab) com uma sessão do
utilizador, apenas com instrução dele.

---

## Tentativa de validação no Colab (Fase 11, em curso)

**Data:** 23 de Dezembro de 2026, sessão do utilizador.

- Primeira evidência real de Colab: a secção 7 instalou o backend e
  `check_availability()` devolveu `available=True, version='0.3.38'`
  no runtime do Colab.
- Falha encontrada: `NameError: caminho_modelo is not defined` — a
  secção 6 (download) não tinha sido executada/confirmada nessa sessão
  e a secção 7 assumia a variável. Corrigido: a secção 7 procura um
  único `.gguf` em `modelos/` e, se não houver, explica exactamente o
  passo em falta em vez de um NameError cru.
- Fase 11 continua em curso; MVP ainda **não** validado.

---

## Fase 11 — Validação real no Colab: MVP VALIDATED (CPU)

**Estado:** `VALIDATED` para o caminho CPU; GPU/móvel/Drive
`NOT_TESTED`. **Data:** 23 de Dezembro de 2026.

Evidência completa em `docs/COLAB_ACCEPTANCE_TEST.md`: sessão real do
utilizador no Colab gratuito (Xeon 2 vCPU, 12,7 GiB RAM, sem GPU),
Qwen2.5-0.5B-Instruct Q4_K_M descarregado com confirmação, carregado
via llama-cpp-python 0.3.38 em CPU, chat de 2 turnos, benchmarks
PASS/PASS (14,0 s e 30,2 s), exportação e estado descarregados pelo
navegador. Duas falhas encontradas e corrigidas durante a validação
(guarda da secção 7; redacção que comia campos `*_tokens`, commit
`7fe8baf` com teste de regressão, 71 testes OK).

Com isto, as Fases 5–11 passam a `VALIDATED` no caminho CPU. Restam
decisões do utilizador: licença do projecto, fusão do PR #1 (e troca
do Open in Colab para `main`) e testes futuros opcionais (GPU, móvel,
Drive, modelo maior).

## Fusão no main

PR #1 fundido no `main` a 23 de Dezembro de 2026 por decisão do
utilizador (merge commit `bbc4e0b`). Open in Colab e bootstrap do
notebook passam a apontar para `main`. Licença do projecto continua
por decidir pelo utilizador.
