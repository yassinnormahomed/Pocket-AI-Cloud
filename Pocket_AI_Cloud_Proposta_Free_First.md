# Pocket AI Cloud — Proposta técnica (Free-first)

**Estado:** proposta de arquitectura, ainda não implementada  
**Data:** 23 de Dezembro de 2026  
**Objectivo principal:** experimentar e utilizar modelos de IA de código aberto sem pagar por alojamento, GPU, APIs comerciais ou subscrições.

---

## 1. Resumo da ideia

O **Pocket AI Cloud** seria um ambiente pessoal de experimentação de modelos de IA, acessível a partir do telefone ou de um computador através do navegador.

A ideia é aproveitar os recursos gratuitos que o Google Colab disponibiliza e acrescentar as nossas próprias funcionalidades: selecção de modelos, diagnóstico de hardware, carregamento, testes, conversação, histórico e gestão da sessão.

O Colab fornece a máquina temporária onde o código é executado. O nosso código organiza a experiência e apresenta os controlos. O utilizador continua a trabalhar dentro da interface do próprio Colab.

> **Princípio fundamental:** construir uma experiência nossa, mas sem tentar transformar o Colab gratuito num servidor permanente ou contornar a interface do notebook.

O projecto não pretende criar uma nova plataforma de computação nem oferecer GPU gratuita a terceiros. É uma ferramenta pessoal, orientada para aprendizagem, experimentação e utilização interactiva.

## 2. A regra mais importante: tem de continuar gratuito

A arquitectura deve respeitar estas condições:

- Usar apenas o nível gratuito do Google Colab.
- Não depender do Colab Pro, Pro+, de unidades de computação compradas ou de créditos pagos.
- Não utilizar APIs comerciais pagas para gerar respostas.
- Dar preferência a modelos com pesos disponíveis publicamente e licenças compatíveis com o uso pretendido.
- Não depender de servidores, VPS, bases de dados ou serviços de alojamento pagos.
- Não exigir que o telefone mantenha um modelo grande instalado localmente.
- Não prometer disponibilidade contínua, GPU específica ou sessões permanentes.

O projecto deve continuar funcional, dentro do possível, mesmo quando o Colab disponibiliza apenas CPU. Nesse cenário, pode limitar-se a modelos pequenos ou a tarefas de preparação e análise.

### 2.1. Limites reais do Colab gratuito

O Colab gratuito é um serviço para computação interactiva em notebooks. A Google informa que os recursos não são garantidos, que os limites variam e que o acesso a GPUs pode ser bastante restrito. O tipo de acelerador disponibilizado também pode mudar.

A documentação oficial estabelece ainda que:

- Os runtimes gratuitos podem ser encerrados e não são permanentes.
- O tempo máximo indicado para notebooks gratuitos é de até 12 horas, dependendo da disponibilidade e dos padrões de utilização; não é uma duração garantida.
- A Google pode terminar sessões que tentem contornar a interface do notebook para interagir principalmente através de uma interface Web externa.
- Hospedar serviços Web não relacionados com a computação interactiva do Colab e utilizar controlo remoto, como SSH ou desktop remoto, são actividades restringidas nos runtimes gratuitos geridos.

Por isso, a primeira versão **não deve usar Gradio, Streamlit, FastAPI, ngrok ou túneis para transformar o runtime gratuito num serviço de chat externo**. O problema não é a tecnologia em si: é depender de uma forma de utilização que a política do Colab gratuito restringe.

Fontes oficiais:

- [Google Colab — FAQ e actividades restringidas](https://research.google.com/colaboratory/faq.html)
- [Google Colab — FAQ em português](https://research.google.com/colaboratory/intl/pt-BR/faq.html)

## 3. Arquitectura proposta

A versão inicial será **notebook-first**: a interface principal é o próprio notebook do Colab, mas as células e funções são desenvolvidas por nós.

```text
┌───────────────────────────────────────────────┐
│               TELEFONE / PC                   │
│          Navegador com Google Colab            │
└──────────────────────┬────────────────────────┘
                       │ utiliza o notebook
                       ▼
┌───────────────────────────────────────────────┐
│           POCKET AI CLOUD NOTEBOOK             │
│                                               │
│  Painel inicial | Modelos | Chat | Histórico  │
│  Diagnóstico    | Testes  | Sessão | Ajuda     │
└──────────────────────┬────────────────────────┘
                       │ chama funções Python
                       ▼
┌───────────────────────────────────────────────┐
│              POCKET AI CORE                   │
│                                               │
│  Runtime check | Model manager | Chat engine  │
│  Benchmark     | Session manager | Storage    │
└──────────────────────┬────────────────────────┘
                       │
          ┌────────────┴─────────────┐
          ▼                          ▼
┌────────────────────┐     ┌────────────────────┐
│ Motor de inferência│     │ Modelo seleccionado│
│ llama.cpp / outro  │────▶│ GGUF ou formato    │
│ compatível         │     │ suportado          │
└────────────────────┘     └────────────────────┘
          │
          ▼
┌───────────────────────────────────────────────┐
│        CPU / RAM / GPU atribuídos pelo Colab   │
└───────────────────────────────────────────────┘
```

### 3.1. O que pertence ao Google

- A máquina virtual temporária.
- A CPU, RAM e eventual GPU/TPU atribuídas à sessão.
- A interface e a execução do notebook.
- A infraestrutura que termina ou reinicia o runtime de acordo com os limites do serviço.

### 3.2. O que pertence ao nosso projecto

- O notebook principal e a sua organização.
- As funções Python do Pocket AI Core.
- O catálogo e as configurações dos modelos que pretendemos testar.
- A lógica de diagnóstico, carregamento, conversação e benchmark.
- O formato de histórico e as opções de exportação.
- A experiência de utilização dentro do notebook.

O Colab não passa a ser propriedade do projecto e não controlamos a atribuição de hardware ou a duração das sessões.

## 4. Como será a interface

A interface deve ser simples e utilizável no navegador do Redmi Note 13 4G. Não deve obrigar o utilizador a escrever comandos Python para tarefas normais.

A primeira versão pode usar secções organizadas, formulários do próprio notebook e controlos compatíveis com a interface Jupyter/Colab. Se um componente visual não funcionar no Colab móvel, deve existir uma alternativa através de células simples com campos e botões nativos do notebook.

### 4.1. Painel inicial

Ao abrir o notebook, o utilizador encontra:

- Estado da sessão: desligada, a iniciar, pronta ou interrompida.
- Tipo de runtime: CPU ou GPU, quando aplicável.
- RAM total e disponível, quando a informação estiver acessível.
- Modelo actualmente carregado.
- Estado do motor de inferência.
- Avisos sobre memória insuficiente ou limitações detectadas.

### 4.2. Diagnóstico de hardware

Uma acção **Verificar ambiente** executa um diagnóstico e apresenta:

- Sistema operativo e versão de Python.
- CPU detectada.
- RAM total e disponível.
- Presença de GPU e modelo detectado, se existir.
- Memória da GPU, quando o controlador disponibilizar esse dado.
- Bibliotecas necessárias instaladas ou em falta.
- Espaço temporário disponível.

O diagnóstico não deve assumir que seleccionar a opção GPU significa que a GPU está realmente disponível ou a ser utilizada. Deve confirmar o dispositivo detectado.

### 4.3. Gestor de modelos

O gestor de modelos permite:

- Introduzir o identificador de um repositório público do Hugging Face.
- Seleccionar um ficheiro de modelo compatível, quando o repositório tiver vários.
- Ver o formato, a quantização e o tamanho do ficheiro antes de descarregar.
- Consultar a licença e as condições indicadas pelo autor do modelo.
- Verificar se existe espaço temporário suficiente.
- Carregar ou descarregar o modelo.
- Guardar uma configuração para voltar a utilizar o mesmo modelo noutra sessão.

A aplicação deve validar o tamanho do ficheiro e a memória estimada antes de iniciar um download grande. Não deve começar a descarregar um modelo se o runtime claramente não tiver recursos suficientes.

**Importante:** o catálogo não deve classificar modelos como compatíveis apenas pelo número de parâmetros. A quantização, o contexto, a arquitectura, a memória da GPU, a RAM e o motor utilizado também influenciam o consumo.

### 4.4. Motor de inferência

Para modelos GGUF, a primeira opção técnica a avaliar é o `llama.cpp`, por ser um motor concebido para executar modelos nesse formato e poder utilizar CPU ou aceleração compatível quando disponível.

A escolha final da compilação e das opções de aceleração deve ser feita depois de testar o runtime realmente atribuído pelo Colab. O projecto não deve assumir suporte universal a CUDA, a uma GPU específica ou a todos os formatos.

O motor deve ser isolado numa camada própria. Assim, futuramente poderemos acrescentar outro backend sem reescrever o gestor de modelos, o histórico ou a interface.

### 4.5. Chat dentro do notebook

O chat será apresentado nos próprios resultados do notebook:

- Campo para escrever a mensagem.
- Botão ou célula para enviar.
- Resposta apresentada abaixo da mensagem.
- Opção para limpar a conversa actual.
- Opção para mudar parâmetros suportados pelo modelo, com valores seguros por defeito.
- Indicação de tempo de geração e, quando possível, tokens por segundo.

A conversa não será servida por um endereço Web externo. O utilizador interage dentro do Colab, respeitando a condição do plano gratuito.

### 4.6. Histórico e exportação

O histórico deve ser opcional e controlado pelo utilizador.

- Guardar conversas em JSON ou Markdown quando o utilizador pedir.
- Permitir descarregar um ficheiro de conversa.
- Permitir guardar configurações de modelos separadamente dos pesos.
- Não guardar tokens de autenticação, credenciais ou segredos.
- Não gravar automaticamente dados pessoais ou conteúdos sensíveis.

O Google Drive pode ser usado para guardar o notebook, configurações e exportações pequenas, mediante autorização explícita. Os pesos dos modelos devem, por defeito, ser descarregados para o disco temporário do runtime, porque a VM é efémera e operações repetidas sobre ficheiros grandes no Drive podem ser lentas ou sujeitas a quotas.

## 5. Organização do notebook

O notebook principal deve estar dividido em secções claras. Cada secção terá uma função específica e poderá ser executada novamente sem reiniciar todo o projecto, sempre que isso for tecnicamente seguro.

| Secção | Nome | Responsabilidade |
|---|---|---|
| 00 | Introdução | Explicar o projecto, os limites e a utilização. |
| 01 | Verificar runtime | Detectar CPU, RAM, GPU e espaço temporário. |
| 02 | Preparar dependências | Instalar apenas bibliotecas necessárias. |
| 03 | Gestor de modelos | Validar repositório, ficheiro, licença e tamanho. |
| 04 | Motor de inferência | Preparar e testar o backend escolhido. |
| 05 | Chat | Conversar com o modelo dentro do notebook. |
| 06 | Benchmark | Medir tempos e consumo observável. |
| 07 | Histórico | Exportar conversas e configurações. |
| 08 | Encerrar | Descarregar o modelo e explicar como terminar o runtime. |

As células devem ser idempotentes sempre que possível: executar uma célula duas vezes não deve duplicar instalações, iniciar processos em conflito ou corromper o estado.

## 6. Gestão dos modelos e da memória

O objectivo não é descarregar o maior modelo possível. É escolher um modelo que caiba no hardware atribuído e produza respostas a uma velocidade aceitável.

Antes de carregar um modelo, o sistema deve considerar:

1. Tamanho real do ficheiro quantizado.
2. Memória adicional necessária para o contexto e para a inferência.
3. Memória reservada pelo sistema e por outros processos.
4. Memória da GPU, caso se pretenda utilizar aceleração.
5. Possibilidade de executar parte do modelo em RAM, caso o backend suporte essa configuração.

O painel deve apresentar três resultados simples:

- **Compatibilidade provável:** os recursos detectados parecem suficientes, mas o teste ainda é necessário.
- **Compatibilidade incerta:** a memória está próxima do limite ou faltam dados.
- **Não recomendado:** o tamanho ou a arquitectura ultrapassa claramente os recursos disponíveis.

Não deve prometer que um modelo de 35B parâmetros funcionará só porque utiliza poucos parâmetros activos por token. Em arquitecturas MoE, os pesos dos especialistas também ocupam memória. O tamanho total dos pesos e a quantização continuam a ser factores decisivos.

## 7. O que acontece quando o Colab termina a sessão?

O runtime é temporário. Se for desligado, reiniciado ou terminado pela Google:

- O modelo carregado deixa de estar na memória.
- Os ficheiros guardados apenas no disco temporário podem desaparecer.
- Os processos e variáveis Python são perdidos.
- O notebook guardado no Drive continua disponível.
- As exportações guardadas explicitamente no Drive ou descarregadas pelo utilizador permanecem disponíveis.

Ao abrir uma nova sessão, o utilizador executa novamente o diagnóstico, prepara o motor e carrega o modelo. O notebook deve guardar as escolhas e configurações, mas nunca assumir que o estado da sessão anterior ainda existe.

## 8. Segurança, privacidade e licenças

- Utilizar apenas modelos e ficheiros cuja origem e licença possam ser verificadas.
- Mostrar a licença e a página de origem antes de descarregar um modelo.
- Não executar scripts arbitrários de repositórios sem revisão.
- Não introduzir palavras-passe, tokens privados ou dados sensíveis no notebook.
- Não publicar notebooks com saídas que contenham informação pessoal.
- Manter as salvaguardas de utilização e não desenhar funcionalidades para as contornar.
- Guardar apenas os dados que o utilizador escolheu exportar.

Ao partilhar um notebook, o seu conteúdo, código, saídas e comentários podem ser partilhados. É necessário rever o notebook antes de o tornar público.

## 9. O que não faz parte da primeira versão

Para manter o projecto gratuito e compatível com o Colab gratuito, ficam expressamente fora do MVP:

- Aplicação Android independente que utiliza o Colab como servidor remoto de inferência.
- API pública ou endpoint permanente para outros clientes.
- Interface Gradio ou Streamlit exposta através de túnel.
- Servidor FastAPI/Flask exposto à Internet.
- Acesso SSH, desktop remoto ou execução contínua em segundo plano.
- Sistema para manter a GPU activa artificialmente.
- Rotação de contas ou qualquer método para contornar limites de utilização.
- Garantia de GPU, RAM elevada ou uptime.
- Execução de modelos grandes sem primeiro verificar os recursos disponíveis.

Estas exclusões não são apenas decisões de simplicidade. A FAQ oficial do Colab indica que determinadas formas de contornar a interface do notebook e alojar serviços externos são restringidas nos runtimes gratuitos.

## 10. A API oficial do Colab: nota para o futuro

A Google documenta uma API para gerir runtimes Colab, incluindo operações para criar, consultar, listar e eliminar runtimes, além de obter informações de ligação temporárias.

Documentação:

- [Colab API — referência oficial](https://developers.google.com/colab/api/reference/rest)
- [Colab API — recurso Runtime](https://developers.google.com/colab/api/reference/rest/v1beta/runtimes)

A existência dessa API não significa que qualquer arquitectura externa seja permitida no plano gratuito, nem que todos os tipos de runtime estejam disponíveis para todas as contas. Por isso, a API não será uma dependência do MVP. Só deve ser avaliada mais tarde, depois de confirmar as condições de elegibilidade e as regras aplicáveis ao uso gratuito.

## 11. Plano de desenvolvimento

### Fase 1 — Prova de viabilidade

Objectivo: confirmar que o Colab gratuito consegue executar um modelo pequeno dentro do notebook.

Tarefas:

- Criar o notebook base.
- Detectar CPU, RAM, GPU e espaço temporário.
- Instalar o backend escolhido.
- Descarregar um modelo pequeno e compatível.
- Executar uma pergunta de teste.
- Registar tempo de carregamento, memória observada e velocidade de geração.

**Critério de conclusão:** uma sessão consegue carregar e executar um modelo de teste sem depender de serviços externos ou pagos.

### Fase 2 — Pocket AI Core

Objectivo: separar a lógica das células de apresentação.

Tarefas:

- Criar funções de diagnóstico.
- Criar gestor de modelos.
- Criar camada de backend.
- Implementar carregamento e descarga controlados.
- Tratar erros de memória, download e incompatibilidade.

**Critério de conclusão:** as funções podem ser chamadas a partir das células do notebook e devolvem estados e erros claros.

### Fase 3 — Interface notebook-first

Objectivo: tornar a utilização simples no computador e no telefone.

Tarefas:

- Criar painel inicial.
- Criar formulário de selecção do modelo.
- Criar chat dentro do notebook.
- Criar controlos de sessão.
- Garantir alternativa simples quando os widgets não funcionarem no navegador móvel.

**Critério de conclusão:** o utilizador consegue seleccionar um modelo, conversar e encerrar a sessão sem editar código Python.

### Fase 4 — Histórico e benchmark

Objectivo: tornar os testes repetíveis.

Tarefas:

- Exportar conversas para Markdown e JSON.
- Guardar configurações sem credenciais.
- Medir tempo de carregamento e geração.
- Comparar modelos apenas com os mesmos parâmetros e condições registadas.

**Critério de conclusão:** é possível repetir um teste e consultar os resultados anteriores.

### Fase 5 — Robustez e documentação

Objectivo: evitar perda de trabalho e falhas confusas.

Tarefas:

- Testar interrupções de runtime.
- Testar falta de GPU.
- Testar modelo demasiado grande.
- Testar falhas de download e de instalação.
- Criar instruções de recuperação.

**Critério de conclusão:** o notebook explica claramente o que falhou e como recomeçar sem pressupor que a sessão continua activa.

## 12. Critérios de sucesso do projecto

O MVP será considerado funcional quando:

- Abre no Colab gratuito sem subscrições ou créditos pagos.
- Detecta correctamente o hardware atribuído.
- Permite escolher um modelo público compatível.
- Verifica o tamanho e os recursos antes de descarregar.
- Executa pelo menos um modelo de teste.
- Permite conversar dentro do notebook.
- Mede e apresenta o desempenho observado.
- Exporta configurações e conversas quando solicitado.
- Recupera de uma sessão terminada sem depender de dados temporários.
- Não utiliza túneis, servidores externos ou mecanismos para contornar as restrições do Colab gratuito.

## 13. Limitações conhecidas e expectativas realistas

O Pocket AI Cloud não vai transformar o Colab gratuito numa GPU pessoal permanente. A atribuição de GPU é variável e pode não estar disponível. O runtime pode terminar. Alguns modelos podem ser demasiado grandes para a memória disponível. O tempo de resposta pode variar muito entre sessões.

O modelo Qwen 35B A3B mencionado na conversa deve ser tratado como uma experiência futura, não como requisito do MVP. Primeiro é necessário medir a memória disponível e verificar se existe hardware compatível. A quantidade de parâmetros activos por token, por si só, não garante que o modelo caiba na memória.

A prioridade deve ser ter uma ferramenta fiável para modelos que realmente funcionem no runtime gratuito disponível, em vez de construir todo o projecto à volta de um modelo demasiado exigente.

## 14. Decisão técnica recomendada

A recomendação é avançar com uma arquitectura **híbrida apenas no sentido funcional**, mas notebook-first na utilização:

- **Interface:** Google Colab, com células e controlos próprios.
- **Lógica:** Pocket AI Core em Python.
- **Motor inicial:** `llama.cpp` para modelos GGUF, sujeito a validação no runtime.
- **Modelos:** seleccionados pelo utilizador a partir de repositórios públicos, com verificação de formato, tamanho e licença.
- **Persistência:** notebook no Google Drive e exportações pequenas opcionais; pesos e cache no disco temporário por defeito.
- **Custo:** zero euros, sem serviços pagos ou dependências obrigatórias de terceiros.

Se no futuro for indispensável uma aplicação Android independente com uma API remota permanente, será necessário escolher outro backend que permita explicitamente esse padrão de utilização. Não devemos tentar obter esse comportamento através de mecanismos que o Colab gratuito restringe.

---

## Referências oficiais

1. Google. *Google Colab FAQ*. https://research.google.com/colaboratory/faq.html
2. Google. *Google Colab FAQ — português*. https://research.google.com/colaboratory/intl/pt-BR/faq.html
3. Google for Developers. *Colab API*. https://developers.google.com/colab/api/reference/rest
4. Google for Developers. *Colab API — Runtime resource*. https://developers.google.com/colab/api/reference/rest/v1beta/runtimes
5. Google Colab. *Notebooks*. https://colab.research.google.com/

