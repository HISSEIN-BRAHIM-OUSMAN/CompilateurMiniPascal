# Importe la classe Lexer depuis le module lexer pour réaliser l'analyse lexicale
from lexer import Lexer

def test_lexer_debug():
    """
    Test de debug complet pour vérifier le bon fonctionnement du lexer.
    
    Cette fonction teste spécifiquement la capacité du lexer à générer
    la séquence correcte de tokens pour un code source donné, avec un
    focus particulier sur la détection des opérateurs et symboles.
    """
    # Affiche un en-tête clair pour identifier le début du test de debug
    print(" TEST DE DEBUG DU LEXER")
    
    # Crée une ligne de séparation visuelle de 60 caractères '*' pour améliorer la lisibilité
    print("*" * 60)
    
    # Définit le code source de test qui simule un programme simple en pseudo-Pascal
    # Contient une déclaration de variable, un type, et une assignation
    test_code = "var x: integer; begin x := 5 end."
    
    # Affiche le code source testé en utilisant repr() pour voir les caractères exacts
    # repr() affiche les guillemets et échappe les caractères spéciaux si nécessaire
    print(f"Code source: {repr(test_code)}")
    
    # Ligne vide pour aérer l'affichage et améliorer la lisibilité
    print()
    
    # Initialise une instance du lexer avec le code source à analyser
    # Le lexer va parcourir le texte caractère par caractère
    lexer = Lexer(test_code)
    
    # Appelle la méthode tokenize() pour effectuer l'analyse lexicale complète
    # Retourne une liste ordonnée de tokens représentant les unités syntaxiques
    tokens = lexer.tokenize()
    
    # Affiche un sous-titre pour la section d'affichage des tokens générés
    print(" TOKENS GÉNÉRÉS:")
    
    # Ligne de séparation de 50 caractères '-' pour délimiter visuellement la section
    print("-" * 50)
    
    # Parcourt la liste des tokens avec leur position (commençant à 1 pour plus de clarté)
    # enumerate(tokens, 1) donne un compteur qui commence à 1 au lieu de 0
    for i, token in enumerate(tokens, 1):
        # Affiche chaque token avec son numéro d'ordre formaté sur 2 chiffres
        # Le format {i:2d} aligne les nombres à droite pour un affichage tabulaire propre
        print(f"{i:2d}. {token}")
    
    # Ligne de séparation identique pour fermer la section d'affichage des tokens
    print("-" * 50)
    
    # Affiche un sous-titre pour la section de vérifications critiques
    # Cette section vérifie spécifiquement les tokens les plus importants
    print("\n VÉRIFICATIONS CRITIQUES:")
    
    # Utilise une liste en compréhension pour filtrer uniquement les tokens de type ASSIGN
    # ASSIGN devrait correspondre à l'opérateur ':=' dans le code source
    assign_tokens = [t for t in tokens if t.type.name == 'ASSIGN']
    
    # Vérifie si au moins un token ASSIGN a été trouvé
    if assign_tokens:
        # Si trouvé, affiche le premier token ASSIGN (normalement il n'y en a qu'un)
        print(f" Token ASSIGN trouvé: {assign_tokens[0]}")
    else:
        # Si aucun token ASSIGN n'est trouvé, affiche un message d'erreur
        print(" Aucun token ASSIGN trouvé!")
        
        # Affiche une section de debug supplémentaire pour aider au diagnostic
        print("Tokens disponibles:")
        
        # Parcourt tous les tokens et affiche ceux qui contiennent ':' dans leur représentation
        # Cela peut aider à identifier si ':' et '=' sont traités séparément
        for t in tokens:
            if ':' in str(t):
                print(f"  {t}")
    
    # Utilise une liste en compréhension pour filtrer les tokens de type COLON
    # COLON devrait correspondre au symbole ':' dans la déclaration de type
    colon_tokens = [t for t in tokens if t.type.name == 'COLON']
    
    # Vérifie si au moins un token COLON a été trouvé
    if colon_tokens:
        # Si trouvé, affiche le premier token COLON
        print(f" Token COLON trouvé: {colon_tokens[0]}")
    else:
        # Si aucun token COLON n'est trouvé, affiche un message d'erreur
        print(" Aucun token COLON trouvé!")
    
    # Définit la séquence de tokens attendue dans l'ordre exact
    # Cette séquence représente le résultat idéal de l'analyse lexicale
    expected_sequence = ['VAR', 'IDENTIFIER', 'COLON', 'INTEGER', 'SEMICOLON', 
                        'BEGIN', 'IDENTIFIER', 'ASSIGN', 'NUMBER', 'END', 'DOT', 'EOF']
    
    # Extrait les noms des types de tous les tokens générés, dans l'ordre
    # Crée une liste simple des noms de types pour faciliter la comparaison
    actual_sequence = [t.type.name for t in tokens]
    
    # Affiche la séquence attendue pour référence
    print(f"\n SÉQUENCE ATTENDUE: {expected_sequence}")
    
    # Affiche la séquence réellement obtenue pour comparaison visuelle
    print(f" SÉQUENCE OBTENUE:  {actual_sequence}")
    
    # Compare les deux séquences pour vérifier si l'analyse lexicale est correcte
    if actual_sequence == expected_sequence:
        # Si les séquences sont identiques, affiche un message de succès
        print(" SÉQUENCE DES TOKENS CORRECTE!")
    else:
        # Si les séquences diffèrent, affiche un message d'erreur
        print(" SÉQUENCE DES TOKENS INCORRECTE!")
        
        # Utilise zip() pour parcourir simultanément les deux séquences
        # et trouver la première position où elles diffèrent
        for i, (expected, actual) in enumerate(zip(expected_sequence, actual_sequence)):
            if expected != actual:
                # Affiche la position et la nature de la différence trouvée
                print(f"  Différence à la position {i}: attendu {expected}, obtenu {actual}")
                
                # Sort de la boucle après avoir trouvé la première différence
                # (on pourrait continuer pour trouver toutes les différences)
                break

# Vérifie si ce script est exécuté directement (et non importé comme module)
# Cette construction est standard en Python pour les fichiers exécutables
if __name__ == "__main__":
    # Si le script est exécuté directement, appelle la fonction de test debug
    # Cela permet d'exécuter les tests automatiquement au lancement du script
    test_lexer_debug()