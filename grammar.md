# Compilateur MiniPascal

Un compilateur complet pour un sous-ensemble du langage Pascal, implémenté en Python avec une architecture modulaire et des outils de visualisation pédagogique.

## Table des Matières

- [Architecture](#architecture)
- [Installation](#installation)
- [Utilisation](#utilisation)
- [Fonctionnalités](#fonctionnalités)
- [Structure du Projet](#structure-du-projet)
- [Exemples](#exemples)
- [Documentation Technique](#documentation-technique)

## Architecture

### Phases de Compilation

| Phase                  | Module               | Description |
|------------------------|----------------------|-------------|
| Analyse Lexicale       | `lexer.py`           | Transformation du code source en flux de tokens |
| Analyse Syntaxique     | `parser.py`          | Vérification de la conformité grammaticale |
| Construction AST       | `ast_nodes.py`       | Génération de l'arbre syntaxique abstrait |
| Automate Lexical       | `automate.py`        | Reconnaissance lexicale par automate à états finis |
| Orchestration          | `compiler.py`        | Coordination des phases de compilation |

## Installation

```bash
# Cloner le projet
git clone <votre-repo>
cd compilateur-minipascal

# Vérifier la version de Python (3.8+ recommandé)
python --version

## Utilisation

# Mode Standard
# Compiler du code inline
python compiler.py -c "var x: integer; begin x := 5 end."

# Compiler un fichier source
python compiler.py tests/test_valid.pas

## Mode avec Visualisation d'Automate
# Avec affichage de l'automate
python compiler_with_automate.py --automate -c "var x: integer; begin x := 5 end."

# Avec un fichier
python compiler_with_automate.py --automate tests/test_valid.pas

# Mode Débogage
# Tester l'automate lexical
python automated_lexer.py

# Visualiser l'automate
python automate.py

# Convertir en image (nécessite Graphviz)
dot -Tpng automate.dot -o automate.png


# Fonctionnalités
# Langage Supporté

# Déclarations :
var x: integer;
const PI = 3.14;

# Structures de contrôle :
if condition then statement [else statement]
while condition do statement

# Expressions :
x := 42
a + b * c
(x > 10) and (y < 20)

# Analyse Lexicale Avancée
Mots-clés : var, begin, end, if, then, else, while, do
Opérateurs : :=, =, <, >, <=, >=, <>, +, -, *, /
Délimiteurs : ;, :, ,, ., (, )
Commentaires : { ... } et (* ... *)
Nombres : entiers uniquement
Identifiants : lettres, chiffres, underscore

# Arbre Syntaxique Abstrait (AST)
# Structure hiérarchique complète avec métadonnées de position :
Program
└── Block
    ├── Declarations: [VarDeclaration, ConstDeclaration]
    └── Statement: [AssignStatement, IfStatement, WhileStatement, CompoundStatement]

# Structure du Projet
compilateur-minipascal/
├── compiler.py              # Compilateur principal
├── lexer.py                 # Analyseur lexical
├── parser.py                # Analyseur syntaxique
├── ast_nodes.py             # Définitions des nœuds AST
├── automate.py              # Automate à états finis
├── automated_lexer.py       # Lexer utilisant l'automate
├── compiler_with_automate.py # Version avec visualisation
└── README.md                # Documentation

# Description des Modules

# lexer.py
Découpe le code source en tokens
Gestion des positions (ligne/colonne)
Reconnaissance des motifs lexicaux

# automate.py
Implémentation d’un automate à états finis
Table de transitions explicite
Visualisation en ASCII et DOT (Graphviz)

# parser.py
Analyseur syntaxique descendant récursif
Construction de l’AST
Gestion d’erreurs robuste avec messages contextuels

# ast_nodes.py
Dataclasses pour tous les nœuds de l’AST
Pattern Visitor pour la traversée
Affichage formaté de l’arbre

# Exemples
# Programme Simple
var x: integer;
begin
    x := 42;
    if x > 10 then
        x := x - 1
end.

# Avec Constantes et Boucle
const MAX = 100;
var i: integer;
begin
    i := 0;
    while i < MAX do
        i := i + 1
end.

# Sortie Typique
ANALYSE LEXICALE
15 tokens reconnus

LISTE DES TOKENS:
--------------------------------------------------
  1. Token(VAR, 'var', 1:1)
  2. Token(IDENTIFIER, 'x', 1:5)
  3. Token(COLON, ':', 1:6)
  ...
--------------------------------------------------

ARBRE SYNTAXIQUE:
Program
  Block
    Declarations:
      Var: x : integer
    Statement:
      Compound
        Assign: x :=
          Number: 42


# Documentation Technique
# Grammaire EBNF
program    ::= block "."
block      ::= [const_decl] [var_decl] statement
const_decl ::= "const" const_list ";"
var_decl   ::= "var" var_list ";"
statement  ::= compound_stmt | assign_stmt | if_stmt | while_stmt
compound_stmt ::= "begin" stmt_list "end"
assign_stmt ::= identifier ":=" expression
if_stmt    ::= "if" expression "then" statement ["else" statement]
while_stmt ::= "while" expression "do" statement
expression ::= comparison (("=" | "<" | ">" | "<=" | ">=" | "<>") comparison)*

# Grammaire Formelle (BNF)
<program>       ::= <block> "."
<block>         ::= [<var_decl>] <statement>
<var_decl>      ::= "var" <var_list> ";" | ε
<var_list>      ::= <identifier> ":" "integer" ("," <var_list>)?
<statement>     ::= <compound_stmt> | <assign_stmt> | <if_stmt> | <while_stmt>
<compound_stmt> ::= "begin" <stmt_list> "end"
<stmt_list>     ::= <statement> (";" <statement>)*
<assign_stmt>   ::= <identifier> ":=" <expression>
<if_stmt>       ::= "if" <expression> "then" <statement> ("else" <statement>)?
<while_stmt>    ::= "while" <expression> "do" <statement>
<expression>    ::= <term> (("+" | "-") <term>)*
<term>          ::= <factor> (("*" | "/") <factor>)*
<factor>        ::= <identifier> | <number> | "(" <expression> ")" | ("+" | "-") <factor>
<comparison>    ::= <expression> ("=" | "<" | ">" | "<=" | ">=" | "<>") <expression>


# Priorités des Opérateurs
(), + (unaire), - (unaire)
*, /
+, - (binaire)
=, <, >, <=, >=, <>
and, or (réservé pour extension)

# États de l'Automate
START : État initial
IDENTIFIER : Reconnaissance d’identifiant
NUMBER : Reconnaissance de nombre
COLON : Détection de : (pour :=)
LESS/GREATER : Opérateurs de comparaison
COMMENT : Traitement des commentaires
DONE : État final

# Gestion d'Erreurs
Messages contextuels avec ligne et colonne
Resynchronisation après erreurs syntaxiques
Diagnostic précis des problèmes lexicaux et syntaxiques

# Valeur Pédagogique
Ce projet illustre les concepts fondamentaux de la compilation :

Architecture des compilateurs
Analyse lexicale et syntaxique
Automates à états finis
Structures arborescentes
Patterns de conception (Visitor, etc.)

# Évolutions Futures
Support des types réels et booléens
Fonctions et procédures
Optimisation du code intermédiaire
Interface graphique
Génération de code machine (ex: LLVM, x86)