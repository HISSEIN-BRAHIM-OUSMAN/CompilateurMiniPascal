# Importe la classe Lexer depuis le module lexer pour pouvoir l'utiliser dans les tests
from lexer import Lexer

def test_lexer():
    """Teste le lexer avec le code problématique"""
    # Définit une chaîne de code source contenant une déclaration de variable et une assignation
    # Ce code simule un programme simple en pseudo-Pascal
    code = "var x: integer; begin x := 5 end."
    
    # Affiche le code source original entre guillemets pour visualisation
    # repr() est utilisé pour avoir une représentation littérale avec les échappements
    print("Code source:", repr(code))
    
    # Ligne vide pour améliorer la lisibilité de la sortie
    print()
    
    # Crée une instance du lexer en lui passant le code source à analyser
    # Le lexer va découper la chaîne en tokens individuels
    lexer = Lexer(code)
    
    # Appelle la méthode tokenize() du lexer pour effectuer l'analyse lexicale
    # Retourne une liste d'objets Token représentant les éléments syntaxiques du code
    tokens = lexer.tokenize()
    
    # Affiche un en-tête pour la section d'affichage des tokens
    print("Tokens générés:")
    
    # Affiche une ligne de séparation de 50 caractères '-' pour une meilleure lisibilité
    print("-" * 50)
    
    # Parcourt la liste des tokens avec leur index en utilisant enumerate()
    # i représente l'index (position) du token, token est l'objet Token lui-même
    for i, token in enumerate(tokens):
        # Affiche chaque token avec son index formaté sur 2 caractères, aligné à droite
        # Le formatage permet un affichage tabulaire propre
        print(f"{i:2d}. {token}")
    
    # Affiche une autre ligne de séparation après la liste complète des tokens
    print("-" * 50)
    
    # Utilise une liste en compréhension pour filtrer uniquement les tokens de type ASSIGN
    # Cette approche fonctionnelle est concise et efficace pour le filtrage
    # Vérifie le nom du type de chaque token pour identifier les opérateurs d'assignation
    assign_tokens = [t for t in tokens if t.type.name == 'ASSIGN']
    
    # Affiche le nombre de tokens d'assignation trouvés dans l'analyse
    # Cette information est utile pour vérifier que l'opérateur ':=' est bien reconnu
    print(f"Tokens ASSIGN trouvés: {len(assign_tokens)}")
    
    # Parcourt la liste filtrée des tokens d'assignation pour les afficher individuellement
    # Cela permet de vérifier visuellement que l'opérateur ':=' est correctement tokenisé
    for token in assign_tokens:
        print(f"  - {token}")

# Vérifie si ce script est exécuté directement (et non importé comme module)
# Cette condition est standard en Python pour permettre une double utilisation du fichier
if __name__ == "__main__":
    # Si le script est exécuté directement, appelle la fonction de test
    # Cela permet d'exécuter les tests automatiquement quand on lance le script
    test_lexer()