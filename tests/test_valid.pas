var                    { Déclaration de la section des variables }
    x: integer,        { Déclaration d'une variable x de type entier }
    y: integer,        { Déclaration d'une variable y de type entier }
    result: integer;   { Déclaration d'une variable result de type entier }
begin                  { Début du bloc d'exécution principal }
    x := 10;           { Affectation de la valeur 10 à la variable x }
    y := 20;           { Affectation de la valeur 20 à la variable y }
    result := x + y * 2; { Calcul : result = 10 + (20 × 2) = 10 + 40 = 50 }
    
    if result > 30 then  { Condition : si result est supérieur à 30 }
        result := result - 10  { Alors on soustrait 10 à result }
    else                 { Sinon }
        result := result + 5;  { On ajoute 5 à result }
    
    while x < 15 do     { Boucle tant que x est inférieur à 15 }
    begin               { Début du bloc de la boucle while }
        x := x + 1;     { Incrémente x de 1 à chaque itération }
        y := y - 1      { Décrémente y de 1 à chaque itération }
    end                 { Fin du bloc de la boucle while }
end.                    { Fin du programme }