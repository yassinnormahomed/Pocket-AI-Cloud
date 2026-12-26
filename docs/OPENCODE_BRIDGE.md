# Ponte OpenCode ↔ Colab

Usa o modelo carregado no notebook `notebooks/pocket_coder_qwen27b.ipynb`
(branch `colab/coder-qwen27b`) como agente no OpenCode, no Windows.
Os 4 modelos do menu continuam disponíveis; escolhe-se um por sessão.

```text
Google Colab (GPU T4)
  modelo GGUF (secções 1–4) ──► servidor OpenAI-compatible (secção 8)
                                      │ 127.0.0.1:8080, chave por sessão
                               túnel HTTPS (Cloudflare ou ngrok)
                                      │
OpenCode (Windows) ──► baseURL = URL do túnel + /v1, apiKey = chave da sessão
```

Um só modelo em memória: o servidor corre no mesmo processo do notebook e
reutiliza o objecto `llm` já carregado. Não se usa `llama_cpp.server` porque
ele carregaria uma segunda cópia do modelo e duplicaria a VRAM.

## No Colab

1. Abre o notebook e executa as secções 1 a 4 (escolhe o modelo na secção 3).
2. Executa a secção 8. Ela gera uma chave nova, arranca o servidor local,
   verifica a autenticação (sem chave dá 401) e abre o túnel.
3. Copia o URL, a chave e o bloco de configuração que a célula imprime.
4. Para desligar: secção 9, ou termina o ambiente de execução.

O chat da secção 5 continua a funcionar. Não uses o chat e o OpenCode ao
mesmo tempo: é um modelo só e os pedidos da ponte são serializados.

### Escolher o túnel

| Túnel | Conta | Streaming |
|---|---|---|
| `cloudflare` (defeito) | Não precisa | Quick Tunnels não suportam SSE: a resposta pode chegar em bloco no fim |
| `ngrok` | Authtoken gratuito (dashboard.ngrok.com) | SSE a sério |

O authtoken do ngrok é pedido na célula com `getpass` e nunca fica no
repositório. O URL e a chave da ponte mudam a cada sessão.

## No Windows (OpenCode)

Cola a configuração impressa pela secção 8 em
`%USERPROFILE%\.config\opencode\opencode.json` (global) ou num
`opencode.json` na raiz do projecto. Se o ficheiro já existir, junta só o
bloco `provider` → `pocket` e o campo `model`; não apagues o resto.

Forma do bloco (valores de exemplo — usa os da tua sessão):

```json
{
  "$schema": "https://opencode.ai/config.json",
  "provider": {
    "pocket": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "Pocket AI Cloud (Colab)",
      "options": {
        "baseURL": "https://exemplo.trycloudflare.com/v1",
        "apiKey": "pocket-CHAVE-DA-SESSAO"
      },
      "models": {
        "pocket-coder": {
          "name": "Qwen3.8-27B (codigo)",
          "tool_call": true,
          "limit": { "context": 16384, "output": 4096 }
        }
      }
    }
  },
  "model": "pocket/pocket-coder"
}
```

O id do modelo é sempre `pocket-coder`, qualquer que seja o modelo
carregado; só o `baseURL` e a `apiKey` mudam entre sessões. Depois arranca
o OpenCode na pasta do projecto e confirma com `/models` que
`pocket/pocket-coder` aparece. Primeiro teste prudente: pede-lhe para ler
um ficheiro pequeno antes de autorizar edições ou comandos.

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

- **NOT_TESTED numa GPU real.** A ponte foi testada localmente com um
  modelo falso (autenticação, `/v1/models`, chat com e sem streaming,
  parsing de tool calls Qwen/Mistral). O comportamento dos templates
  reais e o desempenho na T4 estão por validar.
- Contexto de 8k/16k é pequeno para um agente: o OpenCode vai compactar
  muitas vezes e pedidos grandes podem falhar com erro de contexto.
- Um pedido de cada vez; a sessão do Colab pode terminar e o URL muda.
- Quem tiver o URL e a chave usa a tua GPU: nunca partilhes nem guardes
  a chave no GitHub. A chave é gerada por sessão e exigida em todos os
  pedidos (`Authorization: Bearer ...`).
- Modelos quantizados a Q3/Q4 e com poucos filtros podem chamar
  ferramentas mal ou responder coisas erradas. Revê antes de autorizar
  edições e comandos no OpenCode.

## Problemas frequentes

- **401**: chave errada ou de uma sessão anterior. Copia a chave actual
  da secção 8 para o `apiKey`.
- **Modelo não aparece no OpenCode**: confirma `baseURL` com `/v1` no fim
  e sem barra final extra; reinicia o OpenCode depois de editar a config.
- **Resposta só aparece no fim**: é o túnel Cloudflare sem SSE. Muda
  `TUNEL` para `ngrok` na secção 8.
- **Erro de contexto / inferência**: reduz o pedido, ou recarrega o
  modelo com contexto maior se couber (secção 4 tenta 16k primeiro).
- **Túnel não devolve URL**: executa a secção 8 outra vez ou troca de
  túnel; a GPU/sessão do Colab também pode ter terminado.
