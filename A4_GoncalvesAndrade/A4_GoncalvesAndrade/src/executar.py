"""Ponto de execucao e explicacao de casos do Sistema Especialista."""

import sys
from pathlib import Path

RAIZ_PROJETO = Path(__file__).resolve().parent.parent
if str(RAIZ_PROJETO) not in sys.path:
    sys.path.insert(0, str(RAIZ_PROJETO))

from src.base_conhecimento import (
    CONCLUSAO_PADRAO,
    FATOS_ENTRADA,
    FONTES,
    PRIORIDADE_CONCLUSOES,
    REGRAS,
    motivos_encaminhamento_humano,
)
from src.inferencia import executar_encadeamento_frente

CASOS_EXEMPLO = {
    "favoravel": {
        "descricao": "Caso favoravel: laticinio resfriado com 8 dias para vencer e condicoes conformes",
        "fatos": {
            "dados_rotulo_legiveis": True,
            "categoria_alimento": "laticinio_resfriado",
            "dias_para_vencer": 8,
            "embalagem_integra": True,
            "embalagem_estufada": False,
            "armazenamento_adequado": True,
            "permite_congelamento": False,
            "alerta_sensorial_manual": False,
        },
    },
    "negativo": {
        "descricao": "Caso negativo: produto vencido ha 2 dias (descarte imediato)",
        "fatos": {
            "dados_rotulo_legiveis": True,
            "categoria_alimento": "seco_mercearia",
            "dias_para_vencer": -2,
            "embalagem_integra": True,
            "embalagem_estufada": False,
            "armazenamento_adequado": True,
            "permite_congelamento": False,
            "alerta_sensorial_manual": False,
        },
    },
    "fronteira_incompleto": {
        "descricao": "Caso de fronteira/informacao insuficiente: dias_para_vencer ausente no rotulo",
        "fatos": {
            "dados_rotulo_legiveis": True,
            "categoria_alimento": "padaria_embalada",
            "dias_para_vencer": None,
            "embalagem_integra": True,
            "embalagem_estufada": False,
            "armazenamento_adequado": True,
            "permite_congelamento": True,
            "alerta_sensorial_manual": False,
        },
    },
}

AJUDA = """Uso:
  python src/executar.py                      executa os 3 casos de exemplo
  python src/executar.py --caso NOME          executa um exemplo (favoravel, negativo, fronteira_incompleto)
  python src/executar.py chave=valor ...      avalia um caso informado na linha de comando

Chaves aceitas: {chaves}
Valores: true/false (ou sim/nao), numeros inteiros e none. Campo nao informado
conta como AUSENTE (none) e o caso e encaminhado para analise humana.
Exemplo:
  python src/executar.py dados_rotulo_legiveis=true categoria_alimento=seco_mercearia \\
      dias_para_vencer=20 embalagem_integra=true embalagem_estufada=false \\
      armazenamento_adequado=true alerta_sensorial_manual=false
"""


def formatar_explicacao(nome_caso, fatos_iniciais, resultado):
    """Formata a explicacao completa de uma execucao conforme os 5 itens exigidos."""
    linhas = []
    linhas.append("=" * 72)
    linhas.append(f"CASO: {nome_caso}")
    linhas.append("-" * 72)

    # 1. Fatos iniciais
    linhas.append("1. Fatos iniciais:")
    for chave, valor in fatos_iniciais.items():
        linhas.append(f"   - {chave}: {valor!r}")

    # 2. Regras testadas e regras aplicadas (por rodada)
    linhas.append("2. Regras testadas e regras aplicadas:")
    rodadas = sorted({item["rodada"] for item in resultado["trilha_testes"]})
    for rodada in rodadas:
        itens = [i for i in resultado["trilha_testes"] if i["rodada"] == rodada]
        aplicadas = [i for i in itens if i["aplicada"]]
        nao_aplicadas = [i["regra_id"] for i in itens if not i["aplicada"]]
        linhas.append(f"   Rodada {rodada}:")
        for item in aplicadas:
            fontes_str = ", ".join(item.get("fontes", []))
            linhas.append(f"     - {item['regra_id']}: APLICADA (fontes: {fontes_str})")
        if nao_aplicadas:
            linhas.append(
                f"     - Testadas e NAO aplicadas (condicoes nao satisfeitas): "
                f"{', '.join(nao_aplicadas)}"
            )
        if not aplicadas:
            linhas.append("     - Nenhuma regra aplicada: o encadeamento estabilizou.")

    # 3. Fatos derivados
    linhas.append("3. Fatos derivados:")
    if resultado["fatos_derivados"]:
        for fd in resultado["fatos_derivados"]:
            linhas.append(
                f"   - Rodada {fd['rodada']} | {fd['chave']} = {fd['valor']!r} "
                f"(derivado por {fd['regra_id']})"
            )
    else:
        linhas.append("   - Nenhum fato novo derivado.")

    # 4. Conclusao alcancada ou razao objetiva para nao concluir
    linhas.append("4. Conclusao alcancada:")
    if resultado["usou_conclusao_padrao"]:
        linhas.append(f"   - Conclusao padrao de seguranca: {resultado['conclusao_principal']}")
        linhas.append(f"   - Motivo: {resultado['motivo_sem_conclusao']}")
    elif resultado["conclusao_principal"]:
        linhas.append(f"   - Conclusao principal: {resultado['conclusao_principal']}")
        for conclusao in resultado["conclusoes"]:
            if conclusao != resultado["conclusao_principal"]:
                ids = ", ".join(resultado["regras_por_conclusao"].get(conclusao, []))
                linhas.append(
                    f"   - Tambem ativada (menor prioridade, nao prevalece): "
                    f"{conclusao} (por {ids})"
                )
        if "R01" in resultado["regras_aplicadas"]:
            motivos = motivos_encaminhamento_humano(fatos_iniciais)
            linhas.append(f"   - Motivos da R01: {'; '.join(motivos)}")
    else:
        linhas.append(f"   - Sem conclusao final. Motivo: {resultado['motivo_sem_conclusao']}")
    if resultado["atingiu_limite_rodadas"]:
        linhas.append("   - ATENCAO: limite de rodadas atingido.")

    # 5. Identificadores das regras que sustentam a saida
    linhas.append("5. Regras que sustentam a saida:")
    if resultado["regras_sustentacao"]:
        concluidoras = set(
            resultado["regras_por_conclusao"].get(resultado["conclusao_principal"], [])
        )
        for rid in resultado["regras_sustentacao"]:
            regra_obj = next((r for r in REGRAS if r["id"] == rid), None)
            fontes_ids = regra_obj["fontes"] if regra_obj else []
            fontes_detalhes = [
                f"{fid} ({FONTES[fid]['titulo']})" for fid in fontes_ids if fid in FONTES
            ]
            papel = "conclui" if rid in concluidoras else "deriva fato usado"
            linhas.append(f"   - {rid} [{papel}] -> Fontes: {'; '.join(fontes_detalhes)}")
    else:
        linhas.append("   - Nenhuma regra de conclusao sustenta saida.")

    linhas.append("=" * 72)
    return "\n".join(linhas)


def avaliar_caso(fatos_iniciais, nome_caso="Caso Avulso"):
    """Avalia um dicionario de fatos e retorna o resultado bruto e o texto explicado.

    Aceita somente os fatos de entrada da base; fatos derivados nao podem ser
    informados (senao poderiam ser usados para pular regras).
    """
    invalidos = [chave for chave in fatos_iniciais if chave not in FATOS_ENTRADA]
    if invalidos:
        raise ValueError(
            f"fatos nao aceitos como entrada: {', '.join(sorted(invalidos))}. "
            f"Aceitos: {', '.join(FATOS_ENTRADA)}"
        )
    resultado = executar_encadeamento_frente(
        fatos_iniciais=fatos_iniciais,
        regras=REGRAS,
        prioridades=PRIORIDADE_CONCLUSOES,
        conclusao_padrao=CONCLUSAO_PADRAO,
    )
    texto = formatar_explicacao(nome_caso, fatos_iniciais, resultado)
    return resultado, texto


def converter_valor(raw_val):
    baixo = raw_val.strip().lower()
    if baixo in {"none", "null", ""}:
        return None
    if baixo in {"true", "sim", "1"}:
        return True
    if baixo in {"false", "nao", "não", "0"}:
        return False
    try:
        return int(raw_val)
    except ValueError:
        return raw_val


def fatos_a_partir_de_args(tokens):
    """Monta os fatos a partir de pares chave=valor.

    Campos nao informados ficam None (ausentes): nunca assumem valor favoravel.
    """
    fatos = {chave: None for chave in FATOS_ENTRADA}
    for token in tokens:
        if "=" not in token:
            raise ValueError(f"argumento nao reconhecido: {token!r} (use chave=valor)")
        chave, raw_val = token.split("=", 1)
        if chave not in FATOS_ENTRADA:
            raise ValueError(
                f"chave nao aceita: {chave!r}. Aceitas: {', '.join(FATOS_ENTRADA)}"
            )
        fatos[chave] = converter_valor(raw_val)
    return fatos


def main():
    args = sys.argv[1:]
    if not args:
        for chave_caso, payload in CASOS_EXEMPLO.items():
            _, texto = avaliar_caso(payload["fatos"], nome_caso=f"{chave_caso} - {payload['descricao']}")
            print(texto)
        return 0

    if args[0] in {"-h", "--ajuda", "--help"}:
        print(AJUDA.format(chaves=", ".join(FATOS_ENTRADA)))
        return 0

    if args[0] == "--caso":
        if len(args) < 2 or args[1] not in CASOS_EXEMPLO:
            print(f"Caso invalido. Opcoes: {', '.join(CASOS_EXEMPLO)}", file=sys.stderr)
            return 2
        payload = CASOS_EXEMPLO[args[1]]
        _, texto = avaliar_caso(payload["fatos"], nome_caso=f"{args[1]} - {payload['descricao']}")
        print(texto)
        return 0

    try:
        fatos_cli = fatos_a_partir_de_args(args)
        _, texto = avaliar_caso(fatos_cli, nome_caso="Execucao CLI")
    except ValueError as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 2
    print(texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
