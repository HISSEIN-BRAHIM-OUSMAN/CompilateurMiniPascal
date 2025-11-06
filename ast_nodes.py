# Importe le décorateur dataclass pour créer des classes de données et field pour les valeurs par défaut
from dataclasses import dataclass, field
# Importe les types pour les annotations de type (améliore la maintenabilité et la documentation)
from typing import List, Optional, Any

# Définit la classe racine de l'AST (Abstract Syntax Tree) représentant un programme complet
@dataclass
class Program:
    block: 'Block'                   # Bloc principal du programme contenant déclarations et instructions
    name: Optional[str] = None       # Nom optionnel du programme (pour extensions futures)
    line: Optional[int] = None       # Numéro de ligne dans le code source pour le débogage
    column: Optional[int] = None     # Numéro de colonne dans le code source pour le débogage

# Représente un bloc de code avec déclarations et instructions
@dataclass
class Block:
    declarations: List['VarDeclaration']           # Liste des déclarations de variables
    statement: 'Statement'                         # Instruction principale ou bloc d'instructions
    constants: List['ConstDeclaration'] = field(default_factory=list)  # Liste des constantes (vide par défaut)
    line: Optional[int] = None       # Position ligne pour les messages d'erreur
    column: Optional[int] = None     # Position colonne pour les messages d'erreur

# Représente la déclaration d'une variable avec son nom et son type
@dataclass
class VarDeclaration:
    name: str      # Nom de la variable (ex: "x", "count", "temp")
    var_type: str  # Type de la variable (ex: "integer", "real" - dans cette version uniquement "integer")
    line: Optional[int] = None       # Ligne de la déclaration pour le débogage
    column: Optional[int] = None     # Colonne de la déclaration pour le débogage

# Représente la déclaration d'une constante avec son nom et sa valeur
@dataclass
class ConstDeclaration:
    name: str   # Nom de la constante (ex: "MAX_SIZE", "PI")
    value: Any  # Valeur de la constante (typiquement int, mais pourrait être étendu)
    line: Optional[int] = None       # Position pour le reporting d'erreurs
    column: Optional[int] = None     # Position pour le reporting d'erreurs

# Représente un bloc d'instructions composé (entre begin et end)
@dataclass
class CompoundStatement:
    statements: List['Statement']  # Liste des instructions dans le bloc
    line: Optional[int] = None       # Ligne du début du bloc (token BEGIN)
    column: Optional[int] = None     # Colonne du début du bloc

# Représente une instruction d'assignation (variable := expression)
@dataclass
class AssignStatement:
    variable: str        # Nom de la variable à laquelle on assigne
    expression: 'Expression'  # Expression à évaluer et assigner
    line: Optional[int] = None       # Ligne de l'assignation
    column: Optional[int] = None     # Colonne de l'assignation

# Représente une instruction conditionnelle (if-then-else)
@dataclass
class IfStatement:
    condition: 'Expression'         # Expression booléenne à évaluer
    then_statement: 'Statement'       # Instruction à exécuter si condition vraie
    else_statement: Optional['Statement'] = None  # Instruction optionnelle si condition fausse
    line: Optional[int] = None       # Ligne du mot-clé IF
    column: Optional[int] = None     # Colonne du mot-clé IF

# Représente une boucle while (while condition do instruction)
@dataclass
class WhileStatement:
    condition: 'Expression'  # Condition à évaluer à chaque itération
    body: 'Statement'          # Instruction à exécuter tant que condition vraie
    line: Optional[int] = None       # Ligne du mot-clé WHILE
    column: Optional[int] = None     # Colonne du mot-clé WHILE

# Représente une opération binaire (left operator right)
@dataclass
class BinaryOp:
    left: 'Expression'   # Opérande gauche de l'opération
    operator: str        # Opérateur (ex: "+", "-", "*", "/", "=", "<", ">")
    right: 'Expression'  # Opérande droite de l'opération
    line: Optional[int] = None       # Ligne de l'opérateur
    column: Optional[int] = None     # Colonne de l'opérateur

# Représente une opération unaire (operator operand)
@dataclass
class UnaryOp:
    operator: str        # Opérateur unaire (ex: "+", "-" pour les signes)
    operand: 'Expression'  # Opérande sur lequel appliquer l'opérateur
    line: Optional[int] = None       # Ligne de l'opérateur
    column: Optional[int] = None     # Colonne de l'opérateur

# Représente une constante numérique littérale
@dataclass
class Number:
    value: int  # Valeur numérique (dans cette version uniquement des entiers)
    line: Optional[int] = None       # Ligne du nombre dans le code source
    column: Optional[int] = None     # Colonne du nombre dans le code source

# Représente une référence à une variable
@dataclass
class Variable:
    name: str  # Nom de la variable référencée
    line: Optional[int] = None       # Ligne de la référence
    column: Optional[int] = None     # Colonne de la référence

# Définit des types union pour le typage statique - améliore l'analyse de code
# Statement peut être l'un de ces quatre types d'instructions
Statement = CompoundStatement | AssignStatement | IfStatement | WhileStatement
# Expression peut être l'un de ces quatre types d'expressions
Expression = BinaryOp | UnaryOp | Number | Variable

# Implémente le pattern Visitor pour traverser l'AST de manière polymorphique
class ASTVisitor:
    """Visiteur pour traverser l'AST - pattern classique de traitement d'arbres syntaxiques"""
    
    def visit(self, node):
        """Méthode principale pour visiter un nœud - dispatch dynamique basé sur le type"""
        # Construit le nom de méthode basé sur le type du nœud (ex: visit_Program, visit_BinaryOp)
        method_name = f'visit_{type(node).__name__}'
        # Récupère la méthode spécifique ou utilise la visite générique par défaut
        visitor = getattr(self, method_name, self.generic_visit)
        # Appelle la méthode trouvée avec le nœud en paramètre
        return visitor(node)
    
    def generic_visit(self, node):
        """Visite par défaut - parcours récursif de tous les enfants du nœud"""
        # Parcourt tous les champs définis dans la dataclass
        for field_name in node.__dataclass_fields__:
            # Récupère la valeur du champ
            value = getattr(node, field_name)
            # Si c'est une dataclass (donc un nœud AST), la visite récursivement
            if hasattr(value, '__dataclass_fields__'):
                self.visit(value)
            # Si c'est une liste, visite chaque élément qui est une dataclass
            elif isinstance(value, list):
                for item in value:
                    if hasattr(item, '__dataclass_fields__'):
                        self.visit(item)

def print_ast(node, indent: int = 0, show_position: bool = True) -> str:
    """Affiche l'AST de manière lisible avec positions optionnelles - fonction récursive"""
    # Crée le préfixe d'indentation basé sur le niveau de profondeur
    prefix = "  " * indent
    
    # Dispatch sur le type de nœud - chaque cas formate le nœud différemment
    if isinstance(node, Program):
        # Formatte les informations de position si demandées et disponibles
        pos_info = f" [{node.line}:{node.column}]" if show_position and node.line else ""
        # Ajoute le nom du programme si disponible
        name_info = f" '{node.name}'" if node.name else ""
        # Construit la ligne du programme et visite récursivement le bloc
        result = f"{prefix}Program{name_info}{pos_info}\n"
        result += print_ast(node.block, indent + 1, show_position)
        return result
    
    elif isinstance(node, Block):
        pos_info = f" [{node.line}:{node.column}]" if show_position and node.line else ""
        result = f"{prefix}Block{pos_info}\n"
        
        # Affiche les constantes si présentes
        if node.constants:
            result += f"{prefix}  Constants:\n"
            for const in node.constants:
                result += print_ast(const, indent + 2, show_position)
                
        # Affiche les déclarations de variables si présentes
        if node.declarations:
            result += f"{prefix}  Declarations:\n"
            for decl in node.declarations:
                result += print_ast(decl, indent + 2, show_position)
                
        # Affiche l'instruction principale du bloc
        result += f"{prefix}  Statement:\n{print_ast(node.statement, indent + 2, show_position)}"
        return result
    
    elif isinstance(node, VarDeclaration):
        pos_info = f" [{node.line}:{node.column}]" if show_position and node.line else ""
        return f"{prefix}Var: {node.name} : {node.var_type}{pos_info}\n"
    
    elif isinstance(node, ConstDeclaration):
        pos_info = f" [{node.line}:{node.column}]" if show_position and node.line else ""
        return f"{prefix}Const: {node.name} = {node.value}{pos_info}\n"
    
    elif isinstance(node, CompoundStatement):
        pos_info = f" [{node.line}:{node.column}]" if show_position and node.line else ""
        result = f"{prefix}Compound{pos_info}\n"
        # Affiche récursivement chaque instruction du bloc composé
        for stmt in node.statements:
            result += print_ast(stmt, indent + 1, show_position)
        return result
    
    elif isinstance(node, AssignStatement):
        pos_info = f" [{node.line}:{node.column}]" if show_position and node.line else ""
        result = f"{prefix}Assign: {node.variable} :={pos_info}\n"
        # Affiche récursivement l'expression à assigner
        result += print_ast(node.expression, indent + 1, show_position)
        return result
    
    elif isinstance(node, IfStatement):
        pos_info = f" [{node.line}:{node.column}]" if show_position and node.line else ""
        result = f"{prefix}If{pos_info}\n"
        # Affiche la condition
        result += f"{prefix}  Condition:\n{print_ast(node.condition, indent + 2, show_position)}"
        # Affiche le bloc THEN
        result += f"{prefix}  Then:\n{print_ast(node.then_statement, indent + 2, show_position)}"
        # Affiche le bloc ELSE s'il existe
        if node.else_statement:
            result += f"{prefix}  Else:\n{print_ast(node.else_statement, indent + 2, show_position)}"
        return result
    
    elif isinstance(node, WhileStatement):
        pos_info = f" [{node.line}:{node.column}]" if show_position and node.line else ""
        result = f"{prefix}While{pos_info}\n"
        # Affiche la condition de la boucle
        result += f"{prefix}  Condition:\n{print_ast(node.condition, indent + 2, show_position)}"
        # Affiche le corps de la boucle
        result += f"{prefix}  Do:\n{print_ast(node.body, indent + 2, show_position)}"
        return result
    
    elif isinstance(node, BinaryOp):
        pos_info = f" [{node.line}:{node.column}]" if show_position and node.line else ""
        result = f"{prefix}BinaryOp: {node.operator}{pos_info}\n"
        # Affiche récursivement les opérandes gauche et droite
        result += print_ast(node.left, indent + 1, show_position)
        result += print_ast(node.right, indent + 1, show_position)
        return result
    
    elif isinstance(node, UnaryOp):
        pos_info = f" [{node.line}:{node.column}]" if show_position and node.line else ""
        result = f"{prefix}UnaryOp: {node.operator}{pos_info}\n"
        # Affiche récursivement l'opérande
        result += print_ast(node.operand, indent + 1, show_position)
        return result
    
    elif isinstance(node, Number):
        pos_info = f" [{node.line}:{node.column}]" if show_position and node.line else ""
        return f"{prefix}Number: {node.value}{pos_info}\n"
    
    elif isinstance(node, Variable):
        pos_info = f" [{node.line}:{node.column}]" if show_position and node.line else ""
        return f"{prefix}Variable: {node.name}{pos_info}\n"
    
    # Cas de fallback pour les types de nœuds non reconnus
    return f"{prefix}Unknown node: {type(node)}\n"