# Importe le module sys pour accéder aux arguments de ligne de commande
import sys
# Importe le module os pour les opérations sur le système de fichiers (existence de fichiers, etc.)
import os
# Importe Path pour la manipulation orientée objet des chemins de fichiers
from pathlib import Path
# Importe le lexer et son exception depuis le module lexer
from lexer import Lexer, LexerError
# Importe le parser et son exception depuis le module parser
from parser import Parser, ParserError
# Importe les fonctions utilitaires pour l'AST depuis le module ast_nodes
from ast_nodes import print_ast, ASTVisitor

# Classe pour l'analyse sémantique (vérification des variables déclarées)
class SemanticAnalyzer(ASTVisitor):
    """Analyseur sémantique avec vérification des variables déclarées"""
    
    def __init__(self):
        # Ensemble pour stocker les noms des symboles (variables et constantes) déclarés
        self.symbols = set()
        # Liste pour collecter les erreurs sémantiques détectées
        self.errors = []
        # Liste pour collecter les avertissements (problèmes non bloquants)
        self.warnings = []
    
    def visit_Program(self, node):
        """Visite un nœud Program - point d'entrée de l'analyse sémantique"""
        # Déclenche la visite récursive du bloc principal du programme
        self.visit(node.block)
    
    def visit_Block(self, node):
        """Visite un nœud Block - gère la portée des déclarations"""
        # Visite d'abord les déclarations de constantes pour les ajouter à la table des symboles
        for decl in node.constants:
            # Visite récursive de chaque déclaration de constante
            self.visit(decl)
        # Visite ensuite les déclarations de variables pour les ajouter à la table des symboles
        for decl in node.declarations:
            # Visite récursive de chaque déclaration de variable
            self.visit(decl)
        # Enfin, visite l'instruction principale du bloc
        self.visit(node.statement)
    
    def visit_VarDeclaration(self, node):
        """Visite une déclaration de variable - vérifie les doublons"""
        # Vérifie si la variable a déjà été déclarée dans la portée courante
        if node.name in self.symbols:
            # Si oui, ajoute une erreur sémantique avec information de localisation
            self.errors.append(f"Variable '{node.name}' déjà déclarée (ligne {node.line})")
        else:
            # Sinon, ajoute la variable à la table des symboles
            self.symbols.add(node.name)
    
    def visit_ConstDeclaration(self, node):
        """Visite une déclaration de constante - vérifie les doublons"""
        # Vérifie si la constante a déjà été déclarée dans la portée courante
        if node.name in self.symbols:
            # Si oui, ajoute une erreur sémantique avec information de localisation
            self.errors.append(f"Constante '{node.name}' déjà déclarée (ligne {node.line})")
        else:
            # Sinon, ajoute la constante à la table des symboles
            self.symbols.add(node.name)
    
    def visit_Variable(self, node):
        """Visite une référence à une variable - vérifie si déclarée"""
        # Vérifie si la variable référencée a été préalablement déclarée
        if node.name not in self.symbols:
            # Si non, ajoute une erreur sémantique (utilisation avant déclaration)
            self.errors.append(f"Variable '{node.name}' non déclarée (ligne {node.line})")
    
    def visit_AssignStatement(self, node):
        """Visite une instruction d'assignation - vérifie variable et expression"""
        # Vérifie que la variable assignée a été déclarée
        if node.variable not in self.symbols:
            self.errors.append(f"Variable '{node.variable}' non déclarée (ligne {node.line})")
        # Visite récursivement l'expression à droite de l'assignation pour vérification
        self.visit(node.expression)

# Classe principale du compilateur - orchestre toutes les phases de compilation
class MiniPascalCompiler:
    def __init__(self):
        # Liste pour collecter toutes les erreurs survenues durant la compilation
        self.errors = []
        # Liste pour collecter tous les avertissements non bloquants
        self.warnings = []
    
    def compile(self, source_code: str, filename: str = "<input>", verbose: bool = True):
        """Version améliorée avec analyse sémantique - point d'entrée principal de la compilation"""
        try:
            # Affiche l'en-tête de compilation si en mode verbeux
            if verbose:
                self.print_header(f"COMPILATION: {filename}")
            
            # Phase 1: Analyse lexicale - transformation du code source en tokens
            tokens = self.lexical_analysis(source_code, verbose)
            # Si l'analyse lexicale a échoué, arrêter la compilation
            if tokens is None:
                return None
            
            # Phase 2: Analyse syntaxique - construction de l'AST à partir des tokens
            ast = self.syntax_analysis(tokens, verbose)
            # Si l'analyse syntaxique a échoué, arrêter la compilation
            if ast is None:
                return None
            
            # Phase 3: Analyse sémantique - vérification des règles de cohérence
            semantic_success = self.semantic_analysis(ast, verbose)
            
            # Phase 4: Affichage de l'AST (uniquement en mode verbeux)
            if verbose:
                self.print_ast(ast)
            
            # Affichage du résultat final de la compilation
            self.print_result(len(self.errors), len(self.warnings), semantic_success)
            # Retourne l'AST seulement si toutes les phases ont réussi
            return ast if semantic_success else None
            
        except Exception as e:
            # Gestion des exceptions non prévues - erreurs critiques
            print(f"\n ERREUR CRITIQUE: {e}")
            self.errors.append(str(e))
            return None
    
    def lexical_analysis(self, source_code: str, verbose: bool) -> list:
        """Phase d'analyse lexicale - transformation du code source en tokens"""
        if verbose:
            self.print_header("ANALYSE LEXICALE")
        
        try:
            # Crée une instance du lexer avec le code source à analyser
            lexer = Lexer(source_code)
            # Tokenise le code source - transformation en liste de tokens
            tokens = lexer.tokenize()
            
            if verbose:
                # Affiche le nombre total de tokens reconnus
                print(f"✓ {len(tokens)} tokens reconnus")
                
                # AFFICHAGE COMPLET DE TOUS LES TOKENS
                print("\n LISTE COMPLÈTE DES TOKENS:")
                print("-" * 50)
                # Parcourt tous les tokens avec numérotation
                for i, token in enumerate(tokens, 1):
                    print(f"  {i:3d}. {token}")
                print("-" * 50)
                
                # VÉRIFICATION SPÉCIALE DU TOKEN ASSIGN (pour debug)
                assign_tokens = [t for t in tokens if t.type.name == 'ASSIGN']
                if assign_tokens:
                    print(f" Token ASSIGN trouvé: {assign_tokens[0]}")
                else:
                    print(" Aucun token ASSIGN trouvé!")
            
            return tokens
            
        except LexerError as e:
            # Gestion des erreurs lexicales spécifiques
            self.errors.append(str(e))
            return None
    
    def syntax_analysis(self, tokens: list, verbose: bool):
        """Phase d'analyse syntaxique - construction de l'Abstract Syntax Tree"""
        if verbose:
            self.print_header("ANALYSE SYNTAXIQUE")
        
        try:
            # Crée une instance du parser avec la liste des tokens
            parser = Parser(tokens)
            # Parse les tokens pour construire l'AST
            ast = parser.parse()
            
            if verbose:
                print(" Analyse syntaxique réussie!")
                
                # AFFICHAGE DES STATISTIQUES SYNTAXIQUES
                print("\n STATISTIQUES DE L'AST:")
                print("-" * 40)
                # Calcule les statistiques sur la structure de l'AST
                stats = self.analyze_ast_structure(ast)
                for node_type, count in stats.items():
                    print(f"  {node_type:<20}: {count:>3}")
                print("-" * 40)
            
            return ast
            
        except ParserError as e:
            # Gestion des erreurs syntaxiques spécifiques
            self.errors.append(str(e))
            return None
    
    def analyze_ast_structure(self, ast) -> dict:
        """Analyse la structure de l'AST et retourne des statistiques par type de nœud"""
        # Dictionnaire pour stocker les comptages par type de nœud
        stats = {}
        
        def count_nodes(node):
            """Fonction récursive interne pour compter les nœuds par type"""
            # Récupère le nom de la classe du nœud
            node_type = type(node).__name__
            # Incrémente le compteur pour ce type de nœud
            stats[node_type] = stats.get(node_type, 0) + 1
            
            # Visite récursivement les enfants du nœud
            if hasattr(node, '__dataclass_fields__'):
                # Parcourt tous les champs de la dataclass
                for field_name in node.__dataclass_fields__:
                    value = getattr(node, field_name)
                    # Si la valeur est elle-même une dataclass, la visiter
                    if hasattr(value, '__dataclass_fields__'):
                        count_nodes(value)
                    # Si la valeur est une liste, visiter chaque élément
                    elif isinstance(value, list):
                        for item in value:
                            if hasattr(item, '__dataclass_fields__'):
                                count_nodes(item)
        
        # Démarre le comptage récursif à partir de la racine de l'AST
        count_nodes(ast)
        return stats
    
    def semantic_analysis(self, ast, verbose: bool) -> bool:
        """Phase d'analyse sémantique - vérification des règles sémantiques"""
        if verbose:
            self.print_header("ANALYSE SÉMANTIQUE")
        
        # Crée une instance de l'analyseur sémantique
        analyzer = SemanticAnalyzer()
        # Démarre l'analyse sémantique en parcourant l'AST
        analyzer.visit(ast)
        
        # Transfère les erreurs et avertissements détectés
        self.errors.extend(analyzer.errors)
        self.warnings.extend(analyzer.warnings)
        
        if verbose:
            # AFFICHAGE DES RÉSULTATS SÉMANTIQUES
            print("\n RÉSULTATS DE L'ANALYSE SÉMANTIQUE:")
            print("-" * 40)
            print(f"  Symboles déclarés    : {len(analyzer.symbols)}")
            print(f"  Erreurs trouvées     : {len(analyzer.errors)}")
            print(f"  Avertissements       : {len(analyzer.warnings)}")
            print("-" * 40)
            
            # AFFICHAGE DE LA TABLE DES SYMBOLES
            if analyzer.symbols:
                print("\n TABLE DES SYMBOLES:")
                print("-" * 25)
                # Affiche tous les symboles triés alphabétiquement
                for symbol in sorted(analyzer.symbols):
                    print(f"  {symbol}")
                print("-" * 25)
        
        # Affiche les erreurs sémantiques si elles existent
        if analyzer.errors:
            print("\n ERREURS SÉMANTIQUES:")
            print("-" * 30)
            for error in analyzer.errors:
                print(f"  {error}")
            print("-" * 30)
            return False
        
        if verbose:
            print("\n Analyse sémantique réussie!")
            
            # Affiche les avertissements s'il y en a
            if analyzer.warnings:
                print("\n  AVERTISSEMENTS SÉMANTIQUES:")
                print("-" * 35)
                for warning in analyzer.warnings:
                    print(f"  {warning}")
                print("-" * 35)
        
        return True
    
    def print_header(self, title: str):
        """Affiche un en-tête stylisé pour structurer la sortie"""
        print("\n" + "*"*60)
        print(f" {title}")
        print("*"*60)
    
    def print_ast(self, ast):
        """Affiche l'Abstract Syntax Tree de manière formatée"""
        self.print_header("ARBRE SYNTAXIQUE ABSTRAIT (AST)")
        # Utilise la fonction d'impression d'AST avec affichage des positions
        print(print_ast(ast, show_position=True))
    
    def print_result(self, error_count: int, warning_count: int, semantic_success: bool):
        """Affiche le résultat final de la compilation avec statistiques détaillées"""
        print("\n" + "*"*60)
        print(" RAPPORT FINAL DE COMPILATION")
        print("*"*60)
        
        # STATISTIQUES DÉTAILLÉES
        print(f"\n STATISTIQUES:")
        print("-" * 25)
        print(f"  Erreurs totales     : {error_count}")
        print(f"  Avertissements      : {warning_count}")
        print(f"  Analyse sémantique  : {' Réussie' if semantic_success else ' Échouée'}")
        print("-" * 25)
        
        # RÉSULTAT FINAL
        if error_count == 0 and semantic_success:
            print("\n  COMPILATION RÉUSSIE!")
            if warning_count > 0:
                print(f"   ⚠ {warning_count} avertissement(s) - vérifiez les")
        else:
            print(f"\n  COMPILATION ÉCHOUÉE")
            if error_count > 0:
                print(f"    {error_count} erreur(s) à corriger")
            if not semantic_success:
                print(f"    Problèmes sémantiques détectés")
        print("*"*60)

# Fonction principale exécutée quand le script est lancé directement
def main():
    # Crée une instance du compilateur
    compiler = MiniPascalCompiler()
    
    # Vérifie les arguments de ligne de commande
    if len(sys.argv) < 2:
        # Affiche l'usage si pas assez d'arguments
        print("Usage: python compiler.py <fichier.pas>")
        print("   ou: python compiler.py -c '<code>'")
        print("   ou: python compiler.py --test (lance les tests)")
        sys.exit(1)
    
    # Gestion du mode test
    if sys.argv[1] == '--test':
        run_tests(compiler)
    # Gestion du mode code direct (-c "code source")
    elif sys.argv[1] == '-c':
        # Récupère le code source depuis le 2ème argument
        source_code = sys.argv[2]
        compiler.compile(source_code, "<code>")
    # Gestion du mode fichier (compilation d'un fichier)
    else:
        filename = sys.argv[1]
        # Vérifie que le fichier existe
        if not os.path.exists(filename):
            print(f" Fichier '{filename}' introuvable")
            sys.exit(1)
        
        # Lit le contenu du fichier
        with open(filename, 'r', encoding='utf-8') as f:
            source_code = f.read()
        
        # Lance la compilation du fichier
        compiler.compile(source_code, filename)

# Fonction pour exécuter une batterie de tests
def run_tests(compiler):
    """Lance une batterie de tests pour valider le compilateur"""
    # Liste des fichiers de test à exécuter
    test_files = [
        "test_valid.pas",    # Test avec code valide
        "test_simple.pas",   # Test avec code simple
        "test_invalid.pas"   # Test avec code contenant des erreurs
    ]
    
    print(" LANCEMENT DE LA BATTERIE DE TESTS")
    print("*" * 60)
    
    # Parcourt tous les fichiers de test
    for test_file in test_files:
        # Vérifie que le fichier de test existe
        if os.path.exists(test_file):
            print(f"\n TEST: {test_file}")
            print("-" * 40)
            
            # Lit le contenu du fichier de test
            with open(test_file, 'r', encoding='utf-8') as f:
                source_code = f.read()
            
            # Affiche le code source du test pour référence
            print("Code source:")
            print(source_code)
            print("-" * 40)
            
            # Lance la compilation du test
            result = compiler.compile(source_code, test_file, verbose=True)
            
            # Affiche le résultat du test
            if result:
                print(f" {test_file}: COMPILATION RÉUSSIE (comme attendu)")
            else:
                print(f" {test_file}: COMPILATION ÉCHOUÉE (peut être attendu)")
                
        else:
            print(f" Fichier de test {test_file} non trouvé")

# Point d'entrée standard du programme Python
if __name__ == "__main__":
    main()