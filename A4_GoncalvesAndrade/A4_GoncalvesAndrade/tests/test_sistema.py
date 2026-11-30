"""Testes automatizados do Sistema Especialista de Controle de Validade de Alimentos."""

import sys
from pathlib import Path

RAIZ_PROJETO = Path(__file__).resolve().parent.parent
if str(RAIZ_PROJETO) not in sys.path:
    sys.path.insert(0, str(RAIZ_PROJETO))

import itertools

from src.base_conhecimento import (
    CONCLUSAO_PADRAO,
    FATOS_OBRIGATORIOS,
    PRIORIDADE_CONCLUSOES,
    REGRAS,
)
from src.executar import CASOS_EXEMPLO, avaliar_caso, fatos_a_partir_de_args
from src.inferencia import executar_encadeamento_frente


def _fatos_base(**overrides):
    base = {
        "dados_rotulo_legiveis": True,
        "categoria_alimento": "seco_mercearia",
        "dias_para_vencer": 20,
        "embalagem_integra": True,
        "embalagem_estufada": False,
        "armazenamento_adequado": True,
        "permite_congelamento": False,
        "alerta_sensorial_manual": False,
    }
    base.update(overrides)
    return base


def test_caso_01_rotulo_ilegivel_aciona_r01():
    fatos = _fatos_base(dados_rotulo_legiveis=False)
    res, _ = avaliar_caso(fatos, "CT01")
    assert res["conclusao_principal"] == "ENCAMINHAR_ANALISE_HUMANA"
    assert "R01" in res["regras_aplicadas"]


def test_caso_02_dado_ausente_nao_vira_negativo_aciona_r01():
    fatos = _fatos_base(dias_para_vencer=None)
    res, _ = avaliar_caso(fatos, "CT02")
    assert res["conclusao_principal"] == "ENCAMINHAR_ANALISE_HUMANA"
    assert "R01" in res["regras_aplicadas"]


def test_caso_03_produto_vencido_aciona_r02():
    fatos = _fatos_base(dias_para_vencer=-1)
    res, _ = avaliar_caso(fatos, "CT03")
    assert res["conclusao_principal"] == "DESCARTAR_IMEDIATAMENTE"
    assert "R02" in res["regras_aplicadas"]
    assert res["fatos_finais"].get("janela_prazo") == "vencido"


def test_caso_04_embalagem_estufada_aciona_r03():
    fatos = _fatos_base(
        categoria_alimento="laticinio_resfriado",
        dias_para_vencer=10,
        embalagem_estufada=True,
    )
    res, _ = avaliar_caso(fatos, "CT04")
    assert res["conclusao_principal"] == "DESCARTAR_IMEDIATAMENTE"
    assert "R03" in res["regras_aplicadas"]
    assert res["fatos_finais"].get("risco_critico_fisico_ou_prazo") == "alto"


def test_caso_05_quebra_cadeia_frio_perecivel_aciona_r04():
    fatos = _fatos_base(
        categoria_alimento="carne_fresca",
        dias_para_vencer=5,
        armazenamento_adequado=False,
    )
    res, _ = avaliar_caso(fatos, "CT05")
    assert res["conclusao_principal"] == "DESCARTAR_IMEDIATAMENTE"
    assert "R04" in res["regras_aplicadas"]


def test_caso_06_embalagem_nao_integra_sem_estufamento_aciona_r05():
    fatos = _fatos_base(
        dias_para_vencer=12,
        embalagem_integra=False,
        embalagem_estufada=False,
    )
    res, _ = avaliar_caso(fatos, "CT06")
    assert res["conclusao_principal"] == "ENCAMINHAR_ANALISE_HUMANA"
    assert "R05" in res["regras_aplicadas"]


def test_caso_07_seco_prazo_confortavel_aciona_r06_e_r07():
    fatos = _fatos_base(categoria_alimento="seco_mercearia", dias_para_vencer=16)
    res, _ = avaliar_caso(fatos, "CT07")
    assert res["conclusao_principal"] == "MANTER_EXPOSICAO_REGULAR"
    assert "R06" in res["regras_aplicadas"]
    assert "R07" in res["regras_aplicadas"]
    assert res["fatos_finais"].get("condicao_fisica_ok") is True


def test_caso_08_laticinio_prazo_confortavel_aciona_r06_e_r08():
    fatos = _fatos_base(categoria_alimento="laticinio_resfriado", dias_para_vencer=6)
    res, _ = avaliar_caso(fatos, "CT08")
    assert res["conclusao_principal"] == "MANTER_EXPOSICAO_REGULAR"
    assert "R06" in res["regras_aplicadas"]
    assert "R08" in res["regras_aplicadas"]


def test_caso_09_carne_prazo_confortavel_aciona_r06_e_r09():
    fatos = _fatos_base(categoria_alimento="carne_fresca", dias_para_vencer=4)
    res, _ = avaliar_caso(fatos, "CT09")
    assert res["conclusao_principal"] == "MANTER_EXPOSICAO_REGULAR"
    assert "R06" in res["regras_aplicadas"]
    assert "R09" in res["regras_aplicadas"]


def test_caso_10_seco_fronteira_15_dias_aciona_r10():
    fatos = _fatos_base(categoria_alimento="seco_mercearia", dias_para_vencer=15)
    res, _ = avaliar_caso(fatos, "CT10")
    assert res["conclusao_principal"] == "MOVER_PARA_GIRO_RAPIDO"
    assert "R06" in res["regras_aplicadas"]
    assert "R10" in res["regras_aplicadas"]


def test_caso_11_padaria_congelamento_permitido_aciona_r11():
    fatos = _fatos_base(
        categoria_alimento="padaria_embalada",
        dias_para_vencer=2,
        permite_congelamento=True,
    )
    res, _ = avaliar_caso(fatos, "CT11")
    assert res["conclusao_principal"] == "TRANSFERIR_PARA_CONGELAMENTO"
    assert "R06" in res["regras_aplicadas"]
    assert "R11" in res["regras_aplicadas"]


def test_caso_12_carne_congelamento_permitido_aciona_r12():
    fatos = _fatos_base(
        categoria_alimento="carne_fresca",
        dias_para_vencer=1,
        permite_congelamento=True,
    )
    res, _ = avaliar_caso(fatos, "CT12")
    assert res["conclusao_principal"] == "TRANSFERIR_PARA_CONGELAMENTO"
    assert "R06" in res["regras_aplicadas"]
    assert "R12" in res["regras_aplicadas"]


def test_caso_13_laticinio_giro_rapido_sem_congelar_aciona_r13():
    fatos = _fatos_base(
        categoria_alimento="laticinio_resfriado",
        dias_para_vencer=3,
        permite_congelamento=False,
    )
    res, _ = avaliar_caso(fatos, "CT13")
    assert res["conclusao_principal"] == "MOVER_PARA_GIRO_RAPIDO"
    assert "R06" in res["regras_aplicadas"]
    assert "R13" in res["regras_aplicadas"]


def test_caso_14_carne_giro_rapido_sem_congelar_aciona_r14():
    fatos = _fatos_base(
        categoria_alimento="carne_fresca",
        dias_para_vencer=2,
        permite_congelamento=False,
    )
    res, _ = avaliar_caso(fatos, "CT14")
    assert res["conclusao_principal"] == "MOVER_PARA_GIRO_RAPIDO"
    assert "R06" in res["regras_aplicadas"]
    assert "R14" in res["regras_aplicadas"]


def test_caso_15_perecivel_dia_zero_sem_congelar_aciona_r15_e_sem_loop():
    fatos = _fatos_base(
        categoria_alimento="padaria_embalada",
        dias_para_vencer=0,
        permite_congelamento=False,
    )
    res = executar_encadeamento_frente(
        fatos_iniciais=fatos,
        regras=REGRAS,
        prioridades=PRIORIDADE_CONCLUSOES,
    )
    assert res["conclusao_principal"] == "ENCAMINHAR_ANALISE_HUMANA"
    assert "R06" in res["regras_aplicadas"]
    assert "R15" in res["regras_aplicadas"]
    assert res["atingiu_limite_rodadas"] is False
    assert res["rodadas_executadas"] <= 5


def test_caso_16_seco_armazenamento_inadequado_aciona_r16():
    fatos = _fatos_base(categoria_alimento="seco_mercearia", armazenamento_adequado=False)
    res, _ = avaliar_caso(fatos, "CT16")
    assert res["conclusao_principal"] == "ENCAMINHAR_ANALISE_HUMANA"
    assert "R16" in res["regras_aplicadas"]
    assert "R04" not in res["regras_aplicadas"]
    assert "R06" not in res["regras_aplicadas"]
    assert res["usou_conclusao_padrao"] is False


def test_caso_17_prioridade_vencido_com_alerta_sensorial_prevalece_descarte():
    fatos = _fatos_base(dias_para_vencer=-1, alerta_sensorial_manual=True)
    res, _ = avaliar_caso(fatos, "CT17")
    assert "R01" in res["regras_aplicadas"]
    assert "R02" in res["regras_aplicadas"]
    assert "ENCAMINHAR_ANALISE_HUMANA" in res["conclusoes"]
    assert res["conclusao_principal"] == "DESCARTAR_IMEDIATAMENTE"
    assert res["regras_sustentacao"] == ["R02"]


def test_caso_18_prioridade_cadeia_frio_com_embalagem_nao_integra_prevalece_descarte():
    fatos = _fatos_base(
        categoria_alimento="carne_fresca",
        dias_para_vencer=5,
        embalagem_integra=False,
        armazenamento_adequado=False,
    )
    res, _ = avaliar_caso(fatos, "CT18")
    assert "R04" in res["regras_aplicadas"]
    assert "R05" in res["regras_aplicadas"]
    assert res["conclusao_principal"] == "DESCARTAR_IMEDIATAMENTE"


def test_caso_19_laticinio_cinco_dias_com_congelamento_permitido_aciona_r13():
    fatos = _fatos_base(
        categoria_alimento="laticinio_resfriado",
        dias_para_vencer=5,
        permite_congelamento=True,
    )
    res, _ = avaliar_caso(fatos, "CT19")
    assert res["conclusao_principal"] == "MOVER_PARA_GIRO_RAPIDO"
    assert "R13" in res["regras_aplicadas"]
    assert "R11" not in res["regras_aplicadas"]
    assert res["usou_conclusao_padrao"] is False


def test_caso_20_seco_dia_zero_aciona_r15():
    fatos = _fatos_base(categoria_alimento="seco_mercearia", dias_para_vencer=0)
    res, _ = avaliar_caso(fatos, "CT20")
    assert res["conclusao_principal"] == "ENCAMINHAR_ANALISE_HUMANA"
    assert "R15" in res["regras_aplicadas"]
    assert "R10" not in res["regras_aplicadas"]


def test_caso_21_congelamento_ausente_no_rotulo_nao_congela():
    fatos = _fatos_base(
        categoria_alimento="laticinio_resfriado",
        dias_para_vencer=2,
        permite_congelamento=None,
    )
    res, _ = avaliar_caso(fatos, "CT21")
    assert res["conclusao_principal"] == "MOVER_PARA_GIRO_RAPIDO"
    assert "R13" in res["regras_aplicadas"]
    assert "R11" not in res["regras_aplicadas"]


def test_caso_22_dado_obrigatorio_ausente_ou_invalido_vai_para_analise_humana():
    for campo in FATOS_OBRIGATORIOS:
        res, _ = avaliar_caso(_fatos_base(**{campo: None}), f"CT22-{campo}")
        assert res["conclusao_principal"] == "ENCAMINHAR_ANALISE_HUMANA", campo
        assert "R01" in res["regras_aplicadas"], campo
    for invalido in (
        {"categoria_alimento": "hortifruti"},
        {"dias_para_vencer": "abc"},
        {"dias_para_vencer": True},
        {"embalagem_integra": "talvez"},
    ):
        res, _ = avaliar_caso(_fatos_base(**invalido), "CT22-invalido")
        assert res["conclusao_principal"] == "ENCAMINHAR_ANALISE_HUMANA", invalido
        assert "R01" in res["regras_aplicadas"], invalido
        assert res["usou_conclusao_padrao"] is False, invalido


def test_caso_23_sustentacao_inclui_regra_derivada_e_ordem_das_rodadas():
    fatos = _fatos_base(categoria_alimento="laticinio_resfriado", dias_para_vencer=8)
    res, _ = avaliar_caso(fatos, "CT23")
    assert res["regras_sustentacao"] == ["R06", "R08"]
    rodada_de = {i["regra_id"]: i["rodada"] for i in res["trilha_testes"] if i["aplicada"]}
    assert rodada_de["R06"] == 1
    assert rodada_de["R08"] == 2


def test_caso_24_fatos_derivados_nao_sao_aceitos_como_entrada():
    fatos = _fatos_base(dias_para_vencer=-5)
    fatos["condicao_fisica_ok"] = True
    try:
        avaliar_caso(fatos, "CT24")
    except ValueError:
        pass
    else:
        raise AssertionError("fato derivado aceito como entrada")
    try:
        fatos_a_partir_de_args(["condicao_fisica_ok=true"])
    except ValueError:
        pass
    else:
        raise AssertionError("CLI aceitou fato derivado")


def test_caso_25_cli_sem_defaults_favoraveis_encaminha_para_analise_humana():
    fatos = fatos_a_partir_de_args(["categoria_alimento=seco_mercearia", "dias_para_vencer=20"])
    assert fatos["armazenamento_adequado"] is None
    res, _ = avaliar_caso(fatos, "CT25")
    assert res["conclusao_principal"] == "ENCAMINHAR_ANALISE_HUMANA"
    assert "R01" in res["regras_aplicadas"]


_CACHE_EXAUSTIVO = []


def _percorrer_espaco_de_entradas():
    """Gera (fatos, resultado) para todas as combinacoes de valores relevantes."""
    if _CACHE_EXAUSTIVO:
        return _CACHE_EXAUSTIVO
    tri = [True, False, None]
    categorias = ["seco_mercearia", "laticinio_resfriado", "carne_fresca", "padaria_embalada", None]
    dias_possiveis = [-1, 0, 1, 3, 4, 5, 6, 16, None]
    for rot, cat, dias, integra, estuf, arm, perm, alerta in itertools.product(
        tri, categorias, dias_possiveis, tri, tri, tri, tri, tri
    ):
        fatos = {
            "dados_rotulo_legiveis": rot,
            "categoria_alimento": cat,
            "dias_para_vencer": dias,
            "embalagem_integra": integra,
            "embalagem_estufada": estuf,
            "armazenamento_adequado": arm,
            "permite_congelamento": perm,
            "alerta_sensorial_manual": alerta,
        }
        res = executar_encadeamento_frente(
            fatos_iniciais=fatos,
            regras=REGRAS,
            prioridades=PRIORIDADE_CONCLUSOES,
            conclusao_padrao=CONCLUSAO_PADRAO,
        )
        _CACHE_EXAUSTIVO.append((fatos, res))
    return _CACHE_EXAUSTIVO


def test_caso_26_toda_entrada_possivel_gera_conclusao_por_regra_sem_loop():
    for fatos, res in _percorrer_espaco_de_entradas():
        assert res["conclusao_principal"] is not None, fatos
        assert res["usou_conclusao_padrao"] is False, fatos
        assert res["atingiu_limite_rodadas"] is False, fatos
        assert res["rodadas_executadas"] <= 4, fatos


def test_caso_27_conflitos_somente_entre_descarte_e_analise_humana():
    permitido = {"DESCARTAR_IMEDIATAMENTE", "ENCAMINHAR_ANALISE_HUMANA"}
    for fatos, res in _percorrer_espaco_de_entradas():
        conclusoes = set(res["conclusoes"])
        if len(conclusoes) > 1:
            assert conclusoes <= permitido, (fatos, conclusoes)
        # nenhum fato derivado e sobrescrito com valor diferente
        vistos = {}
        for fd in res["fatos_derivados"]:
            assert vistos.setdefault(fd["chave"], fd["valor"]) == fd["valor"], fatos


def test_caso_28_explicacao_contem_os_cinco_itens():
    fatos = _fatos_base(categoria_alimento="laticinio_resfriado", dias_para_vencer=8)
    _, texto = avaliar_caso(fatos, "CT28")
    for item in (
        "1. Fatos iniciais:",
        "2. Regras testadas e regras aplicadas:",
        "3. Fatos derivados:",
        "4. Conclusao alcancada:",
        "5. Regras que sustentam a saida:",
    ):
        assert item in texto, item
    assert "R06: APLICADA" in texto
    assert "R08: APLICADA" in texto


def test_caso_29_exemplos_favoravel_negativo_e_fronteira_da_execucao():
    esperado = {
        "favoravel": "MANTER_EXPOSICAO_REGULAR",
        "negativo": "DESCARTAR_IMEDIATAMENTE",
        "fronteira_incompleto": "ENCAMINHAR_ANALISE_HUMANA",
    }
    assert set(esperado) == set(CASOS_EXEMPLO)
    for nome, conclusao in esperado.items():
        res, _ = avaliar_caso(CASOS_EXEMPLO[nome]["fatos"], nome)
        assert res["conclusao_principal"] == conclusao, nome


def executar_suite():
    testes = [
        (nome, obj)
        for nome, obj in sorted(globals().items())
        if nome.startswith("test_") and callable(obj)
    ]

    passaram = []
    falharam = []

    for nome, funcao in testes:
        try:
            funcao()
            passaram.append(nome)
            print(f"[PASSOU] {nome}")
        except Exception as exc:  # AssertionError ou erro inesperado
            falharam.append((nome, repr(exc)))
            print(f"[FALHOU] {nome} -> {exc!r}")

    print("-" * 60)
    print(f"Total: {len(testes)} | Passaram: {len(passaram)} | Falharam: {len(falharam)}")

    if falharam:
        raise SystemExit(1)


if __name__ == "__main__":
    executar_suite()