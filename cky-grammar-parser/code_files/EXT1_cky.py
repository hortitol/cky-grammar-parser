from EXT0_cky import taula_cky
def cky(gramatica, paraula):
    """
    Retorna True si la paraula pertany al llenguatge generat per la gramàtica, i False altrament.
    """
    # Cas especial: la paraula buida només és correcta si la gramàtica l'accepta
    if len(paraula) == 0: 
        return gramatica.accepta_buida() # Aquesta extensió no tracta l'epsilon; per defecte el tipus de gramàtica no FNC retorna False
                                         # tot i que si la gramàtica ja era en FNC aleshores sí que el continua tractant
    
    # Per paraules no buides, construïm la taula CKY i comprovem la cel·la final per veure si hi és el símbol inicial
    taula = taula_cky(gramatica, paraula)
    inicial = gramatica.simbol_inicial()

    return inicial in taula[0][len(paraula) - 1]