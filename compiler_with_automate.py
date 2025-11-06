# Importe le module sys pour accéder aux arguments de la ligne de commande
import sys
# Importe le module os pour les opérations sur le système de fichiers
import os
# Importe la classe principale du compilateur depuis le module compiler
from compiler import MiniPascalCompiler
# Importe le lexer original corrigé pour l'analyse lexicale
from lexer import Lexer  # On utilise le lexer original corrigé
# Importe la classe de visualisation de l'automate
from automate import VisualizeAutomate

# Définit une classe étendue du compilateur avec fonctionnalités de visualisation d'automate
class MiniPascalCompilerWithAutomate(MiniPascalCompiler):
    """Version du compilateur avec visualisation de l'automate"""
    
    def lexical_analysis(self, source_code: str, verbose: bool) -> list:
        """Phase d'analyse lexicale avec visualisation de l'automate"""
        # Affiche l'en-tête de la phase d'analyse lexicale si en mode verbeux
        if verbose:
            self.print_header("ANALYSE LEXICALE AVEC AUTOMATE")
            
            # Affiche la représentation ASCII de l'automate pour l'aspect pédagogique
            VisualizeAutomate.print_ascii_automate()
        
        try:
            # UTILISER LE LEXER ORIGINAL CORRIGÉ au lieu de l'automate bogué
            # Crée une instance du lexer avec le code source à analyser
            lexer = Lexer(source_code)
            # Effectue l'analyse lexicale et récupère la liste des tokens
            tokens = lexer.tokenize()
            
            # Si en mode verbeux, affiche des informations détaillées sur l'analyse
            if verbose:
                # Affiche le nombre total de tokens reconnus avec un indicateur de succès
                print(f"\n✓ {len(tokens)} tokens reconnus")
                
                # AFFICHAGE COMPLET DE TOUS LES TOKENS
                print("\n LISTE COMPLÈTE DES TOKENS:")
                # Ligne de séparation visuelle de 50 caractères
                print("-" * 50)
                # Parcourt tous les tokens avec leur numéro d'ordre (commençant à 1)
                for i, token in enumerate(tokens, 1):
                    # Affiche chaque token formaté avec son numéro sur 3 chiffres
                    print(f"  {i:3d}. {token}")
                # Ligne de séparation identique pour fermer la section
                print("-" * 50)
                
                # VÉRIFICATION SPÉCIALE DU TOKEN ASSIGN (opérateur :=)
                # Filtre uniquement les tokens de type ASSIGN
                assign_tokens = [t for t in tokens if t.type.name == 'ASSIGN']
                # Vérifie si au moins un token ASSIGN a été trouvé
                if assign_tokens:
                    # Affiche le premier token ASSIGN trouvé
                    print(f" Token ASSIGN trouvé: {assign_tokens[0]}")
                else:
                    # Affiche un message d'alerte si aucun token ASSIGN n'est détecté
                    print(" Aucun token ASSIGN trouvé!")
                
                # Résumé des tokens par type pour une vue d'ensemble
                print("\n RÉSUMÉ DES TOKENS PAR TYPE:")
                print("-" * 30)
                # Dictionnaire pour compter les occurrences de chaque type de token
                token_counts = {}
                # Parcourt tous les tokens pour compter les occurrences
                for token in tokens:
                    # Récupère le nom du type du token
                    token_type = token.type.name
                    # Incrémente le compteur pour ce type de token
                    token_counts[token_type] = token_counts.get(token_type, 0) + 1
                
                # Affiche les compteurs triés par nom de type de token
                for token_type, count in sorted(token_counts.items()):
                    # Formatage aligné : type à gauche sur 15 caractères, compte à droite sur 3
                    print(f"  {token_type:<15}: {count:>3}")
                # Ligne de séparation pour fermer la section
                print("-" * 30)
            
            # Retourne la liste des tokens pour les phases suivantes de compilation
            return tokens
            
        except Exception as e:
            # En cas d'erreur lors de l'analyse lexicale, capture l'exception
            # et ajoute un message d'erreur à la liste des erreurs du compilateur
            self.errors.append(f"Erreur lexicale: {e}")
            # Retourne None pour indiquer l'échec de l'analyse lexicale
            return None

def main():
    """Fonction principale avec option pour l'automate"""
    # Vérifie si l'option --automate est passée en argument
    if len(sys.argv) > 1 and sys.argv[1] == '--automate':
        # Mode avec automate (visuel seulement)
        # Crée une instance du compilateur étendu avec visualisation d'automate
        compiler = MiniPascalCompilerWithAutomate()
        
        # Vérifie si l'option -c (code inline) est spécifiée
        if len(sys.argv) > 2 and sys.argv[2] == '-c':
            # Récupère le code source directement depuis les arguments
            source_code = sys.argv[3]
            # Compile le code source avec le nom "<code>" pour l'identification
            compiler.compile(source_code, "<code>")
        elif len(sys.argv) > 2:
            # Mode fichier : récupère le nom du fichier depuis les arguments
            filename = sys.argv[2]
            # Vérifie que le fichier existe physiquement
            if os.path.exists(filename):
                # Ouvre le fichier en mode lecture avec encodage UTF-8
                with open(filename, 'r', encoding='utf-8') as f:
                    # Lit tout le contenu du fichier
                    source_code = f.read()
                # Compile le code source du fichier
                compiler.compile(source_code, filename)
            else:
                # Affiche un message d'erreur si le fichier n'existe pas
                print(f" Fichier '{filename}' introuvable")
        else:
            # Mode démonstration sans arguments supplémentaires
            # Affiche les instructions d'utilisation
            print(" MODE DÉMONSTRATION AUTOMATE")
            print("Utilisez: python compiler_with_automate.py --automate -c 'votre code'")
            print("ou: python compiler_with_automate.py --automate fichier.pas")
    else:
        # Mode normal (compilateur original)
        # Importe et exécute la fonction main du compilateur original
        from compiler import main as original_main
        original_main()

# Point d'entrée standard du script Python
if __name__ == "__main__":
    # Appelle la fonction principale lors de l'exécution directe du script
    main()