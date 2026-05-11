from ortools.linear_solver import pywraplp
from itertools import product


def gerar_padroes(tamanho_barra, tamanhos_itens):
    """
    Gera todos os padrões válidos de corte.
    """

    limites = []

    for tamanho in tamanhos_itens:
        limites.append(tamanho_barra // tamanho)

    candidatos = product(*[range(l + 1) for l in limites])

    padroes = []

    for padrao in candidatos:

        total = sum(
            padrao[i] * tamanhos_itens[i]
            for i in range(len(tamanhos_itens))
        )

        if total > 0 and total <= tamanho_barra:

            desperdicio = tamanho_barra - total

            padroes.append({
                "cortes": padrao,
                "desperdicio": desperdicio
            })

    return padroes


def resolver_corte():
    
    # =========================
    # ENTRADA
    # =========================

    tamanho_barra = int(input("Tamanho da barra: "))

    n = int(input("Quantidade de tipos de itens: "))

    tamanhos_itens = []
    demandas = []

    for i in range(n):

        tamanho = int(input(f"Tamanho do item {i+1}: "))
        demanda = int(input(f"Demanda do item {i+1}: "))

        tamanhos_itens.append(tamanho)
        demandas.append(demanda)

    # =========================
    # GERAÇÃO DOS PADRÕES
    # =========================

    padroes = gerar_padroes(
        tamanho_barra,
        tamanhos_itens
    )

    # =========================
    # MODELO
    # =========================

    solver = pywraplp.Solver.CreateSolver("SCIP")

    if not solver:
        print("Solver não disponível.")
        return

    # Variáveis

    x = []

    for j in range(len(padroes)):
        var = solver.IntVar(
            0,
            solver.infinity(),
            f"x_{j}"
        )
        x.append(var)

    # =========================
    # FUNÇÃO OBJETIVO
    # =========================

    objetivo = solver.Objective()

    for j in range(len(padroes)):

        objetivo.SetCoefficient(
            x[j],
            padroes[j]["desperdicio"]
        )

    objetivo.SetMinimization()

    # =========================
    # RESTRIÇÕES
    # =========================

    for i in range(n):

        restricao = solver.RowConstraint(
            demandas[i],
            solver.infinity(),
            f"demanda_{i}"
        )

        for j in range(len(padroes)):

            quantidade_item = padroes[j]["cortes"][i]

            restricao.SetCoefficient(
                x[j],
                quantidade_item
            )

    # =========================
    # RESOLUÇÃO
    # =========================

    status = solver.Solve()

    # =========================
    # RESULTADOS
    # =========================

    if status == pywraplp.Solver.OPTIMAL:

        print("\n========= SOLUÇÃO ÓTIMA =========\n")

        desperdicio_total = 0

        for j in range(len(padroes)):

            valor = int(x[j].solution_value())

            if valor > 0:

                print(f"Padrão {j+1}:")
                print(f"  Cortes: {padroes[j]['cortes']}")
                print(f"  Usado: {valor} vezes")
                print(f"  Desperdício por barra: {padroes[j]['desperdicio']}")
                print()

                desperdicio_total += (
                    valor * padroes[j]["desperdicio"]
                )

        print("=================================")
        print(f"Desperdício total: {desperdicio_total}")

        # =========================
        # MODELO MATEMÁTICO
        # =========================

        print("\n========= MODELO PLI =========\n")

        print("Função Objetivo:")

        funcao = "Min Z = "

        termos = []

        for j in range(len(padroes)):
            termos.append(
                f"{padroes[j]['desperdicio']}x{j}"
            )

        funcao += " + ".join(termos)

        print(funcao)

        print("\nRestrições:")

        for i in range(n):

            termos = []

            for j in range(len(padroes)):

                qtd = padroes[j]["cortes"][i]

                if qtd > 0:
                    termos.append(f"{qtd}x{j}")

            linha = " + ".join(termos)

            linha += f" >= {demandas[i]}"

            print(linha)

        print("\nVariáveis:")
        print("xj >= 0 e inteiras")

    else:
        print("Não foi encontrada solução ótima.")


resolver_corte()