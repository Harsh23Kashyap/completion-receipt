"""Load the pinned upstream checker and instantiate a conjunction on native codata."""
from pathlib import Path


def make_checker():
 from core.rewrite import rewrite
 from core.grammar import TreeGrammar,Union,EmptySet,as_tree
 from core.lexing.token import Token
 from core.lark.from_lark import parse_attribute_grammar
 from llm.realizability import RealizabilityChecker
 from demo.abstract_syntax import Num,Add
 root=Path(__file__).resolve().parent/'author-code'
 namespace={'Num':Num,'Add':Add}
 exec((root/'demo/pruner.py').read_text(),namespace)
 @rewrite
 def all_odd(t:TreeGrammar)->TreeGrammar:
  match t:
   case Union(children):return Union.of(all_odd(child) for child in children)
   case Num(arg):
    token=as_tree(arg)
    if isinstance(token,Token) and token.is_complete and int(token.prefix)%2==0:return EmptySet()
    return t
   case Add(left,right):return Add(all_odd(left),all_odd(right))
   case _:return EmptySet()
 lexer,parser=parse_attribute_grammar([Num,Add],(root/'demo/grammar.lark').read_text(),'start').build_parser()
 return RealizabilityChecker(lambda space:namespace['even_sum'](all_odd(space)),parser,lexer)
