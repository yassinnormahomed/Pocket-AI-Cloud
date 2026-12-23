# Plano de testes — Pocket AI Cloud

Estados por caso: `PASS`, `FAIL`, `NOT_TESTED`, `BLOCKED` (plano, §13.3).
Testes locais nunca substituem o teste real no Colab (plano, §13.1).

## Automatizados (locais)

| Teste | Comando | Estado |
|---|---|---|
| Unitários de recuperação (estado round-trip, corrompido/versão, erros accionáveis) | `python3 -m unittest discover -s tests/unit -v` | ver IMPLEMENTATION_STATUS |
| Auditoria de segurança (shell/eval/segredos/hosts) | grep sobre `src/`, notebook e docs | ver `docs/SECURITY.md` |
| Unitários de exportação (redacção de segredos, não sobrescrever, Drive só com confirmação) | `python3 -m unittest discover -s tests/unit -v` | ver IMPLEMENTATION_STATUS |
| Unitários de benchmark (mocks: PASS/FAIL, tokens/s, exportações JSON/CSV/Markdown) | `python3 -m unittest discover -s tests/unit -v` | ver IMPLEMENTATION_STATUS |
| Manual local CPU: benchmark curto/médio Qwen 0.5B Q4_K_M | venv local | ver IMPLEMENTATION_STATUS |
| Unitários de chat (mocks: histórico, vazio, sem modelo, rollback em falha, limpar, fallback input) | `python3 -m unittest discover -s tests/unit -v` | ver IMPLEMENTATION_STATUS |
| Manual local CPU: conversa de 2 turnos com Qwen2.5-0.5B-Instruct Q4_K_M | venv local | ver IMPLEMENTATION_STATUS |
| Widgets/móvel num Colab real | Fase 11 | `NOT_TESTED` |
| Unitários de backend (mocks: carga/geração/descarga, GGUF inválido, falha de carga, recarga) | `python3 -m unittest discover -s tests/unit -v` | ver IMPLEMENTATION_STATUS |
| Manual local CPU: gerar 40 tokens com `stories15M-q4_0.gguf` via backend | venv local + llama-cpp-python 0.3.38 | ver IMPLEMENTATION_STATUS |
| Backend num Colab real (CPU e GPU) | Fase 11 | `NOT_TESTED` |
| Unitários de pré-verificação/download (mocks: estados, confirmação, retoma Range, interrupção, tamanho/SHA divergentes, traversal) | `python3 -m unittest discover -s tests/unit -v` | ver IMPLEMENTATION_STATUS |
| Manual real: download de `tinyllamas/stories260K.gguf` (1,18 MB) de `ggml-org/models` | script local para /tmp | ver IMPLEMENTATION_STATUS |
| Unitários de catálogo HF (mocks: id inválido, 404, privado/gated, 429, sem GGUF, sem licença, ficheiro grande, selecção) | `python3 -m unittest discover -s tests/unit -v` | ver IMPLEMENTATION_STATUS |
| Manual real: consultar `Qwen/Qwen2.5-0.5B-Instruct-GGUF` na API oficial | script local, sem download | ver IMPLEMENTATION_STATUS |
| Unitários de diagnóstico (mocks: sem GPU, com GPU, falha de nvidia-smi, RAM parcial, disco baixo) | `python3 -m unittest discover -s tests/unit -v` | ver IMPLEMENTATION_STATUS |
| Unitários de pacote/configuração | `python3 -m unittest discover -s tests/unit -v` | ver IMPLEMENTATION_STATUS |
| Notebook `.ipynb` válido (JSON + células Python compilam) | script de validação na Fase 1 | ver IMPLEMENTATION_STATUS |
| Bootstrap a partir do GitHub (clone público + importação) | simulação local em pasta temporária | ver IMPLEMENTATION_STATUS |

## Manuais no Colab real

Definidos na Fase 11 em `docs/COLAB_ACCEPTANCE_TEST.md` (ainda não existe).
Até lá, qualquer comportamento no Colab é `NOT_TESTED`, incluindo a
abertura do notebook pelo link do README e a compatibilidade móvel.

## Por fase

Cada fase acrescenta aqui os testes exigidos pela sua secção do plano
(diagnóstico §4.5, catálogo §5.5, download §6.5, backend §7.6, chat §8.6,
falhas §11.4), com fixtures/mocks para não depender da Internet nos
testes unitários.
