def taula_cky_prob(gramatica, paraula):
    """
    Construeix la taula de programació dinàmica de CKY probabilística
    taula[i][j] és un diccionari que mapeja no_terminal -> millor probabilitat
    """
    n = len(paraula)
    # Inicialitzem una taula n x n de diccionaris buits
    taula = [[{} for _ in range(n)] for _ in range(n)]

    # Cas base: Subparaules de mida 1
    for i in range(n):
        terminal = paraula[i]
        # Obté probabilitats d'antecedents que deriven aquest terminal
        antecedents = gramatica.antecedents_del_terminal_prob(terminal)

        for variable, probabilitat in antecedents.items():
            taula[i][i][variable] = probabilitat

    # Cas general: Omplim la taula per subparaules de mida creixent de 2 a n
    for mida in range(2, n + 1):
        for i in range(0, n - mida + 1): # Segons la mida, l'índex i no pot superar un marge (per que j estigui dins les dimensions)
            j = i + mida - 1 # Sempre es manté una distància de mida entre i i j

            # Provem totes les particions possibles de paraula[i:j+1]
            for k in range(i, j):
                primera_part = taula[i][k] # de i a k
                segona_part = taula[k + 1][j] # de k a j

                for b in primera_part:
                    for c in segona_part:
                        # Obté regles A -> B C amb les seves probabilitats
                        antecedents = gramatica.antecedents_de_tupla_prob(b, c)

                        for variable, probabilitat_regla in antecedents.items():
                            # Probabilitat conjunta segons el model de PCFG
                            probabilitat = (primera_part[b] * segona_part[c] * probabilitat_regla)
                            # get recupera la millor probabilitat ja guardada per variable a taula[i][j]. Si encara no existeix, retorna 0.0
                            # Això permet comparar i tenir només la millor derivació per a cada no-terminal dins d'aquesta cel·la
                            millor = taula[i][j].get(variable, 0.0)
                            
                            if probabilitat > millor: # Si la probabilitat calculada és millor que l'actual, actualitzem
                                taula[i][j][variable] = probabilitat

    return taula


def cky_prob(gramatica, paraula):
    """
    Retorna la millor probabilitat amb què la gramàtica pot generar la paraula
    si retorna 0.0 la paraula no pertany a la gramàtica
    """
    # Cas especial: la paraula buida només és correcta si la gramàtica l'accepta (compleix restriccions)
    if len(paraula) == 0:
        # Retorna la probabilitat de generar la cadena buida
        return gramatica.probabilitat_buida()

    taula = taula_cky_prob(gramatica, paraula)
    inicial = gramatica.simbol_inicial()

    return taula[0][len(paraula) - 1].get(inicial, 0.0) # Retorna la probabilitat màxima que es pugui generar la paraula desde el símbol inicial (si no és 0.0)