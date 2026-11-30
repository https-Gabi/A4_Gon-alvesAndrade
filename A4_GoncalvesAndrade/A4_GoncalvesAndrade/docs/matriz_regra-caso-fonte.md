# Matriz Regra–Caso–Fonte — Sistema Especialista de Controle de Validade de Alimentos

Todas as **16 regras ativas** (`R01` a `R16`) possuem identificador único, fonte documentada em `docs/escopo_e_fontes.md` e pelo menos um teste automatizado em `tests/test_sistema.py` que afirma explicitamente a aplicação da regra (`assert "Rxx" in res["regras_aplicadas"]`).

## 1. Cobertura das regras

| Regra | Fonte(s) | Resumo da Condição e Conclusão | ID Caso | Nome do Teste (`tests/test_sistema.py`) | Resultado Esperado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **R01** | `F01` | SE rótulo ilegível, alerta sensorial ou dado obrigatório ausente/inválido ENTÃO `ENCAMINHAR_ANALISE_HUMANA` | CT01, CT02, CT22, CT25 | `test_caso_01_rotulo_ilegivel_aciona_r01`, `test_caso_02_dado_ausente_nao_vira_negativo_aciona_r01`, `test_caso_22_dado_obrigatorio_ausente_ou_invalido_vai_para_analise_humana`, `test_caso_25_cli_sem_defaults_favoraveis_encaminha_para_analise_humana` | `ENCAMINHAR_ANALISE_HUMANA` |
| **R02** | `F01` | SE rótulo legível e `dias_para_vencer < 0` ENTÃO deriva `janela_prazo = "vencido"` e conclui `DESCARTAR_IMEDIATAMENTE` | CT03 | `test_caso_03_produto_vencido_aciona_r02` | `DESCARTAR_IMEDIATAMENTE` |
| **R03** | `F02` | SE rótulo legível e `embalagem_estufada == True` ENTÃO deriva risco alto e conclui `DESCARTAR_IMEDIATAMENTE` | CT04 | `test_caso_04_embalagem_estufada_aciona_r03` | `DESCARTAR_IMEDIATAMENTE` |
| **R04** | `F02` | SE rótulo legível, laticínio/carne e `armazenamento_adequado == False` ENTÃO deriva risco alto e conclui `DESCARTAR_IMEDIATAMENTE` | CT05 | `test_caso_05_quebra_cadeia_frio_perecivel_aciona_r04` | `DESCARTAR_IMEDIATAMENTE` |
| **R05** | `F02` | SE rótulo legível, não íntegra (sem estufamento) e `dias_para_vencer >= 0` ENTÃO `ENCAMINHAR_ANALISE_HUMANA` | CT06 | `test_caso_06_embalagem_nao_integra_sem_estufamento_aciona_r05` | `ENCAMINHAR_ANALISE_HUMANA` |
| **R06** | `F01 + F02` | SE rótulo legível, sem alerta sensorial, íntegra, sem estufamento, armazenamento adequado e `dias_para_vencer >= 0` ENTÃO deriva `condicao_fisica_ok = True` | CT07–CT15 | `test_caso_07_seco_prazo_confortavel_aciona_r06_e_r07` (e demais casos válidos) | `condicao_fisica_ok = True` |
| **R07** | `F01` | SE `condicao_fisica_ok`, `seco_mercearia` e `dias_para_vencer > 15` ENTÃO `MANTER_EXPOSICAO_REGULAR` | CT07 | `test_caso_07_seco_prazo_confortavel_aciona_r06_e_r07` | `MANTER_EXPOSICAO_REGULAR` |
| **R08** | `F01` | SE `condicao_fisica_ok`, laticínio/padaria e `dias_para_vencer > 5` ENTÃO `MANTER_EXPOSICAO_REGULAR` | CT08, CT23 | `test_caso_08_laticinio_prazo_confortavel_aciona_r06_e_r08`, `test_caso_23_sustentacao_inclui_regra_derivada_e_ordem_das_rodadas` | `MANTER_EXPOSICAO_REGULAR` |
| **R09** | `F01` | SE `condicao_fisica_ok`, `carne_fresca` e `dias_para_vencer > 3` ENTÃO `MANTER_EXPOSICAO_REGULAR` | CT09 | `test_caso_09_carne_prazo_confortavel_aciona_r06_e_r09` | `MANTER_EXPOSICAO_REGULAR` |
| **R10** | `F01` | SE `condicao_fisica_ok`, `seco_mercearia` e `1 <= dias_para_vencer <= 15` ENTÃO `MOVER_PARA_GIRO_RAPIDO` | CT10 | `test_caso_10_seco_fronteira_15_dias_aciona_r10` | `MOVER_PARA_GIRO_RAPIDO` |
| **R11** | `F01 + F02` | SE `condicao_fisica_ok`, laticínio/padaria em `0..4` dias e `permite_congelamento == True` ENTÃO `TRANSFERIR_PARA_CONGELAMENTO` | CT11 | `test_caso_11_padaria_congelamento_permitido_aciona_r11` | `TRANSFERIR_PARA_CONGELAMENTO` |
| **R12** | `F01 + F02` | SE `condicao_fisica_ok`, `carne_fresca` em `0..3` dias e `permite_congelamento == True` ENTÃO `TRANSFERIR_PARA_CONGELAMENTO` | CT12 | `test_caso_12_carne_congelamento_permitido_aciona_r12` | `TRANSFERIR_PARA_CONGELAMENTO` |
| **R13** | `F01 + F02` | SE `condicao_fisica_ok`, laticínio/padaria em `1..5` dias e (`permite_congelamento` não `True` ou `dias == 5`) ENTÃO `MOVER_PARA_GIRO_RAPIDO` | CT13, CT19, CT21 | `test_caso_13_laticinio_giro_rapido_sem_congelar_aciona_r13`, `test_caso_19_laticinio_cinco_dias_com_congelamento_permitido_aciona_r13`, `test_caso_21_congelamento_ausente_no_rotulo_nao_congela` | `MOVER_PARA_GIRO_RAPIDO` |
| **R14** | `F01 + F02` | SE `condicao_fisica_ok`, `carne_fresca` em `1..3` dias e `permite_congelamento` não `True` ENTÃO `MOVER_PARA_GIRO_RAPIDO` | CT14 | `test_caso_14_carne_giro_rapido_sem_congelar_aciona_r14` | `MOVER_PARA_GIRO_RAPIDO` |
| **R15** | `F01 + F02` | SE `condicao_fisica_ok`, `dias_para_vencer == 0` e sem congelamento aplicável ENTÃO `ENCAMINHAR_ANALISE_HUMANA` | CT15, CT20 | `test_caso_15_perecivel_dia_zero_sem_congelar_aciona_r15_e_sem_loop`, `test_caso_20_seco_dia_zero_aciona_r15` | `ENCAMINHAR_ANALISE_HUMANA` |
| **R16** | `F02` | SE rótulo legível, seco/padaria, `armazenamento_adequado == False` e `dias_para_vencer >= 0` ENTÃO `ENCAMINHAR_ANALISE_HUMANA` | CT16 | `test_caso_16_seco_armazenamento_inadequado_aciona_r16` | `ENCAMINHAR_ANALISE_HUMANA` |

## 2. Casos adicionais: prioridade, robustez e explicação

| ID Caso | Nome do Teste | O que verifica | Resultado Esperado |
| :--- | :--- | :--- | :--- |
| CT17 | `test_caso_17_prioridade_vencido_com_alerta_sensorial_prevalece_descarte` | Conflito real `R01` + `R02`: prevalece o descarte | `DESCARTAR_IMEDIATAMENTE` (sustentado por `R02`) |
| CT18 | `test_caso_18_prioridade_cadeia_frio_com_embalagem_nao_integra_prevalece_descarte` | Conflito real `R04` + `R05`: prevalece o descarte | `DESCARTAR_IMEDIATAMENTE` |
| CT23 | `test_caso_23_sustentacao_inclui_regra_derivada_e_ordem_das_rodadas` | `R06` na rodada 1, `R08` na rodada 2; sustentação inclui `R06` | `regras_sustentacao == ["R06", "R08"]` |
| CT24 | `test_caso_24_fatos_derivados_nao_sao_aceitos_como_entrada` | Fato derivado informado como entrada é rejeitado | `ValueError` |
| CT26 | `test_caso_26_toda_entrada_possivel_gera_conclusao_por_regra_sem_loop` | 32.805 combinações de entrada: todas concluem por regra, sem conclusão padrão e sem loop | conclusão não nula |
| CT27 | `test_caso_27_conflitos_somente_entre_descarte_e_analise_humana` | Não há conflito oculto entre as demais conclusões | conflitos só entre descarte e análise humana |
| CT28 | `test_caso_28_explicacao_contem_os_cinco_itens` | A explicação traz os 5 itens exigidos | texto com os 5 itens |
| CT29 | `test_caso_29_exemplos_favoravel_negativo_e_fronteira_da_execucao` | Os 3 casos de `python src/executar.py` produzem as conclusões esperadas | favorável / negativo / fronteira |

**Resumo:** 29 testes, 16 regras, 100% das regras ativas exercitadas.
