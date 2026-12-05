from pytokr import item

class Gramatica:
    def __init__(self):
        # Símbol inicial de la gramàtica
        self._inicial = None

        # Regles en format directe per escriure-les
        self._regles = {}

        # Índexs inversos per a regles terminals: {terminal:antecedents}
        self._terminals = {}

        # Índexs inversos per a regles binàries: {(No-term,No-term): antecedents}
        self._binaries = {}

        # Atributs per tractar l'epsilon (paraula buida):
        self._accepta_buida = False # Si la gramàtica pot generar la cadena buida
        self._inicial_a_dreta = False # Si el símbol inicial apareix a la dreta d'alguna regla


    def simbol_inicial(self):
        return self._inicial

    def antecedents_del_terminal(self, terminal):
        # Retorna els no terminals A que deriven directament el terminal
        return self._terminals.get(terminal, set())

    def antecedents_de_tupla(self, esquerra, dreta):
        # Retorna els no terminals A que deriven la parella (esquerra, dreta)
        return self._binaries.get((esquerra, dreta), set())
    
    def accepta_buida(self):
        return self._accepta_buida

    def _es_no_terminal(self, simbol):
        # Definició de no terminal: un sol caràcter majúscula (A, B, C...) segons la nostra decisió de disseny
        return simbol.isalpha() and len(simbol) == 1 and simbol.isupper()

    def _es_terminal(self, simbol):
        # Un terminal és un sol caràcter que no és un no-terminal ni un separador
        # del format d'entrada ('|' o '.')
        return len(simbol) == 1 and simbol not in ['|','.'] and not self._es_no_terminal(simbol)

    def _es_epsilon(self, simbol):
        return simbol == 'eps'
    
    def _token_correcte(self, token):
        # Verifica que un token sigui una alternativa vàlida en FNC:
        # - Un terminal a
        # - Una parella de no terminals AB (dos caràcters majúsculs JUNTS)
        # - L'etiqueta eps (epsilon)
        return (self._es_epsilon(token) or self._es_terminal(token) or (len(token) == 2 and self._es_no_terminal(token[0]) and self._es_no_terminal(token[1])))
    
    def _consumeix_fins_punt(self, token_actual=None):
        # Consumeix tokens fins trobar el punt final d'una regla ('.')
        while token_actual != '.':
            token_actual = item()

    def _consumeix_resta(self, regles_restants, token_actual=None):
        # Consumeix la resta de l'entrada corresponent a les regles que falten quan hi ha un error
        # Si ja hi ha un token llegit de la regla actual (token_actual), el primer pas és consumir fins al punt que tanca aquesta regla
        if token_actual is not None:
            self._consumeix_fins_punt(token_actual)

        # Després es consumeixen les regles completes que queden
        for _ in range(regles_restants):
            self._consumeix_fins_punt()

    def _error_format(self, token_actual=None, regles_restants=0):
        # Mostra un missatge d'error de format i consumeix la resta d'entrada
        print("Error de la Gramàtica: Les regles no estan en format correcte o en Forma Normal de Chomsky")
        self._consumeix_resta(regles_restants, token_actual)
        return -1
    
    def _error_epsilon(self, token_actual=None, regles_restants=0):
        # Error específic quan apareix 'eps' en una posició no permesa
        print("Error de la Gramàtica: Epsilon només pot aparèixer com a successor del símbol inicial")
        self._consumeix_resta(regles_restants, token_actual)
        return -1

    def _error_inicial_dreta_amb_epsilon(self, token_actual=None, regles_restants=0):
        # Error quan el símbol inicial deriva epsilon i apareix a la dreta d'una altra regla
        print("Error de la Gramàtica: Si el símbol inicial deriva epsilon, no pot aparèixer a la dreta de cap regla")
        self._consumeix_resta(regles_restants, token_actual)
        return -1
    
    def _error_simbol_inicial(self, regles_restants):
        # Error quan el símbol inicial no és un no-terminal vàlid
        print("Error de la Gramàtica: El símbol inicial no és correcte")
        self._consumeix_resta(regles_restants)
        return -1

    def _comprova_restriccions_epsilon(self, antecedent, dreta, regles_restants):
        # Comprova les restriccions de l'epsilon
        
        # Si la dreta és eps, només és acceptada si l'antecedent és el símbol inicial
        #   i si el símbol inicial no apareix a la dreta d'una altra regla
        if self._es_epsilon(dreta):
            if antecedent != self._inicial:
                return self._error_epsilon(dreta, regles_restants)

            if self._inicial_a_dreta:
                return self._error_inicial_dreta_amb_epsilon(dreta, regles_restants)

            self._accepta_buida = True
        
        # Si la dreta conté el símbol inicial i ja s'ha acceptat epsilon, és error
        elif self._inicial in dreta:
            if self._accepta_buida:
                return self._error_inicial_dreta_amb_epsilon(dreta, regles_restants)

            self._inicial_a_dreta = True

        return 1
    

    def _guarda_regla(self, antecedent, dreta):
        # Guarda la regla al diccionari general i actualitza els índexs inversos
        if antecedent not in self._regles:
            self._regles[antecedent] = []
        self._regles[antecedent].append(dreta)

        # eps no es guarda als índexs inversos, només a _regles
        if self._es_epsilon(dreta):
            return

        # Guarda la regla en l'índex corresponent segons si és terminal o binària
        elif  self._es_terminal(dreta):
            if dreta not in self._terminals:
                self._terminals[dreta] = set()

            self._terminals[dreta].add(antecedent)

        else:
            tupla = tuple(dreta)
            if tupla not in self._binaries:
                self._binaries[tupla] = set()

            self._binaries[tupla].add(antecedent)

    def llegeix(self):
        # Llegeix la gramàtica des de l'entrada amb item() seguint un format esperat
        self._inicial = item()
        nombre_regles = int(item())

        # Comprovem que el símbol inicial sigui un no-terminal vàlid
        if not self._es_no_terminal(self._inicial):
            return self._error_simbol_inicial(nombre_regles)

        for i in range(nombre_regles): # Per cada regla
            antecedent = item()
            fletxa = item()
            regles_restants = nombre_regles - i - 1

            # L'antecedent ha de ser un no-terminal i ha d'estar seguit de '->'
            if not self._es_no_terminal(antecedent) or fletxa != '->':
                return self._error_format(fletxa, regles_restants)

            alternatives = [] # Llista de successors que pot derivar l'antecedent
            token = item()

            # Cada alternativa s'ha de validar amb _token_correcte
            if not self._token_correcte(token):
                return self._error_format(token, regles_restants)

            # I s'ha de comprovar que es compleixin les restriccions de l'epsilon
            if self._comprova_restriccions_epsilon(antecedent, token, regles_restants) == -1:
                return -1

            alternatives.append(token)
            token = item()

            # S'agrupen les alternatives fins trobar el punt final de regla, assegurant-se de que el format és correcte en tot moment, si no, error
            while token != '.':
                # Després de qualsevol alternativa hi ha d'haver un separador
                if token != '|':
                    return self._error_format(token, regles_restants)
                token = item()

                if not self._token_correcte(token):
                    return self._error_format(token, regles_restants)

                if self._comprova_restriccions_epsilon(antecedent, token, regles_restants) == -1:
                    return -1

                alternatives.append(token)
                token = item()

            # Si no hi ha hagut cap problema (format correcte), guarda totes les alternatives per aquest antecedent
            for token in alternatives:
                self._guarda_regla(antecedent, token)

        return 1


    def escriu(self):
        # Escriu la gramàtica en un format entenible similar a l'entrada
        print('    Símbol inicial:', self._inicial)
        for antecedent in sorted(self._regles.keys()):
            alternatives = []

            for dreta in self._regles[antecedent]:
                alternatives.append(dreta)

            print('   ',antecedent, ' -> ', ' | '.join(alternatives), ' .')