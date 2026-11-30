"""Motor de inferencia por encadeamento a frente com rastreabilidade e controle de ciclos.

O motor e generico: recebe regras como dados e nao conhece o dominio.
Em cada rodada, todas as regras ainda nao aplicadas sao avaliadas sobre uma
copia (snapshot) dos fatos do inicio da rodada; so depois os efeitos sao
aplicados. Assim o resultado nao depende da ordem das regras na lista, e um
fato derivado numa rodada so pode ser usado a partir da rodada seguinte.
"""


def _selecionar_conclusao_principal(conclusoes, prioridades):
    """Seleciona a conclusao principal conforme a politica de prioridades."""
    if not conclusoes:
        return None
    for conclusao in prioridades:
        if conclusao in conclusoes:
            return conclusao
    return conclusoes[0]


def _fechar_dependencias(regras_ids, regras_por_id, origem_fatos):
    """Inclui as regras que derivaram os fatos usados pelas regras de sustentacao."""
    resultado = set()
    pilha = list(regras_ids)
    while pilha:
        rid = pilha.pop()
        if rid in resultado:
            continue
        resultado.add(rid)
        for chave in regras_por_id[rid].get("usa_fatos", []):
            origem = origem_fatos.get(chave)
            if origem and origem not in resultado:
                pilha.append(origem)
    return resultado


def executar_encadeamento_frente(
    fatos_iniciais, regras, prioridades, max_rodadas=20, conclusao_padrao=None
):
    """Executa encadeamento a frente ate nao haver fato ou conclusao nova.

    Impede repeticao infinita: cada regra dispara no maximo uma vez e so sao
    registrados fatos que ainda nao existem (ou mudam de valor) no estado atual.
    """
    fatos_atuais = dict(fatos_iniciais)
    regras_por_id = {r["id"]: r for r in regras}
    regras_ja_aplicadas = set()
    conclusoes_geradas = []
    regras_por_conclusao = {}
    origem_fatos = {}
    trilha_testes = []
    fatos_derivados_log = []

    rodada = 0
    houve_mudanca = True

    while houve_mudanca and rodada < max_rodadas:
        rodada += 1
        houve_mudanca = False
        snapshot = dict(fatos_atuais)
        registros = []
        disparadas = []

        for regra in regras:
            regra_id = regra["id"]
            if regra_id in regras_ja_aplicadas:
                continue  # ja aplicada: nao e testada de novo
            if bool(regra["condicao"](snapshot)):
                registro = {
                    "rodada": rodada,
                    "regra_id": regra_id,
                    "aplicada": True,
                    "fontes": regra["fontes"],
                    "novos_fatos": {},
                    "conclusao": None,
                }
                disparadas.append((regra, registro))
            else:
                registro = {
                    "rodada": rodada,
                    "regra_id": regra_id,
                    "aplicada": False,
                    "motivo": "condicoes nao satisfeitas com os fatos desta rodada",
                }
            registros.append(registro)

        for regra, registro in disparadas:
            regra_id = regra["id"]
            regras_ja_aplicadas.add(regra_id)

            for chave, valor in regra.get("fatos_derivados", {}).items():
                if chave not in fatos_atuais or fatos_atuais[chave] != valor:
                    fatos_atuais[chave] = valor
                    registro["novos_fatos"][chave] = valor
                    origem_fatos.setdefault(chave, regra_id)
                    houve_mudanca = True
                    fatos_derivados_log.append(
                        {
                            "rodada": rodada,
                            "regra_id": regra_id,
                            "chave": chave,
                            "valor": valor,
                        }
                    )

            conclusao = regra.get("conclusao")
            if conclusao:
                if conclusao not in conclusoes_geradas:
                    conclusoes_geradas.append(conclusao)
                    registro["conclusao"] = conclusao
                    houve_mudanca = True
                regras_por_conclusao.setdefault(conclusao, []).append(regra_id)

        trilha_testes.extend(registros)

    atingiu_limite = rodada >= max_rodadas and houve_mudanca

    conclusao_principal = _selecionar_conclusao_principal(conclusoes_geradas, prioridades)
    usou_conclusao_padrao = False
    motivo_sem_conclusao = None
    regras_sustentacao = []

    if conclusao_principal is not None:
        base = regras_por_conclusao.get(conclusao_principal, [])
        todas = _fechar_dependencias(base, regras_por_id, origem_fatos)
        regras_sustentacao = [r["id"] for r in regras if r["id"] in todas]
    elif conclusao_padrao is not None:
        conclusao_principal = conclusao_padrao
        conclusoes_geradas = [conclusao_padrao]
        usou_conclusao_padrao = True
        motivo_sem_conclusao = (
            "Nenhuma regra aplicavel aos fatos informados; aplicada a conclusao "
            "padrao de seguranca (analise humana)."
        )
    else:
        motivo_sem_conclusao = (
            "Nenhuma regra gerou conclusao final a partir dos fatos informados."
        )

    return {
        "fatos_iniciais": dict(fatos_iniciais),
        "fatos_finais": fatos_atuais,
        "rodadas_executadas": rodada,
        "atingiu_limite_rodadas": atingiu_limite,
        "trilha_testes": trilha_testes,
        "regras_aplicadas": [r["id"] for r in regras if r["id"] in regras_ja_aplicadas],
        "fatos_derivados": fatos_derivados_log,
        "conclusoes": conclusoes_geradas,
        "regras_por_conclusao": regras_por_conclusao,
        "conclusao_principal": conclusao_principal,
        "regras_sustentacao": regras_sustentacao,
        "usou_conclusao_padrao": usou_conclusao_padrao,
        "motivo_sem_conclusao": motivo_sem_conclusao,
    }
