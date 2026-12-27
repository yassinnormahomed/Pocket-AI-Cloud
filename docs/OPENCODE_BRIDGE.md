# Ponte OpenCode ↔ Colab

Usa o modelo carregado no notebook `notebooks/pocket_coder_qwen27b.ipynb`
(branch `colab/coder-qwen27b`) como agente no OpenCode, no Windows.
Os 4 modelos do menu continuam disponíveis; escolhe-se um por sessão.

**Modo manual:** a cada sessão do Colab, a secção 8 gera uma chave nova,
abre o túnel e imprime URL + chave + configuração do OpenCode pronta a
colar. URL e chave mudam a cada sessão, por isso a colagem repete-se
sempre que o notebook reiniciar. Não há segredos do Colab para
configurar nem domínio fixo.

```text
Google Colab (GPU T4)
  modelo GGUF (secções 1–4) ──► servidor OpenAI-compatible (secção 8)
                                      │ 127.0.0.1:8080, chave gerada
                                      │ na sessão
                               túnel HTTPS temporário
                                      │ Cloudflare (defeito) ou ngrok
OpenCode (Windows) ──► baseURL + /v1 e apiKey colados dessa sessão
```

Um só modelo em memória: o servidor corre no mesmo processo do notebook e
reutiliza o objecto `llm` já carregado. Não se usa `llama_cpp.server` porque
ele carregaria uma segunda cópia do modelo e duplicaria a VRAM.

## Em cada sessão do Colab

1. Abre o notebook e executa as secções 1 a 4 (escolhe o modelo na
   secção 3).
2. Executa a secção 8. Por defeito usa túnel Cloudflare, sem conta. Ela
   gera a chave da sessão, arranca o servidor local, verifica a
   autenticação (sem chave dá 401, com a chave lista o modelo), abre o
   túnel e imprime URL, chave e a configuração completa do OpenCode.
3. No Windows, cola a configuração impressa em
   `%USERPROFILE%\.config\opencode\opencode.json` (global) ou num
   `opencode.json` na raiz do projecto. Se o ficheiro já existir, junta
   ou substitui só o bloco `provider` → `pocket` e o campo `model`; não
   apagues o resto. Arranca o OpenCode e confirma com `/models` que
   `pocket/pocket-coder` aparece.
4. Para desligar: secção 9, ou termina o ambiente de execução.

Reexecutar a secção 8 na mesma sessão fecha automaticamente a ponte
anterior (servidor e túnel) e abre uma nova, com URL e chave novos para
voltar a colar. Não é preciso executar a secção 9 nem reiniciar a sessão
para corrigir um arranque.

O id do modelo é sempre `pocket-coder`, qualquer que seja o modelo
carregado; o que muda entre sessões é só o `baseURL` e a `apiKey`.

O chat da secção 5 continua a funcionar. Não uses o chat e o OpenCode ao
mesmo tempo: é um modelo só e os pedidos da ponte são serializados.

Primeiro teste prudente: pede ao OpenCode para ler um ficheiro pequeno
antes de autorizar edições ou comandos.

### Túneis

- **`cloudflare` (defeito):** sem conta nem configuração. Os Quick
  Tunnels não suportam SSE, por isso a resposta pode chegar em bloco no
  fim em vez de ir aparecendo.
- **`ngrok`:** streaming a sério. Pede o authtoken gratuito da tua conta
  ngrok na própria célula, via `getpass`, a cada sessão; nunca é
  guardado no notebook nem no repositório. O URL continua temporário.

## Tool calling por modelo

- **Qwen3.8-27B** (e abliterated): template nativo com ferramentas; as
  chamadas `<tool_call>{...}</tool_call>` são convertidas para
  `tool_calls` OpenAI pela ponte.
- **Devstral Small 2 24B**: template Mistral com ferramentas;
  `[TOOL_CALLS][...]` é convertido da mesma forma. É o desenhado para
  trabalho agêntico.
- **Dolphin Mistral 24B Venice**: sem suporte fiável a ferramentas no
  template; a ponte injecta as definições no system prompt e pede blocos
  `<tool_call>`. É o menos fiável como agente — melhor para conversa.

## Limites honestos

- **NOT_TESTED numa GPU real, com o túnel real nem com o OpenCode real.**
  A ponte foi testada localmente com um modelo falso (autenticação
  401/200, `/v1/models`, chat com e sem streaming, parsing de tool calls
  Qwen/Mistral, fluxo manual completo, reexecução da secção 8 sem erro
  de porta ocupada). O comportamento dos templates reais e o desempenho
  na T4 estão por validar.
- Contexto de 8k/16k é pequeno para um agente: o OpenCode vai compactar
  muitas vezes e pedidos grandes podem falhar com erro de contexto.
- Um pedido de cada vez; a sessão do Colab pode terminar a qualquer
  momento, e aí URL e chave dessa sessão deixam de servir.
- Quem tiver o URL e a chave usa a tua GPU: nunca os partilhes nem os
  guardes no GitHub. A chave é exigida em todos os pedidos
  (`Authorization: Bearer <chave>`) e muda a cada sessão, por isso uma
  chave antiga deixa de funcionar quando a ponte reinicia.
- Modelos quantizados a Q3/Q4 e com poucos filtros podem chamar
  ferramentas mal ou responder coisas erradas. Revê antes de autorizar
  edições e comandos no OpenCode.

## Problemas frequentes

- **401 no OpenCode**: a `apiKey` do `opencode.json` não é a chave desta
  sessão (provavelmente ficou a da sessão anterior). Executa a secção 8
  e volta a colar a configuração impressa; reinicia o OpenCode.
- **Modelo não aparece / ligação recusada**: o túnel dessa sessão já
  fechou ou o `baseURL` é antigo. Confirma que a secção 8 está a correr
  e que colaste o URL dela, com `/v1` no fim e sem barra final extra.
- **Resposta só aparece no fim**: estás com o túnel Cloudflare (sem
  SSE). Muda `TUNEL` para `ngrok` na secção 8 e cola o authtoken quando
  for pedido; depois volta a colar a configuração nova.
- **`Address already in use`**: já não deve acontecer ao reexecutar a
  secção 8 — ela fecha a ponte anterior e, se a porta continuar ocupada,
  usa a seguinte e avisa. Se mesmo assim aparecer, termina o ambiente
  de execução e executa as secções por ordem.
- **Erro de contexto / inferência**: reduz o pedido, ou recarrega o
  modelo com contexto maior se couber (secção 4 tenta 16k primeiro).

## Nota: modo fixo desactivado

Existiu um modo com URL e chave fixos (domínio ngrok próprio + segredos
do Colab), para configurar o OpenCode uma única vez. Foi desactivado por
escolha do Yassin, que prefere pôr os dados manualmente a cada sessão.
Pode voltar se ele pedir; até lá, o fluxo é o manual acima e não há
segredos do Colab para manter.

## Kaggle (2× T4) com ponte externa

O notebook `notebooks/pocket_coder_kaggle.ipynb` adapta o
`pocket_coder_kaggle_opencode.ipynb` (OpenCode dentro do Kaggle, que
continua a funcionar) e acrescenta a ponte externa para o OpenCode do
Windows, no mesmo modo manual do Colab: chave gerada por sessão,
**túnel ngrok por defeito** (Cloudflare opcional), configuração
impressa para colar. Requisitos no Kaggle: conta com telefone
verificado, **Accelerator → GPU T4 x2** e **Internet → On**; importar
o notebook, executar as secções 1–4 e depois a 10 (as 5–8, OpenCode
interno, são opcionais) — a secção 10 pede o authtoken ngrok via
`getpass` (gratuito, ngrok.com → Dashboard → Your Authtoken; nunca
guardado) e imprime URL, chave e configuração.

**v2 anti-timeout (HTTP 524):** em execução real (2026-12-27) o
OpenCode no Windows recebeu HTTP 524 do Cloudflare no primeiro pedido:
o Quick Tunnel corta ~100 s sem tokens a fluir enquanto o modelo
(Q4, contexto 64k) processa o pedido pesado de arranque do OpenCode
(~7 750 tokens). A v2 resolve sem baixar o raciocínio, que fica em
nível **alto (`xhigh`) por defeito**: (1) ngrok como defeito, com
streaming real e sem o corte de ~100 s; (2) a ponte envia headers +
primeiro chunk SSE imediatamente, antes de chamar o modelo; (3)
heartbeat SSE (comentário `: heartbeat`, ignorado pelos clientes) de
10 em 10 s enquanto o modelo processa/pensa, para nenhum túnel cortar
por silêncio — protege também com Cloudflare. Ficheiro entregue:
`pocket_coder_kaggle_ponte_v2.ipynb`; no repo, o mesmo conteúdo em
`notebooks/pocket_coder_kaggle.ipynb`.

Diferenças face ao Colab: o motor é o `llama-server` (só interno,
chave interna que nunca sai) e a ponte é um proxy Python à frente dele.

A secção 2 tenta primeiro o **binário oficial pré-compilado** das
releases do llama.cpp (b13723, Ubuntu x64 CUDA 13.5:
`llama-b13723-bin-ubuntu-cuda-13.5-x64.tar.gz`, 227,6 MB, mais
`cudart-llama-b13723-bin-ubuntu-cuda-13.5-x64.tar.gz`, 444,1 MB com as
bibliotecas CUDA; SHA-256 publicados na release e verificados na
célula). O build oficial inclui PTX `75-virtual` (T4, JIT na primeira
utilização). A célula só aceita o binário se ele arrancar e detectar
GPU CUDA (`llama-server --list-devices`); qualquer falha — download,
checksum ou arranque — cai automaticamente para a compilação de
sempre (10–25 min), com mensagem clara. `USAR_PRECOMPILADO = False`
força compilar. Arranque real no Kaggle: **NOT_TESTED**.

A compilação usa `-DGGML_CUDA_NO_VMM=ON`, obrigatório no Kaggle: com
CUDA 13 o `FindCUDAToolkit` não cria o alvo `CUDA::cuda_driver` (não
encontra o stub `libcuda.so`) e o CMake falha a gerar com
`Target "ggml-cuda" links to: CUDA::cuda_driver but the target was not
found` (visto em execução real a 2026-12-27, llama.cpp b13723). Sem VMM
o ggml não liga à biblioteca do driver e usa a pool de memória
clássica; é a mesma opção dos builds pré-compilados para Kaggle T4. A
célula de compilação apaga também a pasta `build` de tentativas
anteriores, para a cache do CMake não repetir o erro. Com 2× T4 (32 GB VRAM) e o Qwen3.8-27B abliterated
UD-Q4_K_XL (17,4 GB), o contexto alvo é **64k** com KV cache q8_0 e
split por camadas entre as GPU, com fallback 32k → 16k; a configuração
impressa reflecte o contexto real. Mantém-se só este modelo (sem o menu
de 4 do Colab) para não complicar quantizações/contexto — é o uncensored
com raciocínio escolhido.

O proxy corrige três problemas vistos no OpenCode: (a) tool calls do
Qwen em vários formatos (`<tool_call>` JSON, XML
`<function=...><parameter=...>`, JSON solto/bloco, `[TOOL_CALLS]`) são
convertidas para `tool_calls` OpenAI; (b) o raciocínio (`<think>` ou
`reasoning_content`) vai separado, nunca misturado no `content`, e pode
desligar-se com `RACIOCINIO_PONTE = "none"`; (c) pedido acima do
contexto devolve erro OpenAI-compatible claro, com números
(`context_length_exceeded`), em vez de silêncio.

**NOT_TESTED:** Kaggle real com 2× T4, túnel ngrok a partir do Kaggle,
OpenCode real e contexto de 64k real. Testado localmente com um
llama-server falso: autenticação 401/200, os formatos de tool call
acima, raciocínio separado, streaming SSE com marcadores partidos
entre chunks, erro de contexto, configuração com o contexto real, e
na v2 com upstream lento (2,5 s antes de responder): primeiro chunk a
0,03 s e heartbeats periódicos durante a espera, com
`reasoning_effort=xhigh` confirmado no pedido ao modelo.
