# Teste de aceitação no Google Colab — Fase 11

Execução real pelo utilizador a **23 de Dezembro de 2026**, notebook
aberto pelo link Open in Colab do branch `feat/pocket-ai-cloud-mvp`,
secções executadas por ordem. Evidência: exportação de sessão e estado
gerados pelo próprio notebook nessa sessão
(`pocket-ai-cloud-sessao-20261223-091107.json`,
`pocket-ai-cloud-estado.json`), conferidos pela implementadora.

## Ambiente detectado (diagnóstico da sessão)

- Google Colab, Linux 6.6.159+, Python 3.13.18, x86_64
- CPU Intel Xeon @ 2.20 GHz, 2 processadores lógicos
- RAM 11,6 GiB disponível de 12,7 GiB; disco temporário 107,5 GiB livres
- GPU: não detectada (`GPU_NOT_AVAILABLE`) — caminho CPU
- Bibliotecas: psutil, huggingface_hub e llama_cpp presentes

## Resultados por secção

| Secção | Resultado |
|---|---|
| 1–3 Preparar/configuração/diagnóstico | PASS (ambiente acima) |
| 4–5 Escolher modelo/compatibilidade | PASS (Qwen2.5-0.5B-Instruct-GGUF, Q4_K_M, licença apache-2.0) |
| 6 Download controlado | PASS após confirmação explícita |
| 7 Motor + carga | PASS (`llama-cpp-python 0.3.38`, dispositivo cpu) |
| 8 Chat | PASS (2 turnos com histórico) |
| 9 Benchmark | PASS/PASS (curto 14,0 s; médio 30,2 s, contexto 4096) |
| 10 Exportar sessão | PASS (JSON descarregado pelo navegador) |
| 11 Guardar estado | PASS (estado JSON descarregado) |
| 12 Encerrar | executado pelo utilizador sem erro reportado |

## Falhas encontradas e corrigidas durante a validação

1. Secção 7 dava `NameError: caminho_modelo` quando o download da
   secção 6 ainda não tinha sido confirmado. Corrigido com guarda e
   mensagem accionável (commit `a169417`).
2. A redacção de segredos removia campos legítimos com "token" no nome
   (`max_output_tokens`, `prompt_tokens`, `completion_tokens`,
   `tokens_per_second`), por isso a exportação desta sessão não traz
   contagens de tokens. Corrigido com teste de regressão; a próxima
   exportação já os inclui.

## Veredicto

**MVP VALIDATED em CPU no Colab gratuito**: um modelo GGUF pequeno foi
escolhido, pré-verificado, descarregado com confirmação, carregado via
llama.cpp, conversou no notebook, foi medido e exportado — custo zero,
sem servidor nem contornar limites.

Continuam `NOT_TESTED`: runtime com GPU (variante CUDA preparada, não
declarada funcional), compatibilidade móvel e montagem do Google Drive.

## Modelo maior: Qwen2.5-3B-Instruct Q4_K_M (mesma sessão, CPU)

Teste adicional do utilizador a 23 de Dezembro de 2026, trocando apenas
`REPOSITORIO`/`FICHEIRO` na secção 4 (ficheiro de 1,96 GiB, licença
"other" da Qwen):

- Chat em português correcto e directo ("A capital de Moçambique é
  Maputo."), sem os desvios de língua do 0,5B.
- Pergunta de desempenho (contas + instruções): acertou duas vezes o
  cálculo completo — 595 MT, desconto 89,25 MT, a pagar 505,75 MT,
  troco **494,25 MT** — em exactamente 4 frases terminadas com FIM.
- Benchmarks PASS/PASS no mesmo Xeon de 2 vCPUs: curto 62 tokens em
  21,3 s e médio 185 tokens em 63,5 s — **2,9 tokens/s** consistentes
  nos dois cenários (0,5B: 14,0 s e 30,2 s nos mesmos cenários). No
  chat, as respostas longas correram a ~2,4–2,5 tokens/s. Qualidade
  claramente superior em troca da velocidade.
- As contagens de tokens continuam ausentes nesta exportação porque a
  sessão tinha clonado o código antes da correcção da redacção;
  sessões novas já as incluem.
