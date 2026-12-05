def taula_cky(gramatica, paraula):
    """
    Construeix la taula de programació dinàmica de CKY.
    taula[i][j] conté el conjunt de no terminals que generen la subparaula paraula[i:j+1].
    """
    n = len(paraula)
    # Inicialitzem una taula n x n de conjunts buits
    taula = [[set() for _ in range(n)] for _ in range(n)]
    
    # Cas base: Subparaules de mida 1 - Cada lletra sola només pot ser generada pels antecedents
    # que deriven directament aquell terminal
    for i in range(n):
        terminal = paraula[i]
        antecedents = gramatica.antecedents_del_terminal(terminal)
        taula[i][i].update(antecedents)

    # Cas general: Omplim la taula per subparaules de mida creixent de 2 a n
    for mida in range(2, n + 1):
        for i in range(0, n - mida + 1): # Segons la mida, l'índex i no pot superar un marge (per que j estigui dins les dimensions)
            j = i + mida - 1 # Sempre es manté una distància de mida entre i i j

            # Provem totes les particions possibles de paraula[i:j+1]
            for k in range(i, j):
                var_primera_part = taula[i][k] # de i a k
                var_segona_part = taula[k + 1][j] # de k a j

                # Si B genera la part esquerra i C la dreta, mirem quins
                # antecedents A poden produir la parella (B, C)
                for b in var_primera_part:
                    for c in var_segona_part:
                        antecedents = gramatica.antecedents_de_tupla(b, c)
                        taula[i][j].update(antecedents)
    return taula


def cky(gramatica, paraula):
    """
    Retorna True si la paraula pertany al llenguatge generat per la gramàtica, i False altrament.
    """
    # Cas especial: la paraula buida només és correcta si la gramàtica l'accepta
    if len(paraula) == 0:
        return gramatica.accepta_buida()

    # Per paraules no buides, construïm la taula CKY i comprovem la cel·la final per veure si hi és el símbol inicial
    taula = taula_cky(gramatica, paraula)
    inicial = gramatica.simbol_inicial()

    return inicial in taula[0][len(paraula) - 1]