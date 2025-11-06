# Importe les classes du lexer original pour l'héritage et la compatibilité
from lexer import Lexer, Token, TokenType
# Importe les classes de l'automate à états finis
from automate import AutomateLexer, State, VisualizeAutomate

class AutomatedLexer(Lexer):
    """Version du lexer utilisant l'automate à états finis - Classe hybride"""
    
    def __init__(self, source_code: str):
        # Appelle le constructeur de la classe parent Lexer pour l'initialisation de base
        super().__init__(source_code)
        # Crée une instance de l'automate à états finis
        self.automate = AutomateLexer()
        # Initialise l'état courant de l'automate à START (état initial)
        self.current_state = State.START
        # Buffer pour accumuler les caractères du token en cours de reconnaissance
        self.buffer = ""
        # Position de départ du token courant (ligne)
        self.start_line = 1
        # Position de départ du token courant (colonne)
        self.start_column = 1
    
    def tokenize_with_automate(self) -> list:
        """Tokenise en utilisant l'automate à états finis - Méthode principale"""
        # En-tête informatif pour le débogage et la démonstration
        print(" UTILISATION DE L'AUTOMATE POUR L'ANALYSE LEXICALE")
        print("*" * 60)
        
        # Initialise l'index de parcours du code source
        i = 0
        # Boucle principale de parcours caractère par caractère
        while i < len(self.source):
            # Récupère le caractère courant
            char = self.source[i]
            
            # Gestion des sauts de ligne et colonnes - mise à jour de la position
            if char == '\n':
                # Incrémente le compteur de ligne et réinitialise la colonne
                self.line += 1
                self.column = 1
            else:
                # Incrémente simplement le compteur de colonne
                self.column += 1
            
            # Obtenir le prochain état depuis l'automate basé sur l'état courant et le caractère
            next_state = self.automate.get_next_state(self.current_state, char)
            
            # Affichage détaillé du processus de transition (pour le débogage)
            print(f"Caractère: '{char}' | État: {self.current_state.name} -> {next_state.name} | Buffer: '{self.buffer}'")
            
            # Gestion des changements d'état - logique de décision
            if self.current_state == State.START and next_state != State.START:
                # Début d'un nouveau token - sauvegarde de la position de départ
                self.start_line = self.line
                self.start_column = self.column - 1  # -1 car on a déjà avancé la colonne
                self.buffer = char  # Initialise le buffer avec le premier caractère
            elif next_state == self.current_state:
                # Continuer à accumuler dans le buffer - même état
                self.buffer += char
            elif self.automate.is_final_state(self.current_state) and next_state == State.START:
                # État final atteint, produire le token - reconnaissance complète
                token_type = self.automate.get_token_type(self.current_state, self.buffer)
                # Crée l'objet Token avec toutes les métadonnées
                token = Token(token_type, self.buffer, self.start_line, self.start_column)
                # Ajoute le token à la liste des tokens reconnus
                self.tokens.append(token)
                print(f"   TOKEN PRODUIT: {token}")
                
                # Réinitialiser pour le prochain token
                self.buffer = ""  # Vide le buffer
                self.current_state = State.START  # Retour à l'état initial
                continue  # Ne pas avancer i, retraiter le caractère courant avec le nouvel état
            
            # Cas spécial pour les commentaires entre accolades { ... }
            if self.current_state == State.COMMENT_BRACE:
                if char == '}':
                    # Fin du commentaire - retour à l'état initial
                    self.current_state = State.START
                # Avance dans le commentaire sans produire de token
                i += 1
                continue  # Passe au caractère suivant
            
            # Cas spécial pour les commentaires Pascal (* ... *)
            if self.current_state == State.COMMENT_PASCAL:
                if char == '*' and i + 1 < len(self.source) and self.source[i + 1] == ')':
                    # Fin du commentaire Pascal - retour à l'état initial
                    self.current_state = State.START
                    i += 2  # Avancer de 2 caractères (* et )) - consomme la fermeture
                    continue  # Passe après la séquence de fermeture
                # Continue dans le commentaire
                i += 1
                continue  # Passe au caractère suivant
            
            # Met à jour l'état courant pour la prochaine itération
            self.current_state = next_state
            # Avance à l'index suivant dans le code source
            i += 1
        
        # Gérer le dernier token si le buffer n'est pas vide à la fin du fichier
        if self.buffer and self.automate.is_final_state(self.current_state):
            # Reconnaissance du token final
            token_type = self.automate.get_token_type(self.current_state, self.buffer)
            token = Token(token_type, self.buffer, self.start_line, self.start_column)
            self.tokens.append(token)
            print(f"   DERNIER TOKEN: {token}")
        
        # Ajouter le token EOF (End Of File) pour marquer la fin du flux
        self.tokens.append(Token(TokenType.EOF, None, self.line, self.column))
        print(f"   TOKEN FINAL: {self.tokens[-1]}")
        
        # Retourne la liste complète des tokens reconnus
        return self.tokens

def demo_automate_lexer():
    """Démonstration du lexer avec automate - Fonction de test et présentation"""
    print(" DÉMONSTRATION DE L'AUTOMATE LEXICAL")
    print("*" * 60)
    
    # Code de test représentatif couvrant plusieurs cas
    test_code = """
    var x: integer;
    begin
        x := 42;
        if x > 10 then
            x := x - 1
    end.
    """
    
    # Affichage du code source pour référence
    print("Code source:")
    print(test_code)
    print("*" * 60)
    
    # Utiliser le lexer avec automate pour analyser le code
    lexer = AutomatedLexer(test_code)
    # Appelle la méthode de tokenisation avec automate
    tokens = lexer.tokenize_with_automate()
    
    # Affichage formaté de tous les tokens générés
    print("\n TOKENS GÉNÉRÉS PAR L'AUTOMATE:")
    print("*" * 40)
    # Parcourt tous les tokens avec numérotation (commençant à 1)
    for i, token in enumerate(tokens, 1):
        print(f"{i:3d}. {token}")

# Point d'entrée standard du script
if __name__ == "__main__":
    # Lance la démonstration quand le script est exécuté directement
    demo_automate_lexer()