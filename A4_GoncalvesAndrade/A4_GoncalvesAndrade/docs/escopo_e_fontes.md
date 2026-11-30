# Escopo e Fontes — Sistema Especialista de Controle de Validade de Alimentos

## 1. Decisão Apoiada (em uma frase)
Apoiar o estoquista de uma mercearia fictícia na definição da destinação operacional diária de um lote de alimento embalado (manter na prateleira regular, mover para área de giro rápido/promoção, congelar para extensão de uso ou retirar para descarte/triagem), com base nos dias restantes até o vencimento, condição física da embalagem e tipo de armazenamento.

---

## 2. Detalhamento do Escopo

- **Usuário primário:** Operador(a) de estoque e reposição de prateleiras de uma mercearia de bairro fictícia (*Mercearia Boa Compra*).
- **Situação em que a decisão ocorre:** Durante a conferência diária matinal de rotina das gôndolas e da câmara fria, antes da abertura da loja ao público, ao avaliar lotes individuais de alimentos industrializados ou pré-embalados.
- **Fatos de entrada observáveis:**
  - `categoria_alimento`: tipo do produto (`seco_mercearia`, `laticinio_resfriado`, `carne_fresca`, `padaria_embalada`).
  - `dias_para_vencer`: número inteiro de dias restantes entre a data da conferência e a data de validade impressa no rótulo (valores negativos indicam produto já vencido).
  - `embalagem_integra`: estado visual do invólucro (`sim` ou `nao` — `nao` indica avaria como amassado profundo, rasgado ou violado).
  - `embalagem_estufada`: indicador específico de estufamento ou vazamento (`sim` ou `nao`).
  - `armazenamento_adequado`: se o item estava na temperatura/local indicado no rótulo no momento da conferência (`sim` ou `nao`).
  - `permite_congelamento`: indicação explícita na embalagem de que o produto pode ser congelado antes do vencimento (`sim` ou `nao`).
  - `dados_rotulo_legiveis`: se a data de validade e a identificação do lote estão legíveis (`sim` ou `nao`).
  - `alerta_sensorial_manual`: se o operador relata odor, cor ou aspecto atípico no produto (`sim` ou `nao`).

  No código, `sim`/`nao` são `True`/`False`, e qualquer fato pode vir como `None` (ausente). Todos são obrigatórios, exceto `permite_congelamento` (ver Seção 4).

- **Saídas possíveis (conclusões do sistema):**
  1. `MANTER_EXPOSICAO_REGULAR`: produto dentro do prazo confortável e íntegro; permanece na gôndola padrão seguindo o fluxo PEPS (Primeiro que Entra, Primeiro que Sai). *(Encaminhamento favorável)*
  2. `MOVER_PARA_GIRO_RAPIDO`: produto próximo do vencimento, porém íntegro e seguro; deve ser deslocado para a seção de "Consumo Rápido / Oferta do Dia". *(Encaminhamento favorável)*
  3. `TRANSFERIR_PARA_CONGELAMENTO`: produto perecível no limite do prazo refrigerado, com autorização explícita do fabricante no rótulo para congelamento, podendo ser congelado pela equipe interna de cozinha/preparo. *(Encaminhamento favorável)*
  4. `DESCARTAR_IMEDIATAMENTE`: produto vencido, com embalagem estufada/violada ou armazenado fora da temperatura exigida; deve ser retirado de circulação e baixado no estoque. *(Encaminhamento negativo/bloqueio)*
  5. `ENCAMINHAR_ANALISE_HUMANA`: casos com rótulo ilegível, dados ausentes ou combinação atípica não prevista nas regras, exigindo inspeção presencial do encarregado de loja.

- **Limite explícito (o que o sistema NÃO decide e quando encaminha para análise humana):**
  - **O que não decide:** O sistema **não** realiza análise microbiológica, bromatológica ou clínica, **não** avalia alimentos preparados sem rótulo (hortifrúti a granel ou refeições prontas), **não** define preços ou percentuais de desconto e **não** substitui a inspeção sanitária oficial (ANVISA/Vigilância Sanitária).
  - **Quando encaminha para análise humana:** Sempre que `dados_rotulo_legiveis` for `nao`, quando houver qualquer fato obrigatório ausente/desconhecido (sem assumir ausência como fato negativo), ou quando o produto apresentar odor/cor atípicos relatados pelo operador mesmo dentro do prazo e com embalagem aparentemente íntegra.

---

## 3. Fontes Documentadas

### Fonte F01 — Procedimento Operacional Padrão (POP) Fictício de Controle de Estoque e Validade
- **Identificador:** `F01`
- **Título / Descrição:** POP-EST-04: Rotatividade PEPS, Prazos de Giro Rápido e Critérios de Retirada de Gôndola.
- **Autor / Órgão / Papel consultado:** Equipe de Operações e Logística Interna da *Mercearia Boa Compra* (documento normativo fictício elaborado pela dupla para delimitar os prazos internos da loja).
- **Versão / Data:** Versão 2.1 — Agosto de 2026.
- **Link ou local de acesso:** Repositório interno fictício do projeto (`docs/escopo_e_fontes.md`, Seção 3 — Fonte F01).
- **Trecho / Síntese usada:**
  - Produtos já vencidos (`dias_para_vencer < 0`) devem ser descartados imediatamente, independentemente da aparência da embalagem.
  - Produtos da categoria `seco_mercearia` com embalagem íntegra e mais de 15 dias para vencer permanecem na exposição regular; entre 1 e 15 dias para vencer devem ir para a área de giro rápido.
  - Produtos das categorias `laticinio_resfriado` e `padaria_embalada` com embalagem íntegra e mais de 5 dias para vencer permanecem na exposição regular; entre 1 e 5 dias para vencer devem ir para a área de giro rápido (caso não sejam direcionados ao congelamento).
  - Produtos da categoria `carne_fresca` resfriada com embalagem íntegra e mais de 3 dias para vencer permanecem na exposição regular; entre 1 e 3 dias para vencer devem ir para giro rápido ou congelamento, conforme indicação do rótulo.
  - Qualquer item com rótulo apagado, data ilegível ou informação incompleta sobre validade e condições de conservação não deve ser classificado automaticamente, devendo ser retido para verificação manual do encarregado da loja. Também deve ser retido para verificação manual o item com odor, cor ou aspecto atípico relatado pelo operador, mesmo dentro do prazo.
- **Limite conhecido:** O POP define apenas janelas operacionais internas de comercialização antes do vencimento; não contempla critérios técnicos de conservação térmica ou integridade física da embalagem, que dependem da Fonte F02.

### Fonte F02 — Guia Técnico Simplificado de Integridade de Embalagens e Cadeia de Frio
- **Identificador:** `F02`
- **Título / Descrição:** Guia Técnico Simplificado de Integridade de Embalagens e Cadeia de Frio no Varejo Alimentício.
- **Autor / Órgão / Papel consultado:** Coordenação Técnica de Qualidade Alimentar (síntese normativa fictícia elaborada pela dupla com base em práticas padrão de armazenamento de alimentos embalados).
- **Versão / Data:** Versão 1.0 — Setembro de 2026.
- **Link ou local de acesso:** Repositório interno fictício do projeto (`docs/escopo_e_fontes.md`, Seção 3 — Fonte F02).
- **Trecho / Síntese usada:**
  - Embalagens estufadas, com vazamento, perfuradas ou com lacre violado comprometem a barreira sanitária do alimento e exigem descarte imediato, mesmo que a data de validade ainda não tenha expirado.
  - Alimentos perecíveis (`laticinio_resfriado` e `carne_fresca`) encontrados fora da temperatura de refrigeração adequada (`armazenamento_adequado = nao`) devem ser descartados imediatamente devido à quebra da cadeia de frio.
  - Alimentos perecíveis próximos do vencimento (`dias_para_vencer` entre 0 e 3 dias para carnes ou entre 0 e 4 dias para laticínios/padaria), desde que com embalagem íntegra, armazenamento adequado e autorização explícita do fabricante no rótulo (`permite_congelamento = sim`), podem ser transferidos para congelamento interno antes de vencer.
  - Alimentos com `permite_congelamento = nao` ou sem essa informação no rótulo não podem ser congelados pela loja.
- **Limite conhecido:** Não estabelece prazos comerciais de exposição em prateleira nem regras de liquidação/giro rápido; aplica-se somente a produtos industrializados ou pré-embalados fechados (não cobre manipulação pós-abertura).

---

## 4. Diretrizes de Rastreabilidade e Tratamento de Incerteza
1. **Vínculo obrigatório:** Toda regra cadastrada em `src/base_conhecimento.py` e documentada em `docs/tabela_de_decisao.md` referencia explicitamente `F01`, `F02` ou ambas (`F01 + F02`).
2. **Ausência de dado não é fato negativo:** Se um fato de entrada obrigatório vier como `None` (por exemplo, `dias_para_vencer` ausente), ou com valor inválido (categoria desconhecida, `dias_para_vencer` não inteiro), o motor **não** converte isso em `False` nem assume vencimento; o caso dispara a `R01` e resulta em `ENCAMINHAR_ANALISE_HUMANA`. A única exceção é `permite_congelamento`: a F02 estabelece que produto sem essa informação no rótulo **não pode ser congelado pela loja**, então `None` equivale a "não autorizado" apenas para a decisão de congelar (isso vem da fonte, não de uma suposição do sistema).
3. **Sem lacunas inventadas:** Nenhuma regra será criada fora dos critérios definidos nas sínteses de `F01` e `F02`.
4. **Salvaguarda do motor:** se, por algum motivo, nenhuma regra concluir, o motor devolve `ENCAMINHAR_ANALISE_HUMANA` como conclusão padrão de segurança, sinalizando que foi a salvaguarda. O teste exaustivo (`test_caso_26`) garante que isso nunca ocorre no domínio previsto.

---

## 5. Pendências de Fonte (tratadas por encaminhamento humano)
Pontos que as fontes não definem. Em vez de criar uma regra sem respaldo, o sistema encaminha o caso para análise humana:

| Pendência | O que as fontes dizem | Tratamento |
| :--- | :--- | :--- |
| Dia 0 sem congelamento aplicável | A F01 define janelas a partir de 1 dia; só a F02 cobre o dia 0 (congelamento de perecível com autorização) | `R15` → análise humana |
| Armazenamento inadequado em `seco_mercearia` ou `padaria_embalada` | A F02 define descarte por quebra de cadeia de frio só para laticínio e carne | `R16` → análise humana |
| Embalagem não íntegra sem estufamento | A F02 manda descartar embalagem perfurada ou com lacre violado, mas `embalagem_integra = False` também inclui amassados, que o fato não distingue | `R05` → análise humana (o encarregado decide se há perfuração ou lacre violado) |
