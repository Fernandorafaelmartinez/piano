grammar Bazilio;
// Programa principal
programa
    : MAIN LLAVE_ABRE elemento* LLAVE_CIERRA EOF
    ;
// Elementos musicales
elemento
    : NOTA
    | SILENCIO
    | CANAL ENTERO
    | CLAVE TEXTO
    | INSTRUMENTO (TEXTO | ENTERO)
    | TEMPO ENTERO
    ;
// Palabras reservadas
MAIN        : 'Main';
CANAL       : 'canal';
CLAVE       : 'clave';
INSTRUMENTO : 'instrumento';
TEMPO       : 'tempo';
SILENCIO    : 'silencio' | 'R';
// Simbolos
LLAVE_ABRE  : '{' | '|:';
LLAVE_CIERRA: '}' | ':|';
// Notas musicales
NOTA
    : [A-G] [#b]? [0-8]?
    ;
// Numeros enteros
ENTERO
    : [0-9]+
    ;
// Cadenas de texto
TEXTO
    : '"' ~["\r\n]* '"'
    ;
// Comentarios
COMENTARIO
    : '###' .*? '###' -> skip
    ;
// Ignorar espacios y saltos de linea
WS
    : [ \t\r\n]+ -> skip
    ;
