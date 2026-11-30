# Declaração de Uso de Inteligência Artificial

Em conformidade com as orientações da disciplina, registramos abaixo o uso de ferramentas de Inteligência Artificial no desenvolvimento deste projeto. A dupla responde integralmente por cada regra, linha de código, teste e afirmação.

## Ferramenta 1: Google Gemini (modelo conversacional)
- **Finalidade:** apoio na delimitação do escopo fictício, na organização da tabela de decisão em regras de produção e na geração de casos de teste automatizados.
- **Arquivos e trechos afetados:**
  - `docs/escopo_e_fontes.md` e `docs/tabela_de_decisao.md`: auxílio na estruturação textual das fontes fictícias (`F01` e `F02`), da política de prioridade e do quadro de regras.
  - `src/base_conhecimento.py`: rascunho inicial das funções de condição das regras.
  - `src/executar.py`: auxílio no debug da linha de comando.
  - `README.md` e `docs/transcricao_video.md`: auxílio na estruturação das seções obrigatórias e do roteiro de apresentação.
- **Revisão e alterações pela dupla:** a dupla revisou cada condição e faixa de dias das regras para garantir coerência entre `F01` e `F02`, ausência de redundância e tratamento de dados ausentes (`None`) sem conversão em resposta negativa, e conferiu a separação de responsabilidades entre `base_conhecimento.py` e `inferencia.py`.

## Ferramenta 2: Claude (Anthropic)
- **Finalidade:** análise do sistema contra as orientações da A4 e correção das falhas encontradas.
- **Arquivos e trechos afetados:**
  - `src/base_conhecimento.py`: regra `R16` nova; `R01` ampliada para dado obrigatório ausente ou inválido; faixas de `R10`, `R13` e `R15` ajustadas às fontes; ordem de prioridade (descarte acima de análise humana); campos `usa_fatos` nas regras.
  - `src/inferencia.py`: avaliação por rodada sobre cópia dos fatos, sustentação com as regras de que a conclusão depende e conclusão padrão de segurança.
  - `src/executar.py`: remoção de valores padrão favoráveis na linha de comando, lista de chaves aceitas e explicação organizada por rodada.
  - `tests/test_sistema.py`: renomeação do teste 04, testes novos CT16 a CT29 (prioridade, dado ausente, exaustivo) e executor que reporta qualquer erro.
  - `docs/*` e `README.md`: atualização para refletir o código, correção de inconsistências e README completo.
- **Revisão e alterações pela dupla:** [PREENCHER: o que a dupla revisou, discutiu ou alterou nas mudanças acima, incluindo as decisões sobre `R05`, `R15`, `R16` e a prioridade.]
- **Validação:** [PREENCHER: confirmar que a dupla executou `python src/executar.py` e `python tests/test_sistema.py` em pasta limpa. No ambiente de desenvolvimento da correção, os 29 testes passaram.]

## Observações
- Nenhuma ferramenta de IA foi usada para gravar o vídeo ou enviar o trabalho.
- Todos os casos de teste são fictícios; nenhum dado pessoal foi fornecido às ferramentas.
