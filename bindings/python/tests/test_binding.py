from unittest import TestCase

import tree_sitter, tree_sitter_agda


class TestLanguage(TestCase):
    def test_can_load_grammar(self):
        try:
            tree_sitter.Language(tree_sitter_agda.language())
        except Exception:
            self.fail("Error loading Agda grammar")

    def test_dedent_before_sibling(self):
        parser = tree_sitter.Parser(tree_sitter.Language(tree_sitter_agda.language()))
        blocks = {
            "private": "private\n    inside : Nat\n    inside = zero",
            "module": "module Inner where\n    inside : Nat\n    inside = zero",
            "record": "record R : Set where\n    field\n      inside : Nat",
        }
        for kind, body in blocks.items():
            for gap in ("", "\n", "\n    -- comment", "\n    {- comment -}"):
                with self.subTest(kind=kind, gap=gap):
                    prefix = (
                        "module Test where\n"
                        "open import Agda.Builtin.Nat\n"
                        "module Outer where\n"
                        f"  {body}{gap}"
                    ).encode()
                    source = prefix + b"\n  sibling : Nat\n  sibling = zero\n"
                    root = parser.parse(source).root_node
                    self.assertFalse(root.has_error)
                    outer = root.named_children[-1]
                    self.assertEqual(outer.type, "module")
                    _, block, signature, definition = outer.named_children
                    self.assertEqual(block.type, kind)
                    self.assertEqual(block.end_byte, len(prefix.rstrip()))
                    self.assertEqual(signature.text, b"sibling : Nat")
                    self.assertEqual(definition.text, b"sibling = zero")
