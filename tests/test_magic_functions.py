"""Check special function notes without running the GUI."""
import ast
import unittest
from unittest.mock import Mock, call

from src.analysers.analysis_utils import add_parents
from src.analysers.function_analyser import FunctionAnalyser
from src.config.config import MSG, NOTE


class MagicFunctionTests(unittest.TestCase):
    def test_special_names(self):
        tree = ast.parse("""class Example:
    def __init__(self): pass
    async def __aenter__(self): pass
    def __private(self): pass
    def normal__(self): pass
    def ____(self): pass
def __getattr__(name): pass
""")
        add_parents(tree)
        model = Mock()
        FunctionAnalyser(model).visit(tree)
        notes = [c for c in model.add_msg.call_args_list if c.args[0] == "AR9"]
        self.assertEqual(notes, [
            call("AR9", "__init__", lineno=2),
            call("AR9", "__aenter__", lineno=3),
            call("AR9", "__getattr__", lineno=7),
        ])

    def test_note_in_both_languages(self):
        for language in ("ENG", "FIN"):
            message, severity = MSG[language]["AR9"]
            self.assertEqual(severity, NOTE)
            self.assertIn("__init__", message.format("__init__"))
