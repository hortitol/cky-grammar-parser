from pytokr import item
from EXT0_gramatica import Gramatica

class No_FNC(Gramatica):
    # Subclasse de Gramatica que llegeix gramàtiques generals sense epsilon (per defecte False de la classe original) 
    # i les transforma automàticament a Forma Normal de Chomsky (FNC)

    def __token_cfg_correcte(self, token):
        # En una CFG general sense epsilon acceptem alternatives com:
        #   A, a, AB, aB, ABC, aBC...
        return (token != 'eps' and token not in ['|', '.', '->'] and '|' not in token and '.' not in token)

    def __error_format_cfg(self, token_actual=None, regles_restants=0):
        # Mostra error de format i consumeix l'entrada restant
        print("Error de la Gramàtica: Les regles no estan en format correcte")
        self._consumeix_resta(regles_restants, token_actual)
        return -1

    def __error_epsilon_cfg(self, token_actual=None, regles_restants=0):
        # Mostra error de format en cas que hi aparegui un eps a una gramàtica sense FNC
        print("Error de la Gramàtica: En ng_no_fnc no s'accepten produccions buides epsilon")
        self._consumeix_resta(regles_restants, token_actual)
        return -1
    
    def llegeix(self):
        # Llegeix una gramàtica general, verifica que sigui sense epsilon, la transforma a FNC i carrega les regles transformades
        inicial = item()
        nombre_regles = int(item())

        # Comprovem que el símbol inicial sigui un no-terminal vàlid
        if not self._es_no_terminal(inicial): # Si el símbol inicial no és correcte, error
            print("Error de la Gramàtica: El símbol inicial no és correcte")
            self._consumeix_resta(nombre_regles)
            return -1

        regles = {}

        for i in range(nombre_regles): 
            antecedent = item()
            fletxa = item()
            regles_restants = nombre_regles - i - 1

            # L'antecedent ha de ser un no-terminal i ha d'estar seguit de '->'
            if not self._es_no_terminal(antecedent) or fletxa != '->':
                return self.__error_format_cfg(fletxa, regles_restants)

            if antecedent not in regles:
                regles[antecedent] = set()
            token = item()

            if token == 'eps': # En aquesta extensió no es tracta l'epsilon
                return self.__error_epsilon_cfg(token, regles_restants)

            # Cada alternativa s'ha de validar amb __token_cfg_correcte
            if not self.__token_cfg_correcte(token):
                return self.__error_format_cfg(token, regles_restants)

            regles[antecedent].add(token)
            token = item()

            # El mateix procés de lectura i verificació que a la extensió 0 afegint lo de l'epsilon
            while token != '.':
                # Després de qualsevol alternativa hi ha d'haver un separador
                if token != '|':
                    return self.__error_format_cfg(token, regles_restants)
                token = item()
                
                if token == 'eps':
                    return self.__error_epsilon_cfg(token, regles_restants)

                if not self.__token_cfg_correcte(token):
                    return self.__error_format_cfg(token, regles_restants)

                regles[antecedent].add(token)
                token = item()

        regles_cnf = self.__transforma_cnf_sense_epsilon(regles) # Transforma les regles obtingudes a fnc
        if regles_cnf is None:
            return -1

        # Guarda les regles
        return self.__carrega_regles_cnf_sense_epsilon(inicial, regles_cnf)

    def __no_terminals_usats(self, regles):
        # Recull tots els no-terminals que apareixen a l'esquerra o dreta
        usats = set()
        for antecedent in regles:
            usats.add(antecedent)
            for dreta in regles[antecedent]:
                for simbol in dreta:
                    if self._es_no_terminal(simbol):
                        usats.add(simbol)
        return usats

    def __nou_no_terminal(self, usats):
        # Genera un nou no-terminal no utilitzat (Z, Y, X, W, ...), en ordre contrari per més eficiència
        for simbol in 'ZYXWVUTSRQPONMLKJIHGFEDCBA':
            if simbol not in usats:
                usats.add(simbol)
                return simbol
        return None

    def __es_unitaria(self, dreta):
        # Detecta regles unitàries (A -> B on B és un no-terminal)
        return len(dreta) == 1 and self._es_no_terminal(dreta)

    def __transforma_cnf_sense_epsilon(self, regles):
        # Fa la transformació a FNC (elim. unitàries, substitució terminals i binarització)
        usats = self.__no_terminals_usats(regles)
        regles = self.__elimina_unitaries(regles) 
        regles = self.__substitueix_terminals(regles, usats)
        
        if regles is None: # Si després no hi ha regles, aleshores retorna None
            return None

        regles = self.__binaritza(regles, usats)
        if regles is None: # Si després no hi ha regles, aleshores retorna None
            return None

        return regles

    def __elimina_unitaries(self, regles):
        tots = set(regles.keys()) # Conté tots els no terminals que s’han de revisar
        for antecedent in regles:
            for dreta in regles[antecedent]:
                for simbol in dreta:
                    if self._es_no_terminal(simbol):
                        tots.add(simbol) # Afegeix també els que apareixen a la dreta
        noves = {} # Guarda les regles sense unitàries

        for antecedent in tots:
            visitats = set() # No terminals ja explorats
            pendents = [antecedent] # Per tancar unitàries
            while len(pendents) > 0:
                actual = pendents.pop()
                if actual in visitats:
                    continue
                visitats.add(actual)
                for dreta in regles.get(actual, set()):
                    if self.__es_unitaria(dreta):
                        pendents.append(dreta) # Segueix la cadena A -> B -> C

            for variable in visitats:
                for dreta in regles.get(variable, set()):
                    if not self.__es_unitaria(dreta):
                        if antecedent not in noves:
                            noves[antecedent] = set()
                        noves[antecedent].add(dreta) # Copia les regles no unitàries
        return noves

    def __substitueix_terminals(self, regles, usats):
        # Substitueix cada terminal en regles llargues (len(dreta) > 1) per un nou no-terminal intermediari
        noves = {} # Noves regles amb terminals substituïts
        substitucions = {} # Mapa terminal -> no terminal auxiliar
        for antecedent in regles:
            if antecedent not in noves:
                noves[antecedent] = set()

            for dreta in regles[antecedent]:
                if len(dreta) == 1:
                    noves[antecedent].add(dreta) # Les unitàries terminals es deixen igual
                    continue
                nova_dreta = ''

                for simbol in dreta:
                    if self._es_terminal(simbol):
                        if simbol not in substitucions:
                            nou = self.__nou_no_terminal(usats)
                            if nou is None:
                                print("Error de Transformació a FNC: No queden no terminals disponibles per substituir terminals")
                                return None
                            substitucions[simbol] = nou # Guarda el no terminal que representa aquest terminal

                            if nou not in noves:
                                noves[nou] = set()
                            noves[nou].add(simbol) # Crea la regla auxiliar X -> a
                        nova_dreta += substitucions[simbol]
                    else:
                        nova_dreta += simbol
                noves[antecedent].add(nova_dreta) # Afegeix la versió ja substituïda
        return noves

    def __binaritza(self, regles, usats):
        # Divideix regles de més de 2 símbols en cadenes de regles binàries
        noves = {} # Regles binaritzades
        for antecedent in regles:
            if antecedent not in noves:
                noves[antecedent] = set()

            for dreta in regles[antecedent]:
                if len(dreta) <= 2:
                    noves[antecedent].add(dreta) # Les regles ja curtes es conserven
                    continue
                actual = antecedent
                simbols = list(dreta)

                while len(simbols) > 2:
                    nou = self.__nou_no_terminal(usats)
                    if nou is None:
                        print("Error de Transformació a FNC: No queden no terminals disponibles per binaritzar regles llargues")
                        return None

                    if actual not in noves:
                        noves[actual] = set()
                    noves[actual].add(simbols[0] + nou) # Divideix la regla en dues parts
                    actual = nou
                    simbols = simbols[1:]

                if actual not in noves:
                    noves[actual] = set()
                noves[actual].add(''.join(simbols)) # Afegeix l’últim tros binari
        return noves

    def __carrega_regles_cnf_sense_epsilon(self, inicial, regles_cnf):
        # Inicialitza atributs i guarda les regles FNC transformades a l'objecte
        self._inicial = inicial
        self._accepta_buida = False

        for antecedent in sorted(regles_cnf.keys()):
            for dreta in sorted(regles_cnf[antecedent]):
                self._guarda_regla(antecedent, dreta)
        return 1