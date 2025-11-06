# Import des modules nécessaires
# Importe Enum pour créer des types énumérés et auto() pour la génération automatique de valeurs
from enum import Enum, auto
# Importe dataclass pour créer des classes de données avec moins de code boilerplate
from dataclasses import dataclass
# Importe les types pour les annotations de type (améliore la maintenabilité)
from typing import Dict, Set, Tuple, Optional, Callable
# Importe les classes TokenType et Token depuis le module lexer
from lexer import TokenType, Token

# Définit une énumération pour les états de l'automate à états finis
class State(Enum):
    """États de l'automate lexical"""
    START = auto()           # État initial - début de la reconnaissance d'un token
    IDENTIFIER = auto()      # Lecture d'un identifiant (lettres et underscores)
    NUMBER = auto()          # Lecture d'un nombre (chiffres)
    COLON = auto()           # Lecture d'un ':' (pour détecter :=)
    LESS = auto()            # Lecture d'un '<' (pour détecter <=, <>)
    GREATER = auto()         # Lecture d'un '>' (pour détecter >=)
    COMMENT_BRACE = auto()   # Commentaire { ... } (en cours de traitement)
    COMMENT_PASCAL = auto()  # Commentaire (* ... *) (en cours de traitement)
    STRING = auto()          # Chaîne de caractères (pour extension future)
    DONE = auto()            # État final - token complètement reconnu

# Classe principale implémentant l'automate à états finis pour l'analyse lexicale
class AutomateLexer:
    """Automate à états finis pour l'analyse lexicale"""
    
    def __init__(self):
        # Table de transition d'états : (état_actuel, caractère) -> état_suivant
        # Définit le comportement de l'automate pour chaque combinaison état/caractère
        self.transition_table: Dict[Tuple[State, str], State] = self._build_transition_table()
        
        # États finaux et les types de tokens qu'ils produisent
        # Associe chaque état final au type de token correspondant
        self.final_states: Dict[State, TokenType] = {
            State.IDENTIFIER: TokenType.IDENTIFIER,
            State.NUMBER: TokenType.NUMBER,
            State.COLON: TokenType.COLON,
            State.LESS: TokenType.LESS,
            State.GREATER: TokenType.GREATER,
        }
        
        # Caractères qui déclenchent un retour à l'état START après lecture
        # Ces caractères séparent les tokens dans le flux source
        self.separators: Set[str] = {' ', '\t', '\n', '\r', ';', ',', '.', '(', ')', '+', '-', '*', '/', '='}
        
        # Mots-clés reconnus par le langage
        # Utilisé pour distinguer les identifiants des mots-clés
        self.keywords = {
            'var', 'integer', 'begin', 'end', 'if', 'then', 'else',
            'while', 'do', 'program', 'const'
        }
    
    def _build_transition_table(self) -> Dict[Tuple[State, str], State]:
        """Construit la table de transition d'états qui définit le comportement de l'automate"""
        # Initialise un dictionnaire vide pour stocker les transitions
        table = {}
        
        # État START - transitions depuis l'état initial
        # Pour les lettres et underscore, passe à l'état IDENTIFIER
        for char in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_':
            table[(State.START, char)] = State.IDENTIFIER
        # Pour les chiffres, passe à l'état NUMBER
        for char in '0123456789':
            table[(State.START, char)] = State.NUMBER
        # Pour le deux-points, passe à l'état COLON (pour détecter :=)
        table[(State.START, ':')] = State.COLON
        # Pour le signe inférieur, passe à l'état LESS (pour détecter <=, <>)
        table[(State.START, '<')] = State.LESS
        # Pour le signe supérieur, passe à l'état GREATER (pour détecter >=)
        table[(State.START, '>')] = State.GREATER
        # Pour l'accolade ouvrante, passe à l'état COMMENT_BRACE
        table[(State.START, '{')] = State.COMMENT_BRACE
        # Pour la parenthèse ouvrante, passe à l'état COMMENT_PASCAL (détection de (*)
        table[(State.START, '(')] = State.COMMENT_PASCAL
        
        # État IDENTIFIER - transitions depuis l'état de lecture d'identifiant
        # Continue en état IDENTIFIER pour les caractères alphanumériques et underscore
        for char in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_0123456789':
            table[(State.IDENTIFIER, char)] = State.IDENTIFIER
        
        # État NUMBER - transitions depuis l'état de lecture de nombre
        # Continue en état NUMBER pour les chiffres supplémentaires
        for char in '0123456789':
            table[(State.NUMBER, char)] = State.NUMBER
        
        # État COLON - transitions depuis l'état de lecture de deux-points
        # Si suivi de '=', passe à l'état DONE (token := complètement reconnu)
        table[(State.COLON, '=')] = State.DONE  # :=
        
        # État LESS - transitions depuis l'état de lecture de signe inférieur
        # Si suivi de '=', passe à l'état DONE (token <= complètement reconnu)
        table[(State.LESS, '=')] = State.DONE  # <=
        # Si suivi de '>', passe à l'état DONE (token <> complètement reconnu)
        table[(State.LESS, '>')] = State.DONE  # <>
        
        # État GREATER - transitions depuis l'état de lecture de signe supérieur
        # Si suivi de '=', passe à l'état DONE (token >= complètement reconnu)
        table[(State.GREATER, '=')] = State.DONE  # >=
        
        # Retourne la table de transition complète
        return table
    
    def get_next_state(self, current_state: State, char: str) -> State:
        """Obtient le prochain état basé sur l'état actuel et le caractère lu"""
        # Si une transition explicite existe dans la table, l'utiliser
        if (current_state, char) in self.transition_table:
            return self.transition_table[(current_state, char)]
        
        # Sinon, gérer les transitions implicites selon l'état actuel
        if current_state == State.START:
            # Caractère simple qui produit un token immédiatement (opérateurs/délimiteurs simples)
            if char in ';,:().+-*/=':
                return State.DONE
        elif current_state in [State.IDENTIFIER, State.NUMBER]:
            # Fin d'identifiant ou nombre - retour à DONE quand on rencontre un séparateur
            if char in self.separators or char in ';,:().+-*/=<>:':
                return State.DONE
        elif current_state in [State.COLON, State.LESS, State.GREATER]:
            # Fin d'opérateur multi-caractères - seul le premier caractère a été lu
            return State.DONE
        elif current_state == State.COMMENT_BRACE:
            # Gestion des commentaires entre accolades
            if char == '}':
                return State.START  # Fin du commentaire
            else:
                return State.COMMENT_BRACE  # Reste dans le commentaire
        elif current_state == State.COMMENT_PASCAL:
            # Gestion des commentaires Pascal (* ... *)
            if char == '*' and self.peek_char == ')':
                return State.START  # Fin du commentaire
            else:
                return State.COMMENT_PASCAL  # Reste dans le commentaire
        
        # Par défaut, rester dans le même état (cas des caractères non reconnus)
        return current_state
    
    def is_final_state(self, state: State) -> bool:
        """Vérifie si un état est final (produit un token)"""
        return state in self.final_states or state == State.DONE
    
    def get_token_type(self, state: State, value: str) -> TokenType:
        """Obtient le type de token basé sur l'état final et la valeur lue"""
        if state == State.IDENTIFIER:
            # Vérifier si c'est un mot-clé
            if value.lower() in self.keywords:
                return getattr(TokenType, value.upper())
            return TokenType.IDENTIFIER
        elif state == State.NUMBER:
            return TokenType.NUMBER
        elif state == State.COLON:
            return TokenType.COLON
        elif state == State.LESS:
            return TokenType.LESS
        elif state == State.GREATER:
            return TokenType.GREATER
        elif state == State.DONE:
            # Tokens simples - mapping direct des valeurs vers les types
            simple_tokens = {
                ';': TokenType.SEMICOLON,
                ',': TokenType.COMMA,
                '.': TokenType.DOT,
                '(': TokenType.LPAREN,
                ')': TokenType.RPAREN,
                '+': TokenType.PLUS,
                '-': TokenType.MINUS,
                '*': TokenType.MULTIPLY,
                '/': TokenType.DIVIDE,
                '=': TokenType.EQUAL,
                ':=': TokenType.ASSIGN,
                '<=': TokenType.LESS_EQUAL,
                '<>': TokenType.NOT_EQUAL,
                '>=': TokenType.GREATER_EQUAL,
            }
            return simple_tokens.get(value, TokenType.IDENTIFIER)
        
        return TokenType.IDENTIFIER  # Fallback par défaut

# Classe utilitaire pour visualiser l'automate (aspect pédagogique)
class VisualizeAutomate:
    """Classe pour visualiser l'automate"""
    
    @staticmethod
    def generate_dot_representation(automate: AutomateLexer) -> str:
        """Génère une représentation DOT de l'automate pour Graphviz"""
        # Début du fichier DOT avec configuration
        dot = "digraph AutomateLexer {\n"
        dot += "  rankdir=LR;\n"  # Orientation gauche-droite
        dot += "  node [shape=circle];\n\n"  # Forme par défaut des nœuds
        
        # État initial (point invisible)
        dot += '  start [shape=point];\n'
        dot += f'  start -> {State.START.name};\n\n'
        
        # États finaux (double cercle)
        dot += '  node [shape=doublecircle];\n'
        for state in automate.final_states.keys():
            dot += f'  {state.name};\n'
        dot += f'  {State.DONE.name};\n'
        dot += '  node [shape=circle];\n\n'  # Retour à la forme normale
        
        # Transitions entre états
        transitions_added = set()
        for (from_state, char), to_state in automate.transition_table.items():
            transition_key = (from_state, to_state, char)
            if transition_key not in transitions_added:
                # Formatage des caractères spéciaux pour l'affichage
                label = char
                if char == ' ':
                    label = "' '"
                elif char == '\t':
                    label = "TAB"
                elif char == '\n':
                    label = "NL"
                
                dot += f'  {from_state.name} -> {to_state.name} [label="{label}"];\n'
                transitions_added.add(transition_key)
        
        # Transitions implicites pour les séparateurs
        for state in [State.IDENTIFIER, State.NUMBER]:
            dot += f'  {state.name} -> {State.DONE.name} [label="separator"];\n'
        
        dot += "}\n"
        return dot
    
    @staticmethod
    def print_ascii_automate():
        """Affiche une représentation ASCII simplifiée de l'automate"""
        print("*" * 70)
        print("AUTOMATE À ÉTATS FINIS - ANALYSEUR LEXICAL")
        print("*" * 70)
        print()
        print("ÉTATS:")
        print("  START     → État initial")
        print("  IDENTIFIER → Lecture identifiant/mot-clé")
        print("  NUMBER    → Lecture nombre")
        print("  COLON     → Lecture ':' (pour ':=')")
        print("  LESS      → Lecture '<' (pour '<=', '<>')")
        print("  GREATER   → Lecture '>' (pour '>=')")
        print("  COMMENT   → Lecture commentaire")
        print("  DONE      → État final (token produit)")
        print()
        print("TRANSITIONS PRINCIPALES:")
        print("  START → IDENTIFIER  : [a-zA-Z_]")
        print("  START → NUMBER      : [0-9]")
        print("  START → COLON       : ':'")
        print("  START → LESS        : '<'")
        print("  START → GREATER     : '>'")
        print("  START → COMMENT     : '{' ou '(*'")
        print("  COLON → DONE        : '=' → token :=")
        print("  LESS → DONE         : '=' → token <=")
        print("  LESS → DONE         : '>' → token <>")
        print("  GREATER → DONE      : '=' → token >=")
        print("  IDENTIFIER → DONE   : séparateur")
        print("  NUMBER → DONE       : séparateur")
        print()

def test_automate():
    """Teste l'automate avec des exemples de tokens"""
    # Crée une instance de l'automate et du visualiseur
    automate = AutomateLexer()
    visualizer = VisualizeAutomate()
    
    print(" TEST DE L'AUTOMATE LEXICAL")
    print("*" * 50)
    
    # Cas de test couvrant différents types de tokens
    test_cases = [
        "x",        # Identifiant simple
        "123",      # Nombre
        ":",        # Deux-points simple
        ":=",       # Opérateur d'assignation
        "<",        # Signe inférieur simple
        "<=",       # Inférieur ou égal
        "<>",       # Différent
        ">",        # Signe supérieur simple
        ">=",       # Supérieur ou égal
        "begin",    # Mot-clé
        "end"       # Mot-clé
    ]
    
    # Teste chaque cas
    for test_input in test_cases:
        print(f"Input: '{test_input}'")
        current_state = State.START
        buffer = ""  # Accumule les caractères lus
        
        # Simule le traitement caractère par caractère
        for char in test_input:
            next_state = automate.get_next_state(current_state, char)
            print(f"  '{char}': {current_state.name} -> {next_state.name}")
            current_state = next_state
            buffer += char  # Ajoute le caractère au buffer
        
        # Vérifie si on arrive dans un état final et détermine le type de token
        if automate.is_final_state(current_state):
            token_type = automate.get_token_type(current_state, buffer)
            print(f"   Token: {token_type.name} ('{buffer}')")
        else:
            print(f"   État non final: {current_state.name}")
        print()  # Ligne vide pour séparer les tests

# Point d'entrée du script
if __name__ == "__main__":
    # Afficher la représentation ASCII simplifiée
    VisualizeAutomate.print_ascii_automate()
    
    # Tester le fonctionnement de l'automate
    test_automate()
    
    # Générer la représentation DOT pour visualisation externe
    automate = AutomateLexer()
    dot_repr = VisualizeAutomate.generate_dot_representation(automate)
    
    print(" REPRÉSENTATION DOT (pour Graphviz):")
    print("*" * 50)
    print(dot_repr)
    
    # Sauvegarder la représentation DOT dans un fichier
    with open("automate.dot", "w") as f:
        f.write(dot_repr)
    print("\n Représentation DOT sauvegardée dans 'automate.dot'")
    print(" Pour visualiser: dot -Tpng automate.dot -o automate.png")