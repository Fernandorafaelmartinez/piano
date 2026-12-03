# Generated from Bazilio.g4 by ANTLR 4.13.2
# encoding: utf-8
from antlr4 import *
from io import StringIO
import sys
if sys.version_info[1] > 5:
	from typing import TextIO
else:
	from typing.io import TextIO

def serializedATN():
    return [
        4,1,13,28,2,0,7,0,2,1,7,1,1,0,1,0,1,0,5,0,8,8,0,10,0,12,0,11,9,0,
        1,0,1,0,1,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,3,1,26,8,1,1,
        1,0,0,2,0,2,0,1,1,0,10,11,31,0,4,1,0,0,0,2,25,1,0,0,0,4,5,5,1,0,
        0,5,9,5,7,0,0,6,8,3,2,1,0,7,6,1,0,0,0,8,11,1,0,0,0,9,7,1,0,0,0,9,
        10,1,0,0,0,10,12,1,0,0,0,11,9,1,0,0,0,12,13,5,8,0,0,13,14,5,0,0,
        1,14,1,1,0,0,0,15,26,5,9,0,0,16,26,5,6,0,0,17,18,5,2,0,0,18,26,5,
        10,0,0,19,20,5,3,0,0,20,26,5,11,0,0,21,22,5,4,0,0,22,26,7,0,0,0,
        23,24,5,5,0,0,24,26,5,10,0,0,25,15,1,0,0,0,25,16,1,0,0,0,25,17,1,
        0,0,0,25,19,1,0,0,0,25,21,1,0,0,0,25,23,1,0,0,0,26,3,1,0,0,0,2,9,
        25
    ]

class BazilioParser ( Parser ):

    grammarFileName = "Bazilio.g4"

    atn = ATNDeserializer().deserialize(serializedATN())

    decisionsToDFA = [ DFA(ds, i) for i, ds in enumerate(atn.decisionToState) ]

    sharedContextCache = PredictionContextCache()

    literalNames = [ "<INVALID>", "'Main'", "'canal'", "'clave'", "'instrumento'", 
                     "'tempo'" ]

    symbolicNames = [ "<INVALID>", "MAIN", "CANAL", "CLAVE", "INSTRUMENTO", 
                      "TEMPO", "SILENCIO", "LLAVE_ABRE", "LLAVE_CIERRA", 
                      "NOTA", "ENTERO", "TEXTO", "COMENTARIO", "WS" ]

    RULE_programa = 0
    RULE_elemento = 1

    ruleNames =  [ "programa", "elemento" ]

    EOF = Token.EOF
    MAIN=1
    CANAL=2
    CLAVE=3
    INSTRUMENTO=4
    TEMPO=5
    SILENCIO=6
    LLAVE_ABRE=7
    LLAVE_CIERRA=8
    NOTA=9
    ENTERO=10
    TEXTO=11
    COMENTARIO=12
    WS=13

    def __init__(self, input:TokenStream, output:TextIO = sys.stdout):
        super().__init__(input, output)
        self.checkVersion("4.13.2")
        self._interp = ParserATNSimulator(self, self.atn, self.decisionsToDFA, self.sharedContextCache)
        self._predicates = None




    class ProgramaContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def MAIN(self):
            return self.getToken(BazilioParser.MAIN, 0)

        def LLAVE_ABRE(self):
            return self.getToken(BazilioParser.LLAVE_ABRE, 0)

        def LLAVE_CIERRA(self):
            return self.getToken(BazilioParser.LLAVE_CIERRA, 0)

        def EOF(self):
            return self.getToken(BazilioParser.EOF, 0)

        def elemento(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(BazilioParser.ElementoContext)
            else:
                return self.getTypedRuleContext(BazilioParser.ElementoContext,i)


        def getRuleIndex(self):
            return BazilioParser.RULE_programa

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterPrograma" ):
                listener.enterPrograma(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitPrograma" ):
                listener.exitPrograma(self)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitPrograma" ):
                return visitor.visitPrograma(self)
            else:
                return visitor.visitChildren(self)




    def programa(self):

        localctx = BazilioParser.ProgramaContext(self, self._ctx, self.state)
        self.enterRule(localctx, 0, self.RULE_programa)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 4
            self.match(BazilioParser.MAIN)
            self.state = 5
            self.match(BazilioParser.LLAVE_ABRE)
            self.state = 9
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while (((_la) & ~0x3f) == 0 and ((1 << _la) & 636) != 0):
                self.state = 6
                self.elemento()
                self.state = 11
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 12
            self.match(BazilioParser.LLAVE_CIERRA)
            self.state = 13
            self.match(BazilioParser.EOF)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ElementoContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def NOTA(self):
            return self.getToken(BazilioParser.NOTA, 0)

        def SILENCIO(self):
            return self.getToken(BazilioParser.SILENCIO, 0)

        def CANAL(self):
            return self.getToken(BazilioParser.CANAL, 0)

        def ENTERO(self):
            return self.getToken(BazilioParser.ENTERO, 0)

        def CLAVE(self):
            return self.getToken(BazilioParser.CLAVE, 0)

        def TEXTO(self):
            return self.getToken(BazilioParser.TEXTO, 0)

        def INSTRUMENTO(self):
            return self.getToken(BazilioParser.INSTRUMENTO, 0)

        def TEMPO(self):
            return self.getToken(BazilioParser.TEMPO, 0)

        def getRuleIndex(self):
            return BazilioParser.RULE_elemento

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterElemento" ):
                listener.enterElemento(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitElemento" ):
                listener.exitElemento(self)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitElemento" ):
                return visitor.visitElemento(self)
            else:
                return visitor.visitChildren(self)




    def elemento(self):

        localctx = BazilioParser.ElementoContext(self, self._ctx, self.state)
        self.enterRule(localctx, 2, self.RULE_elemento)
        self._la = 0 # Token type
        try:
            self.state = 25
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [9]:
                self.enterOuterAlt(localctx, 1)
                self.state = 15
                self.match(BazilioParser.NOTA)
                pass
            elif token in [6]:
                self.enterOuterAlt(localctx, 2)
                self.state = 16
                self.match(BazilioParser.SILENCIO)
                pass
            elif token in [2]:
                self.enterOuterAlt(localctx, 3)
                self.state = 17
                self.match(BazilioParser.CANAL)
                self.state = 18
                self.match(BazilioParser.ENTERO)
                pass
            elif token in [3]:
                self.enterOuterAlt(localctx, 4)
                self.state = 19
                self.match(BazilioParser.CLAVE)
                self.state = 20
                self.match(BazilioParser.TEXTO)
                pass
            elif token in [4]:
                self.enterOuterAlt(localctx, 5)
                self.state = 21
                self.match(BazilioParser.INSTRUMENTO)
                self.state = 22
                _la = self._input.LA(1)
                if not(_la==10 or _la==11):
                    self._errHandler.recoverInline(self)
                else:
                    self._errHandler.reportMatch(self)
                    self.consume()
                pass
            elif token in [5]:
                self.enterOuterAlt(localctx, 6)
                self.state = 23
                self.match(BazilioParser.TEMPO)
                self.state = 24
                self.match(BazilioParser.ENTERO)
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx





