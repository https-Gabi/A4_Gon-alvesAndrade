# Tabela de Decisão — Sistema Especialista de Controle de Validade de Alimentos

## 1. Fatos de Entrada e Fatos Derivados

### Fatos de Entrada
- `dados_rotulo_legiveis`: booleano ou `None` (`True`, `False`, `None` se ausente).
- `categoria_alimento`: string ou `None` (`"seco_mercearia"`, `"laticinio_resfriado"`, `"carne_fresca"`, `"padaria_embalada"`; outro valor é inválido).
- `dias_para_vencer`: inteiro ou `None` (dias restantes até o vencimento; `< 0` indica vencido).
- `embalagem_integra`: booleano ou `None` (`True` = íntegra; `False` = avariada/violada/rasgada).
- `embalagem_estufada`: booleano ou `None` (`True` = estufada/vazando; `False` = sem estufamento/vazamento).
- `armazenamento_adequado`: booleano ou `None` (`True` = dentro do padrão exigido; `False` = fora da temperatura/condição adequada).
- `permite_congelamento`: booleano ou `None` (`True` = autorizado no rótulo; `False`/`None` = a loja não pode congelar, conforme F02).
- `alerta_sensorial_manual`: booleano ou `None` (`True` = odor/cor/aspecto suspeito relatado; `False` = sem alteração sensorial relatada).

Todos são obrigatórios, exceto `permite_congelamento`. Qualquer outra chave é rejeitada como entrada.

### Fatos Derivados (Encadeamento à Frente)
- `risco_critico_fisico_ou_prazo`: `"alto"` — derivado por `R03`/`R04` (estufamento ou quebra de armazenamento em perecível de frio).
- `condicao_fisica_ok`: `True` — derivado por `R06`; é **consumido** pelas regras `R07` a `R15` (encadeamento real).
- `janela_prazo`: `"vencido"`, `"confortavel"` ou `"giro_rapido"` — derivado por `R02`, `R07`–`R10`, `R13`, `R14`; serve como registro explicativo e não é consumido por outras regras.

---

## 2. Política de Prioridade e Tratamento de Incerteza

Ordem de prioridade (da maior para a menor):
`DESCARTAR_IMEDIATAMENTE` > `ENCAMINHAR_ANALISE_HUMANA` > `TRANSFERIR_PARA_CONGELAMENTO` > `MOVER_PARA_GIRO_RAPIDO` > `MANTER_EXPOSICAO_REGULAR`.

1. **Conflitos reais:** só existem entre `DESCARTAR_IMEDIATAMENTE` e `ENCAMINHAR_ANALISE_HUMANA`, por exemplo produto vencido com alerta sensorial (`R01` + `R02`), ou carne fora da refrigeração com embalagem avariada (`R04` + `R05`). Nesses casos **prevalece o descarte**: quando o rótulo está legível e um critério de descarte da fonte é satisfeito (F01: vencido é descartado "independentemente da aparência"; F02: estufamento e quebra da cadeia de frio), a análise humana não é necessária para decidir. A conclusão encaminhada continua registrada na explicação como "também ativada".
2. **Incerteza real** (rótulo ilegível, dado obrigatório ausente ou inválido) nunca é tratada como `False` nem como vencimento: dispara `R01` e **não pode** disparar regra de descarte, pois todas elas exigem `dados_rotulo_legiveis == True` e os fatos que usam.
3. **Sem conflito entre os encaminhamentos favoráveis:** `R07`–`R14` têm condições disjuntas entre si e com as regras de descarte e de análise humana (por exemplo, `R11`/`R12` exigem congelamento permitido e `R13`/`R14` exigem o contrário). Por isso não há prioridade a definir entre congelamento, giro rápido e exposição regular. Essa disjunção é verificada exaustivamente por `test_caso_26` e `test_caso_27`.

---

## 3. Quadro de Regras (16 Regras Ativas)

| ID | Fonte | Condições (SE ...) | Fato Derivado / Conclusão (ENTÃO ...) | Tipo de Saída |
| :--- | :--- | :--- | :--- | :--- |
| **R01** | `F01` | algum fato obrigatório `None` ou inválido, ou `dados_rotulo_legiveis == False`, ou `alerta_sensorial_manual == True` | Conclusão: `ENCAMINHAR_ANALISE_HUMANA` | Encaminhamento humano |
| **R02** | `F01` | `dados_rotulo_legiveis == True` e `dias_para_vencer < 0` | Fato derivado: `janela_prazo = "vencido"`; Conclusão: `DESCARTAR_IMEDIATAMENTE` | Negativa / descarte |
| **R03** | `F02` | `dados_rotulo_legiveis == True` e `embalagem_estufada == True` | Fato derivado: `risco_critico_fisico_ou_prazo = "alto"`; Conclusão: `DESCARTAR_IMEDIATAMENTE` | Negativa / descarte |
| **R04** | `F02` | `dados_rotulo_legiveis == True` e `categoria_alimento in ["laticinio_resfriado", "carne_fresca"]` e `armazenamento_adequado == False` | Fato derivado: `risco_critico_fisico_ou_prazo = "alto"`; Conclusão: `DESCARTAR_IMEDIATAMENTE` | Negativa / descarte |
| **R05** | `F02` | `dados_rotulo_legiveis == True` e `embalagem_integra == False` e `embalagem_estufada == False` e `dias_para_vencer >= 0` | Conclusão: `ENCAMINHAR_ANALISE_HUMANA` (a inspeção decide se há perfuração ou lacre violado) | Encaminhamento humano |
| **R06** | `F01 + F02` | `dados_rotulo_legiveis == True` e `alerta_sensorial_manual == False` e `embalagem_integra == True` e `embalagem_estufada == False` e `armazenamento_adequado == True` e `dias_para_vencer >= 0` | Fato derivado: `condicao_fisica_ok = True` | Intermediária (fato) |
| **R07** | `F01` | `condicao_fisica_ok == True` e `categoria_alimento == "seco_mercearia"` e `dias_para_vencer > 15` | Fato derivado: `janela_prazo = "confortavel"`; Conclusão: `MANTER_EXPOSICAO_REGULAR` | Favorável / viável |
| **R08** | `F01` | `condicao_fisica_ok == True` e `categoria_alimento in ["laticinio_resfriado", "padaria_embalada"]` e `dias_para_vencer > 5` | Fato derivado: `janela_prazo = "confortavel"`; Conclusão: `MANTER_EXPOSICAO_REGULAR` | Favorável / viável |
| **R09** | `F01` | `condicao_fisica_ok == True` e `categoria_alimento == "carne_fresca"` e `dias_para_vencer > 3` | Fato derivado: `janela_prazo = "confortavel"`; Conclusão: `MANTER_EXPOSICAO_REGULAR` | Favorável / viável |
| **R10** | `F01` | `condicao_fisica_ok == True` e `categoria_alimento == "seco_mercearia"` e `1 <= dias_para_vencer <= 15` | Fato derivado: `janela_prazo = "giro_rapido"`; Conclusão: `MOVER_PARA_GIRO_RAPIDO` | Favorável / viável |
| **R11** | `F01 + F02` | `condicao_fisica_ok == True` e `categoria_alimento in ["laticinio_resfriado", "padaria_embalada"]` e `0 <= dias_para_vencer <= 4` e `permite_congelamento == True` | Conclusão: `TRANSFERIR_PARA_CONGELAMENTO` | Favorável / viável |
| **R12** | `F01 + F02` | `condicao_fisica_ok == True` e `categoria_alimento == "carne_fresca"` e `0 <= dias_para_vencer <= 3` e `permite_congelamento == True` | Conclusão: `TRANSFERIR_PARA_CONGELAMENTO` | Favorável / viável |
| **R13** | `F01 + F02` | `condicao_fisica_ok == True` e `categoria_alimento in ["laticinio_resfriado", "padaria_embalada"]` e `1 <= dias_para_vencer <= 5` e (`permite_congelamento` não `True` **ou** `dias_para_vencer == 5`) | Fato derivado: `janela_prazo = "giro_rapido"`; Conclusão: `MOVER_PARA_GIRO_RAPIDO` | Favorável / viável |
| **R14** | `F01 + F02` | `condicao_fisica_ok == True` e `categoria_alimento == "carne_fresca"` e `1 <= dias_para_vencer <= 3` e `permite_congelamento` não `True` | Fato derivado: `janela_prazo = "giro_rapido"`; Conclusão: `MOVER_PARA_GIRO_RAPIDO` | Favorável / viável |
| **R15** | `F01 + F02` | `condicao_fisica_ok == True` e `dias_para_vencer == 0` e não (categoria perecível com `permite_congelamento == True`) | Conclusão: `ENCAMINHAR_ANALISE_HUMANA` (sem janela definida nas fontes) | Encaminhamento humano |
| **R16** | `F02` | `dados_rotulo_legiveis == True` e `categoria_alimento in ["seco_mercearia", "padaria_embalada"]` e `armazenamento_adequado == False` e `dias_para_vencer >= 0` | Conclusão: `ENCAMINHAR_ANALISE_HUMANA` (a F02 só define descarte para laticínio e carne) | Encaminhamento humano |

Observação sobre `R13`: com 5 dias, a janela de congelamento da F02 (até 4 dias para laticínio/padaria) já não se aplica; vale a janela de giro rápido da F01, mesmo com `permite_congelamento == True`.

---

## 4. Conferência dos Critérios do Passo 3
- **Quantidade de regras:** 16 regras ativas (mínimo exigido: 12).
- **Conclusões distintas:** 5 saídas (`MANTER_EXPOSICAO_REGULAR`, `MOVER_PARA_GIRO_RAPIDO`, `TRANSFERIR_PARA_CONGELAMENTO`, `DESCARTAR_IMEDIATAMENTE`, `ENCAMINHAR_ANALISE_HUMANA`) (mínimo exigido: 4).
- **Regras com encaminhamento favorável ou viável:** 8 regras (`R07`, `R08`, `R09`, `R10`, `R11`, `R12`, `R13`, `R14`) (mínimo exigido: 3).
- **Ausência de redundância e tratamento de incompletude:** as condições são disjuntas entre as regras favoráveis, e dados ausentes ou inválidos vão para `ENCAMINHAR_ANALISE_HUMANA` em vez de virar descarte automático. O teste exaustivo percorre 32.805 combinações de entrada e confirma que todas recebem conclusão de alguma regra.
