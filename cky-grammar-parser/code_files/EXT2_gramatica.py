from pytokr import item
from EXT0_gramatica import Gramatica


class GramaticaProb(Gramatica):
    def __init__(self):
        super().__init__()

        # Regles en format directe per escriure-les amb probabilitat: A -> [(dreta, probabilitat), ...]
        self._regles_prob = {}

        # Índexs inversos probabilístics per a regles terminals: {terminal:{antecedent:prob, antecedent:prob...}}
        self._terminals_prob = {}

        # Índexs inversos probabilístics per a regles binàries: {(A, B)):{antecedent:prob, antecedent:prob...}}
        self._binaries_prob = {}

        # Probabilitat de generar la paraula buida
        self._prob_buida = 0.0


    def antecedents_del_terminal_prob(self, terminal):
        # Retorna els antecedents que deriven directament aquest terminal, amb probabilitat
        return self._terminals_prob.get(terminal, {})

    def antecedents_de_tupla_prob(self, esquerra, dreta):
        # Retorna els antecedents que deriven la parella (esquerra, dreta), amb probabilitat
        return self._binaries_prob.get((esquerra, dreta), {})

    def probabilitat_buida(self):
        # Retorna la probabilitat d'obtenir la cadena buida
        return self._prob_buida

    def __probabilitat_correcta(self, token):
        probabilitat = float(token) # S'ASSUMEIX QUE SEMPRE ÉS CORRECTE LA PROBABILITAT, I SEMPRE POT PASSAR-SE A FLOAT
        if probabilitat < 0 or probabilitat > 1:
            return None # Es verifica que sigui vàlida
        return probabilitat

    def __error_format_prob(self, token_actual=None, regles_restants=0):
        # Mostra un missatge d'error de format de regles i consumeix la resta d'entrada
        print("Error de la Gramàtica Probabilística: Les regles no estan en format correcte")
        self._consumeix_resta(regles_restants, token_actual)
        return -1
    
    def __error_probabilitat(self, token_actual=None, regles_restants=0):
        # Mostra un missatge d'error de format de probabilitat i consumeix la resta d'entrada
        print("Error de la Gramàtica Probabilística: La probabilitat no és correcta")
        self._consumeix_resta(regles_restants, token_actual)
        return -1

    def __guarda_regla_prob(self, antecedent, dreta, probabilitat):
        # Guarda la regla amb probabilitat
        if antecedent not in self._regles_prob:
            self._regles_prob[antecedent] = []

        self._regles_prob[antecedent].append((dreta, probabilitat))

        # Guarda també la regla en l'estructura base
        self._guarda_regla(antecedent, dreta)

        # Guarda la probabilitat en els índexs probabilístics similar a com es feia a l'extensió base
        if self._es_epsilon(dreta):
            self._prob_buida = probabilitat
            return
        
        if self._es_terminal(dreta):
            if dreta not in self._terminals_prob:
                self._terminals_prob[dreta] = {}

            self._terminals_prob[dreta][antecedent] = probabilitat

        else:
            tupla = tuple(dreta)
            if tupla not in self._binaries_prob:
                self._binaries_prob[tupla] = {}

            self._binaries_prob[tupla][antecedent] = probabilitat


    def __comprova_sumes_probabilitats(self, sumes):
        # Comprova que les probabilitats de cada antecedent sumin 1
        for antecedent in sumes:
            if abs(sumes[antecedent] - 1.0) > 0.000001: # Es deixa un marge molt reduit per possibles errors de computació
                print(f"Error de la Gramàtica Probabilística: Les probabilitats de {antecedent} no sumen 1")
                return -1

        return 1


    def llegeix(self):
        # Llegeix la gramàtica probabilística des de l'entrada amb item() seguint un format esperat
        self._inicial = item()
        nombre_regles = int(item())

        # Comprovem que el símbol inicial sigui un no-terminal vàlid
        if not self._es_no_terminal(self._inicial):
            print("Error de la Gramàtica Probabilística: El símbol inicial no és correcte")
            self._consumeix_resta(nombre_regles)
            return -1

        # Elements per comprovacions:
        totes_les_regles = []
        sumes = {}

        for i in range(nombre_regles): # Per cada regla
            antecedent = item()
            fletxa = item()
            regles_restants = nombre_regles - i - 1

            # L'antecedent ha de ser un no-terminal i ha d'estar seguit de '->'
            if not self._es_no_terminal(antecedent) or fletxa != '->':
                return self.__error_format_prob(fletxa, regles_restants)

            alternatives = [] # Llista de successors que pot derivar l'antecedent
            dreta = item()

            # Cada alternativa s'ha de validar amb _token_correcte
            if not self._token_correcte(dreta):
                return self.__error_format_prob(dreta, regles_restants)

            prob_text = item()
            probabilitat = self.__probabilitat_correcta(prob_text)

            # Es verifica que la seva probabilitat sigui vàlida
            if probabilitat is None:
                return self.__error_probabilitat(prob_text, regles_restants)

            # I s'ha de comprovar que es compleixin les restriccions de l'epsilon
            if self._comprova_restriccions_epsilon(antecedent, dreta, regles_restants) == -1:
                return -1

            alternatives.append((dreta, probabilitat))

            # S'acumula la probabilitat de l'antecedent per comprovar que com a màxim sigui 1
            if antecedent not in sumes:
                sumes[antecedent] = 0.0
            sumes[antecedent] += probabilitat

            token = item()

            # S'agrupen les alternatives fins trobar el punt final de regla, assegurant-se de que el format és correcte en tot moment, si no, error
            while token != '.':
                # Després de qualsevol alternativa i probabilitat hi ha d'haver un separador
                if token != '|':
                    return self.__error_format_prob(token, regles_restants)
                dreta = item()

                if not self._token_correcte(dreta):
                    return self.__error_format_prob(dreta, regles_restants)

                prob_text = item()
                probabilitat = self.__probabilitat_correcta(prob_text)

                if probabilitat is None:
                    return self.__error_probabilitat(prob_text, regles_restants)

                if self._comprova_restriccions_epsilon(antecedent, dreta, regles_restants) == -1:
                    return -1

                alternatives.append((dreta, probabilitat))

                if antecedent not in sumes:
                    sumes[antecedent] = 0.0
                sumes[antecedent] += probabilitat

                token = item()

            # Si no hi ha hagut cap problema (format correcte), guarda totes les alternatives per aquest antecedent temporalment
            for dreta, probabilitat in alternatives:
                totes_les_regles.append((antecedent, dreta, probabilitat))

        # Comprova que les probabilitats de cada antecedent sumin 1
        if self.__comprova_sumes_probabilitats(sumes) == -1:
            return -1

        # Si tot és correcte, les guarda definitivament a l'objecte
        for antecedent, dreta, probabilitat in totes_les_regles:
            self.__guarda_regla_prob(antecedent, dreta, probabilitat)

        return 1


    def escriu(self):
        # Escriu la gramàtica en un format entenible similar a l'entrada
        print('    Símbol inicial:', self._inicial)
        for antecedent in sorted(self._regles_prob.keys()):
            alternatives = []

            for dreta, probabilitat in self._regles_prob[antecedent]:
                alternatives.append(dreta + ' ' + str(probabilitat))

            print('   ', antecedent, ' -> ', ' | '.join(alternatives), ' .')