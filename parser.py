# Importe les types de données pour les annotations de type (améliore la maintenabilité)
from typing import List, Optional, Set
# Importe les classes et types depuis les modules personnalisés
from lexer import Token, TokenType, LexerError
from ast_nodes import *

# Définit une exception personnalisée pour les erreurs d'analyse syntaxique
class ParserError(Exception):
    def __init__(self, message: str, token: Optional[Token] = None):
        # Stocke le token problématique pour un diagnostic précis
        self.token = token
        if token:
            # Construit un message d'erreur détaillé avec position et information du token
            position_info = f"ligne {token.line}, colonne {token.column}"
            super().__init__(
                f"Erreur syntaxique à la {position_info}: {message}\n"
                f"Token rencontré: {token.type.name} ('{token.value}')"
            )
        else:
            # Message d'erreur générique quand aucun token n'est disponible
            super().__init__(f"Erreur syntaxique: {message}")

# Classe principale de l'analyseur syntaxique (Parser)
class Parser:
    def __init__(self, tokens: List[Token]):
        # Initialise la liste des tokens générés par le lexer
        self.tokens = tokens
        # Position courante dans la liste des tokens (index)
        self.pos = 0
        # Token actuellement examiné (None si fin de liste)
        self.current_token = self.tokens[0] if tokens else None
        # Ensemble pour suivre les variables déclarées (éviter les doublons)
        self.declared_vars: Set[str] = set()
    
    def error(self, msg: str):
        # Lance une exception ParserError avec le message et le token courant
        raise ParserError(msg, self.current_token)
    
    def peek(self, offset: int = 1) -> Optional[Token]:
        """Regarde les tokens futurs sans avancer - essentiel pour l'analyse prédictive"""
        pos = self.pos + offset
        # Retourne le token à la position demandée ou None si hors limites
        return self.tokens[pos] if pos < len(self.tokens) else None
    
    def sync_to_safe_point(self):
        """Tente de resynchroniser après une erreur en cherchant des points de repère"""
        # Définit les tokens considérés comme sûrs pour reprendre l'analyse
        safe_tokens = {
            TokenType.SEMICOLON, TokenType.BEGIN, TokenType.END,
            TokenType.IF, TokenType.WHILE, TokenType.DOT
        }
        
        print(" Tentative de resynchronisation...")
        
        # Avance jusqu'à trouver un token sûr
        while self.current_token and self.current_token.type not in safe_tokens:
            self.advance()
        
        # Si on trouve un séparateur, avance pour repartir sur de bonnes bases
        if self.current_token and self.current_token.type in [TokenType.SEMICOLON, TokenType.DOT]:
            self.advance()

    def advance(self):
        """Avance au token suivant - méthode fondamentale de navigation"""
        self.pos += 1
        if self.pos < len(self.tokens):
            # Met à jour le token courant
            self.current_token = self.tokens[self.pos]
        else:
            # Marque la fin de l'analyse
            self.current_token = None

    def expect(self, token_type: TokenType) -> Token:
        """Vérifie que le token courant est du type attendu - cœur de la validation syntaxique"""
        if not self.current_token:
            self.error(f"Attendu {token_type.name}, mais fin de fichier rencontrée")
        
        # Vérifie la correspondance entre token attendu et token réel
        if self.current_token.type != token_type:
            self.error(f"Attendu {token_type.name}, trouvé {self.current_token.type.name}")
        
        # Récupère le token et avance pour continuer l'analyse
        token = self.current_token
        self.advance()
        return token
    
    def parse(self) -> Program:
        """Point d'entrée principal: <program> ::= <block> "." """
        try:
            # Analyse le bloc principal du programme
            block = self.parse_block()
            
            # VÉRIFICATION : s'assurer qu'il reste le point final
            if not self.current_token:
                self.error("Point final '.' attendu à la fin du programme")
            
            # Consomme le point final obligatoire
            self.expect(TokenType.DOT)
            
            # VÉRIFICATION : s'assurer que le programme se termine correctement
            if self.current_token and self.current_token.type != TokenType.EOF:
                self.error("Contenu inattendu après le point final")
                
            # Retourne l'AST complet du programme
            return Program(block=block)
            
        except ParserError as e:
            # Gestion d'erreur avec resynchronisation
            print(f" Erreur lors de l'analyse syntaxique: {e}")
            self.sync_to_safe_point()
            raise
    
    def parse_block(self) -> Block:
        """<block> ::= [<const_decl>] [<var_decl>] <statement> - structure de base d'un bloc"""
        # Analyse les déclarations de constantes (optionnelles)
        constants = self.parse_const_declarations()
        # Analyse les déclarations de variables (optionnelles)
        declarations = self.parse_var_declarations()
        # Analyse l'instruction principale (obligatoire)
        statement = self.parse_statement()
        return Block(declarations=declarations, constants=constants, statement=statement)
    
    def parse_const_declarations(self) -> List[ConstDeclaration]:
        """<const_decl> ::= "const" <const_list> ";" | ε (optionnel)"""
        constants = []
        
        # Vérifie la présence du mot-clé CONST
        if self.current_token and self.current_token.type == TokenType.CONST:
            self.advance()
            # Analyse la liste des constantes
            constants = self.parse_const_list()
            # Consomme le point-virgule terminal
            self.expect(TokenType.SEMICOLON)
        
        return constants
    
    def parse_const_list(self) -> List[ConstDeclaration]:
        """<const_list> ::= <const_def> ("," <const_def>)* - liste séparée par virgules"""
        constants = []
        
        # Boucle pour traiter toutes les constantes
        while True:
            # Récupère l'identifiant de la constante
            name_token = self.expect(TokenType.IDENTIFIER)
            # Consomme le signe égal
            self.expect(TokenType.EQUAL)
            
            # Vérifie qu'un nombre suit bien le signe égal
            if not self.current_token or self.current_token.type != TokenType.NUMBER:
                self.error("Nombre attendu pour constante")
            
            # Récupère la valeur numérique
            value_token = self.expect(TokenType.NUMBER)
            
            # Crée le nœud AST pour la constante
            constants.append(ConstDeclaration(
                name=name_token.value, 
                value=value_token.value,
                line=name_token.line,
                column=name_token.column
            ))
            
            # Vérifie s'il y a d'autres constantes
            if self.current_token and self.current_token.type == TokenType.COMMA:
                self.advance()
            else:
                break
        
        return constants
    
    def parse_var_declarations(self) -> List[VarDeclaration]:
        """<var_decl> ::= "var" <var_list> ";" | ε (optionnel)"""
        declarations = []
        
        # Vérifie la présence du mot-clé VAR
        if self.current_token and self.current_token.type == TokenType.VAR:
            self.advance()
            # Analyse la liste des variables
            declarations = self.parse_var_list()
            # Consomme le point-virgule terminal
            self.expect(TokenType.SEMICOLON)
        
        return declarations
    
    def parse_var_list(self) -> List[VarDeclaration]:
        """<var_list> ::= <identifier> ":" "integer" ("," <var_list>)? - déclarations de variables"""
        declarations = []
        
        try:
            # Boucle pour traiter toutes les déclarations
            while True:
                # Récupère le nom de la variable
                name_token = self.expect(TokenType.IDENTIFIER)
                
                # Vérifie que la variable n'est pas déjà déclarée
                if name_token.value in self.declared_vars:
                    self.error(f"Variable '{name_token.value}' déjà déclarée")
                
                # Consomme le deux-points
                self.expect(TokenType.COLON)
                # Consomme le type (uniquement integer dans cette grammaire)
                type_token = self.expect(TokenType.INTEGER)
                
                # Crée le nœud AST pour la déclaration
                declarations.append(VarDeclaration(
                    name=name_token.value, 
                    var_type='integer',
                    line=name_token.line,
                    column=name_token.column
                ))
                # Ajoute la variable à l'ensemble des variables déclarées
                self.declared_vars.add(name_token.value)
                
                # Vérifie s'il y a d'autres déclarations
                if self.current_token and self.current_token.type == TokenType.COMMA:
                    self.advance()
                    # Vérifie qu'un identifiant suit la virgule
                    if not self.current_token or self.current_token.type != TokenType.IDENTIFIER:
                        self.error("Identifiant attendu après ','")
                else:
                    break
                    
        except ParserError:
            # En cas d'erreur, tente de se resynchroniser
            self.sync_to_safe_point()
            raise
        
        return declarations
    
    def parse_statement(self) -> Statement:
        """<statement> ::= <compound_stmt> | <assign_stmt> | <if_stmt> | <while_stmt> - point de dispatch"""
        if not self.current_token:
            self.error("Instruction attendue")
        
        # Dispatch vers le type d'instruction approprié selon le token courant
        if self.current_token.type == TokenType.BEGIN:
            return self.parse_compound_statement()
        elif self.current_token.type == TokenType.IF:
            return self.parse_if_statement()
        elif self.current_token.type == TokenType.WHILE:
            return self.parse_while_statement()
        elif self.current_token.type == TokenType.IDENTIFIER:
            return self.parse_assign_statement()
        else:
            self.error(f"Instruction invalide: {self.current_token.type.name}")
    
    def parse_compound_statement(self) -> CompoundStatement:
        """<compound_stmt> ::= "begin" <stmt_list> "end" - bloc d'instructions"""
        begin_token = self.expect(TokenType.BEGIN)
        statements = []
        
        # Cas particulier : bloc begin-end vide
        if self.current_token and self.current_token.type == TokenType.END:
            self.advance()
            return CompoundStatement(
                statements=statements,
                line=begin_token.line,
                column=begin_token.column
            )
        
        # Analyse la première instruction
        statements.append(self.parse_statement())
        
        # Analyse les instructions supplémentaires séparées par des points-virgules
        while self.current_token and self.current_token.type == TokenType.SEMICOLON:
            self.advance()
            
            # Vérifie si on arrive à la fin du bloc
            if self.current_token and self.current_token.type == TokenType.END:
                break
                
            statements.append(self.parse_statement())
        
        # Consomme le END final
        self.expect(TokenType.END)
        return CompoundStatement(
            statements=statements,
            line=begin_token.line,
            column=begin_token.column
        )
    
    def parse_assign_statement(self) -> AssignStatement:
        """<assign_stmt> ::= <identifier> ":=" <expression> - assignation de variable"""
        var_token = self.expect(TokenType.IDENTIFIER)
        
        # CORRECTION CRITIQUE : vérification robuste de l'opérateur d'assignation
        if not self.current_token:
            self.error(f"Opérateur d'assignation ':=' attendu après '{var_token.value}'")
        
        # Vérifie spécifiquement l'opérateur d'assignation
        if self.current_token.type != TokenType.ASSIGN:
            self.error(f"Opérateur d'assignation ':=' attendu, trouvé '{self.current_token.value}'")
        
        assign_token = self.expect(TokenType.ASSIGN)
        
        # Vérifier qu'il y a une expression après :=
        if not self.current_token:
            self.error("Expression attendue après ':='")
        
        # Analyse l'expression à droite de l'assignation
        expr = self.parse_expression()
        return AssignStatement(
            variable=var_token.value,
            expression=expr,
            line=var_token.line,
            column=var_token.column
        )
    
    def parse_if_statement(self) -> IfStatement:
        """<if_stmt> ::= "if" <expression> "then" <statement> ("else" <statement>)? - conditionnelle"""
        if_token = self.expect(TokenType.IF)
        
        # Vérifier qu'il y a une condition après IF
        if not self.current_token:
            self.error("Condition attendue après 'if'")
        
        # Analyse la condition
        condition = self.parse_expression()
        self.expect(TokenType.THEN)
        
        # Vérifier qu'il y a une instruction après THEN
        if not self.current_token:
            self.error("Instruction attendue après 'then'")
        
        # Analyse le bloc THEN
        then_stmt = self.parse_statement()
        
        # Partie ELSE optionnelle
        else_stmt = None
        if self.current_token and self.current_token.type == TokenType.ELSE:
            self.advance()
            
            # Vérifier qu'il y a une instruction après ELSE
            if not self.current_token:
                self.error("Instruction attendue après 'else'")
                
            # Analyse le bloc ELSE
            else_stmt = self.parse_statement()
        
        return IfStatement(
            condition=condition,
            then_statement=then_stmt,
            else_statement=else_stmt,
            line=if_token.line,
            column=if_token.column
        )
    
    def parse_while_statement(self) -> WhileStatement:
        """<while_stmt> ::= "while" <expression> "do" <statement> - boucle while"""
        while_token = self.expect(TokenType.WHILE)
        
        # Vérifier qu'il y a une condition après WHILE
        if not self.current_token:
            self.error("Condition attendue après 'while'")
        
        # Analyse la condition
        condition = self.parse_expression()
        self.expect(TokenType.DO)
        
        # Vérifier qu'il y a une instruction après DO
        if not self.current_token:
            self.error("Instruction attendue après 'do'")
        
        # Analyse le corps de la boucle
        body = self.parse_statement()
        return WhileStatement(
            condition=condition,
            body=body,
            line=while_token.line,
            column=while_token.column
        )
    
    def parse_expression(self) -> Expression:
        """<expression> ::= <comparison> | <arith_expr> - point d'entrée des expressions"""
        return self.parse_comparison()
    
    def parse_comparison(self) -> Expression:
        """Sépare mieux les comparaisons des expressions arithmétiques - priorité des opérateurs"""
        # Analyse le côté gauche (expression arithmétique)
        left = self.parse_arith_expression()
        
        # Vérifie si on a un opérateur de comparaison
        if self.current_token and self.current_token.type in [
            TokenType.EQUAL, TokenType.LESS, TokenType.GREATER,
            TokenType.LESS_EQUAL, TokenType.GREATER_EQUAL, TokenType.NOT_EQUAL
        ]:
            op_token = self.current_token
            self.advance()
            # Analyse le côté droit
            right = self.parse_arith_expression()
            return BinaryOp(
                left=left, 
                operator=op_token.value, 
                right=right,
                line=op_token.line,
                column=op_token.column
            )
        
        # Si pas de comparaison, retourne simplement l'expression arithmétique
        return left
    
    def parse_arith_expression(self) -> Expression:
        """<arith_expr> ::= <term> (("+" | "-") <term>)* - additions et soustractions"""
        # Analyse le premier terme
        node = self.parse_term()
        
        # Traite les additions et soustractions successives (associativité à gauche)
        while self.current_token and self.current_token.type in [TokenType.PLUS, TokenType.MINUS]:
            op_token = self.current_token
            self.advance()
            right = self.parse_term()
            node = BinaryOp(
                left=node, 
                operator=op_token.value, 
                right=right,
                line=op_token.line,
                column=op_token.column
            )
        
        return node
    
    def parse_term(self) -> Expression:
        """<term> ::= <factor> (("*" | "/") <factor>)* - multiplications et divisions"""
        # Analyse le premier facteur
        node = self.parse_factor()
        
        # Traite les multiplications et divisions successives (priorité sur + et -)
        while self.current_token and self.current_token.type in [TokenType.MULTIPLY, TokenType.DIVIDE]:
            op_token = self.current_token
            self.advance()
            right = self.parse_factor()
            node = BinaryOp(
                left=node, 
                operator=op_token.value, 
                right=right,
                line=op_token.line,
                column=op_token.column
            )
        
        return node
    
    def parse_factor(self) -> Expression:
        """<factor> ::= <identifier> | <number> | "(" <expression> ")" | ("+" | "-") <factor> - éléments de base"""
        if not self.current_token:
            self.error("Expression attendue")
        
        # Cas 1: Littéral numérique
        if self.current_token.type == TokenType.NUMBER:
            token = self.current_token
            self.advance()
            return Number(
                value=token.value,
                line=token.line,
                column=token.column
            )
        
        # Cas 2: Variable
        if self.current_token.type == TokenType.IDENTIFIER:
            token = self.current_token
            self.advance()
            return Variable(
                name=token.value,
                line=token.line,
                column=token.column
            )
        
        # Cas 3: Expression entre parenthèses
        if self.current_token.type == TokenType.LPAREN:
            lparen_token = self.current_token
            self.advance()
            expr = self.parse_expression()
            self.expect(TokenType.RPAREN)
            # Hérite la position de la parenthèse ouvrante
            expr.line = lparen_token.line
            expr.column = lparen_token.column
            return expr
        
        # Cas 4: Opérateur unaire (+ ou -)
        if self.current_token.type in [TokenType.PLUS, TokenType.MINUS]:
            op_token = self.current_token
            self.advance()
            operand = self.parse_factor()
            return UnaryOp(
                operator=op_token.value,
                operand=operand,
                line=op_token.line,
                column=op_token.column
            )
        
        # Cas d'erreur: token inattendu
        self.error(f"Facteur invalide: {self.current_token.type.name}")