# Pocket AI Cloud — Auditoria técnica principal (Claude)

**Data:** 23 de Dezembro de 2026
**Base:** `main`, commit `3736854`.

## 1. Veredicto

**Base boa, MVP não aceite como concluído.** O percurso feliz em CPU funciona na simulação e está documentado como validado no Colab. Fora desse percurso, o notebook falha ou regista dados errados. Estado sugerido: "CPU com correcções obrigatórias".

## 2. Método

- Testes unitários: **71 passam** (Python 3.13), cobertura de 88% do pacote; interface (`ui/colab.py`) a 35%; nenhum teste executa o notebook.
- Células reais do notebook executadas em sequência, com Hugging Face e `llama.cpp` **simulados**.
- Leitura do código e da documentação; procura, por padrões, de tokens e chaves nos 32 commits (nada encontrado).
- FAQ do Colab consultada (cópia obtida hoje).
- **Não feito:** Colab real, GPU, telemóvel, Drive.

## 3. Os 12 pontos do plano (§18)

| # | Ponto | Resultado |
|---|---|---|
| 1 | Fidelidade Free-first | Cumpre |
| 2 | Regras do Colab gratuito | Cumpre, no código lido |
| 3 | Sem serviços pagos | Cumpre |
| 4 | Diagnóstico | Cumpre; só GPU NVIDIA |
| 5 | Consulta e download | Parcial (A7) |
| 6 | Pré-verificação de memória | Fraca (A8) |
| 7 | Backend reprodutível | Parcial (A2, A5, A11) |
| 8 | Uso real de GPU | Não cumpre (A2) |
| 9 | Chat | Parcial (A6, A9) |
| 10 | Exportação e recuperação | Não cumpre (A1, A3, A4) |
| 11 | Testes, erros, documentação | Parcial (A12, A13) |
| 12 | Sem segredos no repositório | Nada encontrado |

## 4. Achados

"Reproduzido" = observado ao executar código com simulação. "Código" = conclusão por leitura.

### P1 — obrigatórios

**A1. A recuperação não funciona** (reproduzido). Nenhuma célula chama `load_state`. Num runtime novo, seguir as instruções dá `NameError: info_modelo` na secção 6, porque omitem a secção 4. Também chamam "secção 2" ao arranque, que é a secção 1.
*Fecho:* restaurar o estado por upload no notebook e seguir as instruções sem erros.

**A2. A GPU nunca é usada** (reproduzido: `n_gpu_layers=0`). A secção 7 instala a variante CPU. Além disso, `ensure_backend_installed(gpu=True)` não faz nada se já houver um `llama_cpp` instalado (código).
*Fecho:* implementar e validar numa GPU real, ou declarar a GPU fora do MVP.

**A3. Exportar falha sem benchmark** (reproduzido: `NameError: resultados_benchmark`). O plano §12.2 exige que o benchmark seja opcional.
*Fecho:* exportar com a secção 9 por executar.

**A4. Modelo errado com registo errado** (reproduzido). Ao mudar para o modelo B sem repetir o download, a secção 7 carregou o A; a exportação registou nome e licença do B.
*Fecho:* a carga e a exportação usam sempre o mesmo ficheiro; divergência dá erro.

**A5. Reexecutar a secção 7 duplica o modelo em memória** (reproduzido: 2 instâncias vivas). O motor de chat mantém o backend antigo. Viola a regra de células idempotentes e pode esgotar a RAM.
*Fecho:* uma só instância após reexecuções.

### P2 — importantes

**A6. Conversa longa encrava** (código, incluindo o de `llama-cpp-python` 0.3.38). Sem corte do histórico; o erro culpa o "template de chat". Limpar a conversa resolve, mas a mensagem não o diz.

**A7. Download encrava com `.part` completo** (reproduzido): HTTP 416 em todas as tentativas, com mensagem sobre ficheiro removido ou gated.

**A8. Pré-verificação permissiva** (reproduzido). Com 11,6 GiB de RAM, um ficheiro de 14 GiB (estimativa 15,6 GiB) dá apenas `UNCERTAIN`; só acima de 1,5× a RAM há `NOT_RECOMMENDED`. E nenhum resultado trava o download na secção 6.

**A9. Reexecutar a secção 8 apaga a conversa** (reproduzido). O modo simples só é usado se `ipywidgets` não importar, não se o widget falhar no telemóvel (código, §8.2).

**A10. O teste de carga pede até 512 tokens** (reproduzido). Em CPU, com o modelo 3B (cerca de 2,9 tokens/s), pode demorar perto de 3 minutos. Usar 16–32.

**A11. Arranque e versão** (código). Se o pacote já estiver importado, o commit aparece como "desconhecido" e não há actualização.

**A12. Requisitos em falta** (código): parâmetros e exportação no chat (§8.1, §8.4); tempos de download e carga no benchmark (§9.1); `explain_error` não usado (§11.1); passos manuais de aceitação (§13.2); relatório final com as secções A–F (§17).

**A13. Qualidade** (código): sem CI; `ARCHITECTURE.md` e `TEST_PLAN.md` desactualizados; evidência do Colab citada mas não versionada; reinício do runtime não testado e ausente da lista `NOT_TESTED`.

### P3 — menores

- **A14.** O nome do ficheiro entra sem escape em `widgets.HTML`. Risco baixo, pois o utilizador tem de escolher o ficheiro.
- **A15.** GGUF dividido em partes não é tratado.
- **A16.** A exportação não filtra segredos escritos dentro das mensagens; convém avisar.

## 5. Comparação com a auditoria do PR #2

Já existia `docs/AUDITORIA_TECNICA_PRINCIPAL.md` no PR #2. Os achados A1 a A4, A6 e A7 vêm da minha revisão anterior, feita antes de o ler.

**Concordo** com a recuperação, a GPU, o contexto, o arranque, o escape de HTML, a documentação, a CI e os limites da redacção. Acertou num ponto que me tinha escapado: a instalação CUDA é ignorada se a variante CPU já existir.

**Não apanhou** A3, A4, A5, A7, A8, A9 (modo simples) e A10. Declara que não executou testes, e classifica exportação e download como funcionais; A3, A4 e A7 mostram que isso precisa de correcção.

**Recomendação:** não fundir o PR #2 como auditoria final sem juntar estes achados.

## 6. Ordem de trabalho para o Muse

1. A3, A4, A5 — correcções pequenas, dados e memória.
2. A1 — restauração no notebook.
3. A2 — decidir o âmbito da GPU.
4. A6 a A10.
5. A11 a A16.

Cada correcção leva um teste que falhe antes dela. Acrescentar um teste que execute as células do notebook com rede e motor simulados. Entregar por Pull Request, sem fundir antes da revisão, e repetir a validação no Colab, incluindo o reinício.
