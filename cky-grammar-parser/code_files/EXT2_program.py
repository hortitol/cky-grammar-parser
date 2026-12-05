from pytokr import item
from contenidor import Gramatiques
from EXT0_gramatica import Gramatica
from EXT0_cky import cky
from EXT2_gramatica import GramaticaProb
from EXT2_cky import cky_prob


# Programa principal que rep l'input. És l'encarregat de crear/afegeir gramàtiques i processar instruccions d'usuari
gramatiques = Gramatiques()

# Processament d'instruccions.
instruccio = item()
while instruccio != 'fi':

    # -- Crear nova gramàtica en format bàsic --
    if instruccio == 'nova_gramatica' or instruccio == 'ng':
        idgram = item()
        print(f'# {instruccio} {idgram}')
        print(f'Creant nova gramàtica {idgram}')

        # Encara que la gramàtica ja existeixi, s'ha de llegir igualment per consumir correctament l'entrada.
        g = Gramatica()
        status = g.llegeix()

        if gramatiques.existeix(idgram):
            print('Error: Ja existeix una gramatica amb aquest identificador.')
        elif status == 1:
            gramatiques.afegeix(idgram, g)
            print(f"Gramàtica guardada amb l'identificador {idgram}")
            print(f'Total gramàtiques guardades: {gramatiques.mida()}')  

    # -- Imprimir per pantalla totes les gramàtiques guardades --
    elif instruccio == 'llista_gramatiques' or instruccio == 'lg':
        print(f'# {instruccio}')
        print('Imprimint llistat de gramàtiques')

        if gramatiques.mida() == 0:
            print('  No hi ha cap gramàtica guardada')
        else:
            for idgram, g in gramatiques.itera():
                print(f'  Gramàtica {idgram}:')
                g.escriu()
                print()

    # -- Comprovar si una paraula pertany a una gramàtica --    
    elif instruccio == 'pertany' or instruccio == 'p':
        idgram = item()
        paraula_llegida = item()
        # eps representa la cadena buida en l'entrada; la convertim a '' per que cky entengui que és una paraula buida
        paraula = '' if paraula_llegida == 'eps' else paraula_llegida
        print(f'# {instruccio} {idgram} {paraula_llegida}')
        print(f"Comprovant si '{paraula_llegida}' pertany a la gramàtica {idgram}")
        
        if not gramatiques.existeix(idgram):
            print('Error: La gramàtica no existeix')
        else:
            g = gramatiques.gramatica_associada(idgram)
            pertany = cky(g, paraula)
            print(f'  {pertany}')
            if pertany:
                print(f'  La paraula {paraula_llegida} PERTANY a la gramàtica {idgram}')
            else:
                print(f'  La paraula {paraula_llegida} NO PERTANY a la gramàtica {idgram}')
    
    # -- Crear nova gramàtica probabilística --
    elif instruccio == 'nova_gramatica_prob' or instruccio == 'ng_prob':
        idgram = item()
        print(f'# {instruccio} {idgram}')
        print(f'Creant nova gramàtica probabilística {idgram}')

        # Encara que la gramàtica ja existeixi, s'ha de llegir igualment per consumir correctament l'entrada
        g = GramaticaProb()
        status = g.llegeix()

        if gramatiques.existeix(idgram):
            print('Error: Ja existeix una gramatica amb aquest identificador.')
        elif status == 1: # Només afegim la gramàtica si la lectura ha tingut èxit
            gramatiques.afegeix(idgram, g)
            print(f"Gramàtica probabilística guardada amb l'identificador {idgram}")
            print(f'Total gramàtiques guardades: {gramatiques.mida()}')
    
    # -- Comprovar amb quina probabilitat una paraula pertany a una gramàtica probabilística --
    elif instruccio == 'pertany_prob' or instruccio == 'p_prob':
        idgram = item()
        paraula_llegida = item()
        # eps representa la cadena buida en l'entrada; la convertim a '' per que cky entengui que és una paraula buida
        paraula = '' if paraula_llegida == 'eps' else paraula_llegida
        print(f'# {instruccio} {idgram} {paraula_llegida}')
        print(f"Calculant la probabilitat que '{paraula_llegida}' pertanyi a la gramàtica {idgram}")

        if not gramatiques.existeix(idgram):
            print('Error: La gramàtica no existeix')
        else:
            g = gramatiques.gramatica_associada(idgram)

            if not isinstance(g,GramaticaProb): # Si la gramàtica no és probabilística, aquesta instrucció no es pot fer
                print('Error: La gramàtica no és probabilística')

            else:
                # cky_prob retorna la probabilitat de generació de la paraula             
                probabilitat = cky_prob(g, paraula)
                print(f'  Probabilitat: {probabilitat}')

                if probabilitat > 0: # Qualssevol probabilitat estrictament major a 0 indica que sí es pot generar, més o menys probable, però pertany
                    print(f'  La paraula {paraula_llegida} PERTANY a la gramàtica {idgram}')
                else:
                    print(f'  La paraula {paraula_llegida} NO PERTANY a la gramàtica {idgram}')
    
    # -- Instrucció desconeguda: descarta els seus arguments i continua --
    else:
        print(f"Error: Instrucció '{instruccio}' desconeguda")
        _,_ = item(), item() # Consumir arguments de la funció
    
    print()
    instruccio = item()

print("No hi ha cap altra paraula a analitzar")