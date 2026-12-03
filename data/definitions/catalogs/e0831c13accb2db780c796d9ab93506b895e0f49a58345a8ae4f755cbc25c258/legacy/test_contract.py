"""Retained hand witness: direct environment/store oracle, never generated execution."""
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "legacy_author.py"
specification = importlib.util.spec_from_file_location("legacy_author", path)
author = importlib.util.module_from_spec(specification)
specification.loader.exec_module(author)

# let x=1 in let f=(lambda y. x) in (x:=9; f(0))
witness = author.bind(0, author.integer(1), author.bind(1,
    author.function(2, author.variable(0)),
    author.sequence(author.set_binding(0, author.integer(9)),
                    author.call(author.variable(1), author.integer(0)))))
assert author.oracle(author.encode(witness, 40)) == "OK I 9 F 29 T 0 H 0"
print("captured mutable lexical binding: PASS")
