"""Base de conhecimento do Sistema Especialista de Controle de Validade de Alimentos.

Aqui ficam apenas dados e conhecimento: fatos de entrada, fontes, politica de
prioridade e as regras R01 a R16. O motor (inferencia.py) nao conhece nenhuma
regra especifica; trocar uma regra nao exige alterar o motor.
"""

FONTES = {
    "F01": {
        "titulo": "POP-EST-04: Rotatividade PEPS, Prazos de Giro Rapido e Criterios de Retirada de Gondola",
        "origem": "Equipe de Operacoes e Logistica Interna - Mercearia Boa Compra (ficticio)",
        "versao_data": "v2.1 - Agosto de 2026",
    },
    "F02": {
        "titulo": "Guia Tecnico Simplificado de Integridade de Embalagens e Cadeia de Frio no Varejo Alimenticio",
        "origem": "Coordenacao Tecnica de Qualidade Alimentar (ficticio)",
        "versao_data": "v1.0 - Setembro de 2026",
    },
}

# Fatos de entrada aceitos pelo sistema (qualquer outra chave e rejeitada).
FATOS_ENTRADA = [
    "dados_rotulo_legiveis",
    "categoria_alimento",
    "dias_para_vencer",
    "embalagem_integra",
    "embalagem_estufada",
    "armazenamento_adequado",
    "permite_congelamento",
    "alerta_sensorial_manual",
]

# Obrigatorios: se ausentes (None) ou invalidos, o caso vai para analise humana.
# permite_congelamento NAO e obrigatorio: pela F02, ausencia dessa informacao no
# rotulo significa "a loja nao pode congelar" (nao e tratada como dado faltante).
FATOS_OBRIGATORIOS = [f for f in FATOS_ENTRADA if f != "permite_congelamento"]
CAMPOS_BOOLEANOS = [
    "dados_rotulo_legiveis",
    "embalagem_integra",
    "embalagem_estufada",
    "armazenamento_adequado",
    "permite_congelamento",
    "alerta_sensorial_manual",
]

CATEGORIAS_VALIDAS = {
    "seco_mercearia",
    "laticinio_resfriado",
    "carne_fresca",
    "padaria_embalada",
}
CATEGORIAS_PERECIVEIS_FRIO = {"laticinio_resfriado", "carne_fresca"}
CATEGORIAS_LATICINIO_PADARIA = {"laticinio_resfriado", "padaria_embalada"}

# Politica de prioridade (do mais restritivo/seguro para o menos).
# Conflitos reais existem apenas entre DESCARTAR_IMEDIATAMENTE e
# ENCAMINHAR_ANALISE_HUMANA (ex.: produto vencido com alerta sensorial).
# As regras favoraveis (R07-R14) sao mutuamente exclusivas entre si e com
# as demais (verificado pelo teste exaustivo em tests/test_sistema.py).
PRIORIDADE_CONCLUSOES = [
    "DESCARTAR_IMEDIATAMENTE",
    "ENCAMINHAR_ANALISE_HUMANA",
    "TRANSFERIR_PARA_CONGELAMENTO",
    "MOVER_PARA_GIRO_RAPIDO",
    "MANTER_EXPOSICAO_REGULAR",
]

# Salvaguarda do motor: usada somente se nenhuma regra concluir (nao deve ocorrer
# no dominio previsto; o teste exaustivo garante isso).
CONCLUSAO_PADRAO = "ENCAMINHAR_ANALISE_HUMANA"


def _dias_validos(fatos):
    dias = fatos.get("dias_para_vencer")
    return isinstance(dias, int) and not isinstance(dias, bool)


def motivos_encaminhamento_humano(fatos):
    """Lista objetiva dos motivos que levam a R01 (vazia = nenhum motivo)."""
    motivos = []
    for campo in FATOS_OBRIGATORIOS:
        if fatos.get(campo) is None:
            motivos.append(f"{campo} ausente (None)")
    for campo in CAMPOS_BOOLEANOS:
        valor = fatos.get(campo)
        if valor is not None and not isinstance(valor, bool):
            motivos.append(f"{campo} invalido ({valor!r})")
    categoria = fatos.get("categoria_alimento")
    if categoria is not None and categoria not in CATEGORIAS_VALIDAS:
        motivos.append(f"categoria_alimento desconhecida ({categoria!r})")
    if fatos.get("dias_para_vencer") is not None and not _dias_validos(fatos):
        motivos.append(f"dias_para_vencer invalido ({fatos.get('dias_para_vencer')!r})")
    if fatos.get("dados_rotulo_legiveis") is False:
        motivos.append("rotulo ilegivel")
    if fatos.get("alerta_sensorial_manual") is True:
        motivos.append("alerta sensorial relatado pelo operador")
    return motivos


def _avaliar_r01(fatos):
    return bool(motivos_encaminhamento_humano(fatos))


def _avaliar_r02(fatos):
    return (
        fatos.get("dados_rotulo_legiveis") is True
        and _dias_validos(fatos)
        and fatos["dias_para_vencer"] < 0
    )


def _avaliar_r03(fatos):
    return (
        fatos.get("dados_rotulo_legiveis") is True
        and fatos.get("embalagem_estufada") is True
    )


def _avaliar_r04(fatos):
    return (
        fatos.get("dados_rotulo_legiveis") is True
        and fatos.get("categoria_alimento") in CATEGORIAS_PERECIVEIS_FRIO
        and fatos.get("armazenamento_adequado") is False
    )


def _avaliar_r05(fatos):
    return (
        fatos.get("dados_rotulo_legiveis") is True
        and fatos.get("embalagem_integra") is False
        and fatos.get("embalagem_estufada") is False
        and _dias_validos(fatos)
        and fatos["dias_para_vencer"] >= 0
    )


def _avaliar_r06(fatos):
    return (
        fatos.get("dados_rotulo_legiveis") is True
        and fatos.get("alerta_sensorial_manual") is False
        and fatos.get("embalagem_integra") is True
        and fatos.get("embalagem_estufada") is False
        and fatos.get("armazenamento_adequado") is True
        and _dias_validos(fatos)
        and fatos["dias_para_vencer"] >= 0
    )


def _fisico_ok_e_dias(fatos):
    """Retorna dias (int) se condicao_fisica_ok e dias validos; senao None."""
    if fatos.get("condicao_fisica_ok") is True and _dias_validos(fatos):
        return fatos["dias_para_vencer"]
    return None


def _avaliar_r07(fatos):
    dias = _fisico_ok_e_dias(fatos)
    return (
        dias is not None
        and fatos.get("categoria_alimento") == "seco_mercearia"
        and dias > 15
    )


def _avaliar_r08(fatos):
    dias = _fisico_ok_e_dias(fatos)
    return (
        dias is not None
        and fatos.get("categoria_alimento") in CATEGORIAS_LATICINIO_PADARIA
        and dias > 5
    )


def _avaliar_r09(fatos):
    dias = _fisico_ok_e_dias(fatos)
    return (
        dias is not None
        and fatos.get("categoria_alimento") == "carne_fresca"
        and dias > 3
    )


def _avaliar_r10(fatos):
    dias = _fisico_ok_e_dias(fatos)
    return (
        dias is not None
        and fatos.get("categoria_alimento") == "seco_mercearia"
        and 1 <= dias <= 15
    )


def _avaliar_r11(fatos):
    dias = _fisico_ok_e_dias(fatos)
    return (
        dias is not None
        and fatos.get("categoria_alimento") in CATEGORIAS_LATICINIO_PADARIA
        and 0 <= dias <= 4
        and fatos.get("permite_congelamento") is True
    )


def _avaliar_r12(fatos):
    dias = _fisico_ok_e_dias(fatos)
    return (
        dias is not None
        and fatos.get("categoria_alimento") == "carne_fresca"
        and 0 <= dias <= 3
        and fatos.get("permite_congelamento") is True
    )


def _avaliar_r13(fatos):
    # Em 5 dias o congelamento (F02: ate 4 dias) ja nao se aplica; vale a F01.
    dias = _fisico_ok_e_dias(fatos)
    return (
        dias is not None
        and fatos.get("categoria_alimento") in CATEGORIAS_LATICINIO_PADARIA
        and 1 <= dias <= 5
        and (fatos.get("permite_congelamento") is not True or dias == 5)
    )


def _avaliar_r14(fatos):
    dias = _fisico_ok_e_dias(fatos)
    return (
        dias is not None
        and fatos.get("categoria_alimento") == "carne_fresca"
        and 1 <= dias <= 3
        and fatos.get("permite_congelamento") is not True
    )


def _avaliar_r15(fatos):
    # Dia 0: a F01 so define janelas de 1 dia em diante; apenas a F02 cobre o dia 0
    # (congelamento de pereciveis). Fora disso, nao ha fonte -> analise humana.
    dias = _fisico_ok_e_dias(fatos)
    pode_congelar = (
        fatos.get("categoria_alimento") in CATEGORIAS_PERECIVEIS_FRIO | {"padaria_embalada"}
        and fatos.get("permite_congelamento") is True
    )
    return dias == 0 and not pode_congelar


def _avaliar_r16(fatos):
    return (
        fatos.get("dados_rotulo_legiveis") is True
        and fatos.get("categoria_alimento") in {"seco_mercearia", "padaria_embalada"}
        and fatos.get("armazenamento_adequado") is False
        and _dias_validos(fatos)
        and fatos["dias_para_vencer"] >= 0
    )


REGRAS = [
    {
        "id": "R01",
        "fontes": ["F01"],
        "descricao": "Rotulo ilegivel, alerta sensorial ou dado obrigatorio ausente/invalido encaminha para analise humana",
        "condicao": _avaliar_r01,
        "fatos_derivados": {},
        "usa_fatos": [],
        "conclusao": "ENCAMINHAR_ANALISE_HUMANA",
        "tipo_saida": "encaminhamento_humano",
    },
    {
        "id": "R02",
        "fontes": ["F01"],
        "descricao": "Produto com rotulo legivel e dias_para_vencer < 0 deve ser descartado imediatamente",
        "condicao": _avaliar_r02,
        "fatos_derivados": {"janela_prazo": "vencido"},
        "usa_fatos": [],
        "conclusao": "DESCARTAR_IMEDIATAMENTE",
        "tipo_saida": "negativa_descarte",
    },
    {
        "id": "R03",
        "fontes": ["F02"],
        "descricao": "Embalagem estufada ou vazando exige descarte imediato",
        "condicao": _avaliar_r03,
        "fatos_derivados": {"risco_critico_fisico_ou_prazo": "alto"},
        "usa_fatos": [],
        "conclusao": "DESCARTAR_IMEDIATAMENTE",
        "tipo_saida": "negativa_descarte",
    },
    {
        "id": "R04",
        "fontes": ["F02"],
        "descricao": "Laticinio resfriado ou carne fresca fora do armazenamento adequado exige descarte imediato",
        "condicao": _avaliar_r04,
        "fatos_derivados": {"risco_critico_fisico_ou_prazo": "alto"},
        "usa_fatos": [],
        "conclusao": "DESCARTAR_IMEDIATAMENTE",
        "tipo_saida": "negativa_descarte",
    },
    {
        "id": "R05",
        "fontes": ["F02"],
        "descricao": "Embalagem nao integra (sem estufamento) dentro do prazo: inspecao humana decide se ha perfuracao ou lacre violado",
        "condicao": _avaliar_r05,
        "fatos_derivados": {},
        "usa_fatos": [],
        "conclusao": "ENCAMINHAR_ANALISE_HUMANA",
        "tipo_saida": "encaminhamento_humano",
    },
    {
        "id": "R06",
        "fontes": ["F01", "F02"],
        "descricao": "Deriva condicao_fisica_ok quando rotulo, embalagem, armazenamento e alerta sensorial estao conformes",
        "condicao": _avaliar_r06,
        "fatos_derivados": {"condicao_fisica_ok": True},
        "usa_fatos": [],
        "conclusao": None,
        "tipo_saida": "intermediaria",
    },
    {
        "id": "R07",
        "fontes": ["F01"],
        "descricao": "Seco de mercearia com condicao fisica ok e mais de 15 dias mantem exposicao regular",
        "condicao": _avaliar_r07,
        "fatos_derivados": {"janela_prazo": "confortavel"},
        "usa_fatos": ["condicao_fisica_ok"],
        "conclusao": "MANTER_EXPOSICAO_REGULAR",
        "tipo_saida": "favoravel_viavel",
    },
    {
        "id": "R08",
        "fontes": ["F01"],
        "descricao": "Laticinio resfriado ou padaria embalada com condicao fisica ok e mais de 5 dias mantem exposicao regular",
        "condicao": _avaliar_r08,
        "fatos_derivados": {"janela_prazo": "confortavel"},
        "usa_fatos": ["condicao_fisica_ok"],
        "conclusao": "MANTER_EXPOSICAO_REGULAR",
        "tipo_saida": "favoravel_viavel",
    },
    {
        "id": "R09",
        "fontes": ["F01"],
        "descricao": "Carne fresca com condicao fisica ok e mais de 3 dias mantem exposicao regular",
        "condicao": _avaliar_r09,
        "fatos_derivados": {"janela_prazo": "confortavel"},
        "usa_fatos": ["condicao_fisica_ok"],
        "conclusao": "MANTER_EXPOSICAO_REGULAR",
        "tipo_saida": "favoravel_viavel",
    },
    {
        "id": "R10",
        "fontes": ["F01"],
        "descricao": "Seco de mercearia com condicao fisica ok entre 1 e 15 dias vai para giro rapido",
        "condicao": _avaliar_r10,
        "fatos_derivados": {"janela_prazo": "giro_rapido"},
        "usa_fatos": ["condicao_fisica_ok"],
        "conclusao": "MOVER_PARA_GIRO_RAPIDO",
        "tipo_saida": "favoravel_viavel",
    },
    {
        "id": "R11",
        "fontes": ["F01", "F02"],
        "descricao": "Laticinio ou padaria embalada em ate 4 dias com congelamento permitido vai para congelamento",
        "condicao": _avaliar_r11,
        "fatos_derivados": {},
        "usa_fatos": ["condicao_fisica_ok"],
        "conclusao": "TRANSFERIR_PARA_CONGELAMENTO",
        "tipo_saida": "favoravel_viavel",
    },
    {
        "id": "R12",
        "fontes": ["F01", "F02"],
        "descricao": "Carne fresca em ate 3 dias com congelamento permitido vai para congelamento",
        "condicao": _avaliar_r12,
        "fatos_derivados": {},
        "usa_fatos": ["condicao_fisica_ok"],
        "conclusao": "TRANSFERIR_PARA_CONGELAMENTO",
        "tipo_saida": "favoravel_viavel",
    },
    {
        "id": "R13",
        "fontes": ["F01", "F02"],
        "descricao": "Laticinio ou padaria embalada de 1 a 5 dias vai para giro rapido quando nao ha congelamento permitido (ou com 5 dias, alem da janela de congelamento)",
        "condicao": _avaliar_r13,
        "fatos_derivados": {"janela_prazo": "giro_rapido"},
        "usa_fatos": ["condicao_fisica_ok"],
        "conclusao": "MOVER_PARA_GIRO_RAPIDO",
        "tipo_saida": "favoravel_viavel",
    },
    {
        "id": "R14",
        "fontes": ["F01", "F02"],
        "descricao": "Carne fresca de 1 a 3 dias sem congelamento permitido vai para giro rapido",
        "condicao": _avaliar_r14,
        "fatos_derivados": {"janela_prazo": "giro_rapido"},
        "usa_fatos": ["condicao_fisica_ok"],
        "conclusao": "MOVER_PARA_GIRO_RAPIDO",
        "tipo_saida": "favoravel_viavel",
    },
    {
        "id": "R15",
        "fontes": ["F01", "F02"],
        "descricao": "Item com condicao fisica ok vencendo hoje (0 dias) sem congelamento aplicavel: sem janela definida nas fontes, vai para analise humana",
        "condicao": _avaliar_r15,
        "fatos_derivados": {},
        "usa_fatos": ["condicao_fisica_ok"],
        "conclusao": "ENCAMINHAR_ANALISE_HUMANA",
        "tipo_saida": "encaminhamento_humano",
    },
    {
        "id": "R16",
        "fontes": ["F02"],
        "descricao": "Seco ou padaria embalada fora do armazenamento indicado: a F02 so define descarte para laticinio e carne, entao vai para analise humana",
        "condicao": _avaliar_r16,
        "fatos_derivados": {},
        "usa_fatos": [],
        "conclusao": "ENCAMINHAR_ANALISE_HUMANA",
        "tipo_saida": "encaminhamento_humano",
    },
]
