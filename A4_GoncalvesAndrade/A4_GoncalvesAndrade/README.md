# Sistema Especialista de Controle de Validade de Alimentos

## 1. Título e Decisão Apoiada
**Título:** Sistema Especialista de Controle de Validade de Alimentos (*Mercearia Boa Compra*, empresa fictícia).

**Decisão apoiada:** apoiar o estoquista na definição da destinação operacional diária de um lote de alimento embalado (manter na prateleira regular, mover para a área de giro rápido, transferir para congelamento interno, descartar imediatamente ou encaminhar para análise humana), com base nos dias restantes até o vencimento, na condição da embalagem e no armazenamento.

## 2. Escopo e Limites
- **Usuário primário:** operador de estoque e reposição de prateleiras da mercearia fictícia.
- **Situação:** conferência matinal diária de lotes fechados e rotulados, antes da abertura da loja.
- **Entradas observáveis:** `dados_rotulo_legiveis`, `categoria_alimento`, `dias_para_vencer`, `embalagem_integra`, `embalagem_estufada`, `armazenamento_adequado`, `permite_congelamento` e `alerta_sensorial_manual`. Só estas chaves são aceitas; fatos derivados não podem ser informados.
- **Saídas possíveis:**
  1. `MANTER_EXPOSICAO_REGULAR` (favorável)
  2. `MOVER_PARA_GIRO_RAPIDO` (favorável)
  3. `TRANSFERIR_PARA_CONGELAMENTO` (favorável)
  4. `DESCARTAR_IMEDIATAMENTE` (negativa/bloqueio)
  5. `ENCAMINHAR_ANALISE_HUMANA` (incerteza, fronteira ou dados insuficientes)
- **Limites explícitos:** o sistema **não** realiza análise microbiológica ou clínica, **não** avalia alimentos a granel ou sem rótulo, **não** define descontos e **não** substitui a inspeção sanitária oficial. Encaminha para análise humana sempre que houver rótulo ilegível, dado obrigatório ausente ou inválido, alerta sensorial relatado pelo operador, ou uma situação que as fontes não definem (ver `docs/escopo_e_fontes.md`, Seção 5).
- **Dados:** todos os casos são fictícios; o sistema não usa dados pessoais.

## 3. Estrutura das Pastas
```text
A4_GoncalvesAndrade/
├── README.md
├── src/
│   ├── base_conhecimento.py   # fontes, fatos de entrada, prioridade e regras R01-R16
│   ├── inferencia.py          # motor de encadeamento à frente (genérico)
│   └── executar.py            # entrada de casos, chamada do motor e explicação
├── tests/
│   └── test_sistema.py        # 29 testes com assert
└── docs/
    ├── escopo_e_fontes.md
    ├── tabela_de_decisao.md
    ├── matriz_regra-caso-fonte.md
    ├── declaracao_uso_ia.md
    └── transcricao_video.md
```

## 4. Requisitos e Instalação
- Python 3.8 ou superior (verificado com Python 3.12).
- Apenas a biblioteca padrão: não há dependências externas, `requirements.txt` nem etapa de instalação.
- Execute os comandos a partir da pasta `A4_GoncalvesAndrade/` (os scripts também funcionam de outro diretório, pois ajustam o caminho sozinhos).

## 5. Como Executar o Sistema
```bash
python src/executar.py                    # os 3 casos de exemplo (favorável, negativo, fronteira)
python src/executar.py --caso favoravel   # um exemplo: favoravel | negativo | fronteira_incompleto
python src/executar.py --ajuda            # lista as chaves aceitas

# caso informado pela linha de comando (campos não informados contam como AUSENTES)
python src/executar.py dados_rotulo_legiveis=true categoria_alimento=seco_mercearia \
    dias_para_vencer=20 embalagem_integra=true embalagem_estufada=false \
    armazenamento_adequado=true alerta_sensorial_manual=false
```
Valores aceitos: `true`/`false` (ou `sim`/`nao`), inteiros e `none`.

## 6. Como Executar os Testes
```bash
python tests/test_sistema.py
```
Saída esperada ao final: `Total: 29 | Passaram: 29 | Falharam: 0`. O código de saída é 0 quando tudo passa e 1 se algum teste falhar.

## 7. Estratégia de Inferência e Justificativa
**Encadeamento à frente.** O operador parte de fatos observados na prateleira (validade, embalagem, temperatura) para descobrir a ação a tomar; não há uma única conclusão-alvo a provar, e sim cinco saídas possíveis. Além disso, o conhecimento tem um passo intermediário real: a `R06` deriva `condicao_fisica_ok`, que as regras `R07` a `R15` consomem.

Como o motor funciona:
- Em cada **rodada**, todas as regras ainda não aplicadas são avaliadas sobre uma cópia dos fatos do início da rodada; só depois os efeitos são aplicados. O resultado não depende da ordem das regras, e um fato derivado numa rodada só é usado na seguinte.
- **Sem repetição:** cada regra dispara no máximo uma vez e só se registra fato novo ou valor alterado. O laço termina quando uma rodada não traz fato nem conclusão nova (há ainda um limite de rodadas).
- **Prioridade:** se mais de uma conclusão for ativada, vale a ordem `DESCARTAR_IMEDIATAMENTE` > `ENCAMINHAR_ANALISE_HUMANA` > `TRANSFERIR_PARA_CONGELAMENTO` > `MOVER_PARA_GIRO_RAPIDO` > `MANTER_EXPOSICAO_REGULAR`. Os conflitos reais só ocorrem entre descarte e análise humana (ex.: vencido com alerta sensorial), e o descarte prevalece. Detalhes em `docs/tabela_de_decisao.md`, Seção 2.
- **Dado ausente nunca vira resposta negativa:** vai para a `R01` e, se o rótulo não estiver legível, nenhuma regra de descarte pode disparar.
- **Salvaguarda:** se nenhuma regra concluir, o motor devolve análise humana e sinaliza isso. O teste exaustivo (`test_caso_26`) mostra que isso não acontece no domínio previsto.

## 8. Exemplos de Casos e Explicações
Cada execução imprime os cinco itens exigidos: fatos iniciais, regras testadas e aplicadas, fatos derivados, conclusão (ou razão para não concluir) e regras que sustentam a saída. Trechos reais (`python src/executar.py`):

**Favorável** — laticínio resfriado, 8 dias, condições conformes:
```text
2. Regras testadas e regras aplicadas:
   Rodada 1:
     - R06: APLICADA (fontes: F01, F02)
     - Testadas e NAO aplicadas (condicoes nao satisfeitas): R01, R02, ... R16
   Rodada 2:
     - R08: APLICADA (fontes: F01)
   Rodada 3:
     - Nenhuma regra aplicada: o encadeamento estabilizou.
3. Fatos derivados:
   - Rodada 1 | condicao_fisica_ok = True (derivado por R06)
   - Rodada 2 | janela_prazo = 'confortavel' (derivado por R08)
4. Conclusao alcancada:
   - Conclusao principal: MANTER_EXPOSICAO_REGULAR
5. Regras que sustentam a saida:
   - R06 [deriva fato usado] -> Fontes: F01 (...); F02 (...)
   - R08 [conclui] -> Fontes: F01 (...)
```

**Negativo** — produto seco vencido há 2 dias:
```text
   Rodada 1:
     - R02: APLICADA (fontes: F01)
3. Fatos derivados:
   - Rodada 1 | janela_prazo = 'vencido' (derivado por R02)
4. Conclusao alcancada:
   - Conclusao principal: DESCARTAR_IMEDIATAMENTE
5. Regras que sustentam a saida:
   - R02 [conclui] -> Fontes: F01 (...)
```

**Fronteira / informação insuficiente** — padaria embalada com `dias_para_vencer` ausente:
```text
   Rodada 1:
     - R01: APLICADA (fontes: F01)
4. Conclusao alcancada:
   - Conclusao principal: ENCAMINHAR_ANALISE_HUMANA
   - Motivos da R01: dias_para_vencer ausente (None)
5. Regras que sustentam a saida:
   - R01 [conclui] -> Fontes: F01 (...)
```

**Conflito resolvido por prioridade** — vencido há 1 dia **e** com alerta sensorial (`R01` + `R02`):
```bash
python src/executar.py dados_rotulo_legiveis=true categoria_alimento=seco_mercearia \
    dias_para_vencer=-1 embalagem_integra=true embalagem_estufada=false \
    armazenamento_adequado=true alerta_sensorial_manual=true
```
A saída mostra `DESCARTAR_IMEDIATAMENTE` como conclusão principal, `ENCAMINHAR_ANALISE_HUMANA` como "também ativada (menor prioridade, não prevalece)" e a `R02` como sustentação.

## 9. Vínculo entre Fontes, Regras e Testes
Duas fontes fictícias documentadas em `docs/escopo_e_fontes.md`: **F01** (POP-EST-04, janelas comerciais e retirada de gôndola) e **F02** (guia de integridade de embalagens e cadeia de frio). A matriz completa, com condição, caso, nome do teste e resultado esperado, está em `docs/matriz_regra-caso-fonte.md`.

| Regra | Fonte | Caso(s) de teste | | Regra | Fonte | Caso(s) de teste |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| R01 | F01 | CT01, CT02, CT22, CT25 | | R09 | F01 | CT09 |
| R02 | F01 | CT03 | | R10 | F01 | CT10 |
| R03 | F02 | CT04 | | R11 | F01 + F02 | CT11 |
| R04 | F02 | CT05 | | R12 | F01 + F02 | CT12 |
| R05 | F02 | CT06 | | R13 | F01 + F02 | CT13, CT19, CT21 |
| R06 | F01 + F02 | CT07–CT15 | | R14 | F01 + F02 | CT14 |
| R07 | F01 | CT07 | | R15 | F01 + F02 | CT15, CT20 |
| R08 | F01 | CT08, CT23 | | R16 | F02 | CT16 |

Os casos CT17 e CT18 testam a prioridade em conflitos reais; CT26 e CT27 percorrem 32.805 combinações de entrada e garantem que toda entrada gera conclusão por regra, sem conflito oculto.

## 10. Limitações Conhecidas
- Cobre apenas quatro categorias de produtos embalados e rotulados.
- Depende da entrada manual dos fatos pelo estoquista; não lê rótulos nem sensores.
- Não calcula descontos para o giro rápido nem faz análise microbiológica.
- As fontes são fictícias, escritas pela dupla; as janelas de dias não são normas reais.
- Situações que as fontes não definem (dia 0 sem congelamento, armazenamento inadequado em seco ou padaria, embalagem não íntegra sem estufamento) são encaminhadas para análise humana em vez de receberem regra própria (`R15`, `R16`, `R05`).
- `embalagem_integra = False` não distingue amassado de perfurado; por isso a `R05` é conservadora e delega a inspeção ao encarregado.
- A explicação lista as regras não aplicadas, mas não detalha qual condição de cada uma falhou.

## 11. Declaração Resumida de Uso de IA
Foram usadas duas ferramentas de IA: **Google Gemini** (delimitação do escopo, organização da tabela de decisão, rascunho das regras e dos testes iniciais) e **Claude** (análise do sistema e correção para cumprir as orientações da A4: lacunas de regras, prioridade, motor, CLI, testes e documentação). A dupla responde integralmente por cada regra, linha de código, teste e afirmação. O registro completo (finalidade, arquivos afetados, revisão e validação) está em `docs/declaracao_uso_ia.md`.

**Vídeo de demonstração (YouTube, não listado):** ver `docs/transcricao_video.md`.
