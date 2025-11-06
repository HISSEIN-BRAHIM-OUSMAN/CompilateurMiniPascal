# Importe le module pour les expressions régulières (reconnaissance de motifs)
import re
# Importe Enum pour créer des types énumérés et auto() pour la génération automatique de valeurs
from enum import Enum, auto
# Importe dataclass pour créer des classes de données avec moins de code boilerplate
from dataclasses import dataclass
# Importe les types pour les annotations (améliore la lisibilité et les vérifications)
from typing import List, Optional

# Définition des types de tokens comme énumération pour une meilleure sécurité typique
class TokenType(Enum):
    # Section 1: Mots-clés du langage (reconnaissables par leur forme réservée)
    VAR = auto()      # Mot-clé pour déclarer des variables
    INTEGER = auto()  # Type de données entier
    BEGIN = auto()    # Début d'un bloc d'instructions
    END = auto()      # Fin d'un bloc d'instructions
    IF = auto()       # Structure conditionnelle
    THEN = auto()     # Partie 'alors' d'un conditionnel
    ELSE = auto()     # Partie 'sinon' d'un conditionnel
    WHILE = auto()    # Structure de boucle
    DO = auto()       # Mot-clé pour les boucles do-while
    PROGRAM = auto()  # Déclaration de programme
    CONST = auto()    # Déclaration de constantes
    
    # Section 2: Opérateurs arithmétiques
    ASSIGN = auto()      # Opérateur d'assignation :=
    PLUS = auto()        # Opérateur d'addition +
    MINUS = auto()       # Opérateur de soustraction -
    MULTIPLY = auto()    # Opérateur de multiplication *
    DIVIDE = auto()      # Opérateur de division /
    
    # Section 3: Opérateurs de comparaison
    EQUAL = auto()       # Égalité =
    LESS = auto()        # Inférieur strict <
    GREATER = auto()     # Supérieur strict >
    LESS_EQUAL = auto()  # Inférieur ou égal <=
    GREATER_EQUAL = auto() # Supérieur ou égal >=
    NOT_EQUAL = auto()   # Différent <>
    
    # Section 4: Délimiteurs et séparateurs
    SEMICOLON = auto()   # Point-virgule ; (fin d'instruction)
    COLON = auto()       # Deux-points : (déclaration de type)
    COMMA = auto()       # Virgule , (séparateur de liste)
    DOT = auto()         # Point . (fin de programme)
    LPAREN = auto()      # Parenthèse ouvrante (
    RPAREN = auto()      # Parenthèse fermante )
    
    # Section 5: Identifiants et littéraux
    IDENTIFIER = auto()  # Noms de variables/fonctions
    NUMBER = auto()      # Valeurs numériques littérales
    
    # Section 6: Marqueur de fin
    EOF = auto()         # End Of File - fin du flux de tokens

# Définit une classe de données pour représenter un token avec ses attributs
@dataclass
class Token:
    type: TokenType      # Catégorie du token (VAR, NUMBER, etc.)
    value: any           # Valeur littérale du token (texte ou nombre)
    line: int            # Numéro de ligne dans le code source
    column: int          # Numéro de colonne dans le code source
    
    def __repr__(self):
        """Représentation lisible du token pour le debugging"""
        # Formatte la valeur avec guillemets si elle existe
        value_str = f"'{self.value}'" if self.value is not None else "None"
        # Retourne une chaîne formatée: Token(NOM_TYPE, 'valeur', ligne:colonne)
        return f"Token({self.type.name}, {value_str}, {self.line}:{self.column})"

# Exception personnalisée pour les erreurs d'analyse lexicale
class LexerError(Exception):
    def __init__(self, message: str, line: int, column: int):
        # Stocke les informations de position pour un diagnostic précis
        self.message = message
        self.line = line
        self.column = column
        # Construit un message d'erreur complet avec localisation
        super().__init__(f"Erreur lexicale à la ligne {line}, colonne {column}: {message}")

# Classe principale de l'analyseur lexical (Lexer)
class Lexer:
    def __init__(self, source_code: str):
        # Code source complet à analyser
        self.source = source_code
        # Position actuelle dans le code source
        self.pos = 0
        # Numéro de ligne courante (commence à 1)
        self.line = 1
        # Numéro de colonne courante (commence à 1)
        self.column = 1
        # Liste qui contiendra tous les tokens générés
        self.tokens: List[Token] = []
        
        # Dictionnaire des mots-clés reconnus (en minuscules)
        self.keywords = {
            'var': TokenType.VAR,
            'integer': TokenType.INTEGER,
            'begin': TokenType.BEGIN,
            'end': TokenType.END,
            'if': TokenType.IF,
            'then': TokenType.THEN,
            'else': TokenType.ELSE,
            'while': TokenType.WHILE,
            'do': TokenType.DO,
            'program': TokenType.PROGRAM,
            'const': TokenType.CONST,
        }
    
    def current_char(self) -> Optional[str]:
        """Retourne le caractère courant ou None si fin de fichier"""
        if self.pos >= len(self.source):
            return None
        return self.source[self.pos]
    
    def peek(self, offset: int = 1) -> Optional[str]:
        """Regarde les caractères futurs sans avancer (analyse lookahead)"""
        pos = self.pos + offset
        if pos >= len(self.source):
            return None
        return self.source[pos]
    
    def advance(self):
        """Avance d'un caractère et met à jour la position (ligne/colonne)"""
        if self.pos < len(self.source):
            # Gestion spéciale des sauts de ligne
            if self.source[self.pos] == '\n':
                self.line += 1      # Incrémente le numéro de ligne
                self.column = 1     # Réinitialise la colonne
            else:
                self.column += 1    # Incrémente la colonne
            self.pos += 1           # Avance la position
    
    def skip_whitespace(self):
        """Ignore tous les caractères d'espacement (espaces, tabulations, retours)"""
        while self.current_char() and self.current_char().isspace():
            self.advance()
    
    def skip_comment(self):
        """Gère les commentaires de style { ... } - typiques de Pascal"""
        start_line = self.line
        start_col = self.column
        
        self.advance()  # consommer le '{' d'ouverture
        
        # Parcourt tous les caractères jusqu'au '}' de fermeture
        while self.current_char() and self.current_char() != '}':
            self.advance()
        
        # Vérifie que le commentaire est bien fermé
        if self.current_char() == '}':
            self.advance()  # consommer le '}' de fermeture
        else:
            raise LexerError("Commentaire non fermé", start_line, start_col)
    
    def skip_comment_pascal(self):
        """Gère les commentaires Pascal traditionnels (* ... *)"""
        start_line = self.line
        start_col = self.column
        
        self.advance()  # consommer '('
        self.advance()  # consommer '*'
        
        # Parcourt jusqu'à trouver la séquence de fermeture '*)'
        while self.current_char():
            if self.current_char() == '*' and self.peek() == ')':
                self.advance()  # consommer '*'
                self.advance()  # consommer ')'
                return
            self.advance()
        
        # Si on arrive ici, le commentaire n'a pas été fermé
        raise LexerError("Commentaire Pascal non fermé", start_line, start_col)
    
    def read_number(self) -> Token:
        """Lit un nombre entier et retourne un token NUMBER"""
        start_line = self.line
        start_col = self.column
        num_str = ''  # Accumulateur pour les chiffres
        
        # Lit tous les chiffres consécutifs
        while self.current_char() and self.current_char().isdigit():
            num_str += self.current_char()
            self.advance()
        
        # Convertit la chaîne en entier et crée le token
        return Token(TokenType.NUMBER, int(num_str), start_line, start_col)
    
    def read_identifier(self) -> Token:
        """Lit un identifiant ou mot-clé et retourne le token approprié"""
        start_line = self.line
        start_col = self.column
        id_str = ''  # Accumulateur pour les caractères de l'identifiant
        
        # Lit les caractères alphanumériques et underscores
        while self.current_char() and (self.current_char().isalnum() or self.current_char() == '_'):
            id_str += self.current_char()
            self.advance()
        
        # Vérifie si c'est un mot-clé (comparaison insensible à la casse)
        id_lower = id_str.lower()
        token_type = self.keywords.get(id_lower, TokenType.IDENTIFIER)
        
        return Token(token_type, id_str, start_line, start_col)
    
    def tokenize(self) -> List[Token]:
        """Méthode principale qui transforme le code source en liste de tokens"""
        try:
            # Boucle principale de traitement de tous les caractères
            while self.current_char():
                # Étape 1: Ignorer les espaces blancs
                self.skip_whitespace()
                
                # Vérifier à nouveau après avoir sauté les espaces
                if not self.current_char():
                    break
                
                # Étape 2: Gestion des commentaires
                if self.current_char() == '{':
                    self.skip_comment()
                    continue  # Reprend au début de la boucle
                
                if self.current_char() == '(' and self.peek() == '*':
                    self.skip_comment_pascal()
                    continue  # Reprend au début de la boucle
                
                # Sauvegarde la position de départ pour le token courant
                start_line = self.line
                start_col = self.column
                char = self.current_char()
                
                # Étape 3: Reconnaissance des nombres (commencent par un chiffre)
                if char.isdigit():
                    self.tokens.append(self.read_number())
                    continue
                
                # Étape 4: Reconnaissance des identifiants et mots-clés
                if char.isalpha() or char == '_':
                    self.tokens.append(self.read_identifier())
                    continue
                
                # Étape 5: CORRECTION CRITIQUE - Opérateur d'assignation := 
                # DOIT ÊTRE VÉRIFIÉ AVANT le deux-points simple
                if char == ':' and self.peek() == '=':
                    self.advance()  # consommer ':'
                    self.advance()  # consommer '='
                    self.tokens.append(Token(TokenType.ASSIGN, ':=', start_line, start_col))
                    continue
                
                # Étape 6: Deux-points simple (APRÈS avoir vérifié :=)
                if char == ':':
                    self.advance()
                    self.tokens.append(Token(TokenType.COLON, ':', start_line, start_col))
                    continue
                
                # Étape 7: Opérateurs de comparaison avec lookahead
                if char == '<':
                    self.advance()
                    if self.current_char() == '=':
                        self.advance()
                        self.tokens.append(Token(TokenType.LESS_EQUAL, '<=', start_line, start_col))
                    elif self.current_char() == '>':
                        self.advance()
                        self.tokens.append(Token(TokenType.NOT_EQUAL, '<>', start_line, start_col))
                    else:
                        self.tokens.append(Token(TokenType.LESS, '<', start_line, start_col))
                    continue
                
                if char == '>':
                    self.advance()
                    if self.current_char() == '=':
                        self.advance()
                        self.tokens.append(Token(TokenType.GREATER_EQUAL, '>=', start_line, start_col))
                    else:
                        self.tokens.append(Token(TokenType.GREATER, '>', start_line, start_col))
                    continue
                
                # Étape 8: Opérateurs et délimiteurs simples (un seul caractère)
                simple_tokens = {
                    '+': TokenType.PLUS,
                    '-': TokenType.MINUS,
                    '*': TokenType.MULTIPLY,
                    '/': TokenType.DIVIDE,
                    '=': TokenType.EQUAL,
                    ';': TokenType.SEMICOLON,
                    ',': TokenType.COMMA,
                    '.': TokenType.DOT,
                    '(': TokenType.LPAREN,
                    ')': TokenType.RPAREN,
                }
                
                if char in simple_tokens:
                    self.advance()
                    self.tokens.append(Token(simple_tokens[char], char, start_line, start_col))
                    continue
                
                # Étape 9: Caractère non reconnu - erreur lexicale
                raise LexerError(f"Caractère invalide: '{char}'", start_line, start_col)
            
            # Étape 10: Ajouter le token EOF (End Of File) en fin d'analyse
            self.tokens.append(Token(TokenType.EOF, None, self.line, self.column))
            return self.tokens
            
        # Gestion des erreurs spécifiques au lexer
        except LexerError:
            raise  # Relance l'erreur telle quelle
        # Gestion des erreurs inattendues
        except Exception as e:
            raise LexerError(f"Erreur inattendue: {e}", self.line, self.column)