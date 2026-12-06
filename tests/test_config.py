import subprocess
import sys
import tomllib
import unittest
from pathlib import Path

from src.config import translate

ROOT = Path(__file__).resolve().parents[1]


class ConfigTests(unittest.TestCase):
    def check(self, source, expected):
        self.assertEqual(tomllib.loads(translate(source)), expected)

    def test_numbers_comments_arrays(self):
        self.check("* начало\nlet a={01,* внутри массива\n{}, {2,3}};",
                   {"a": [1, [], [2, 3]]})

    def test_nested_expressions(self):
        self.check("let x=2; let y=.[+ .[min x 9]. .[abs 4].].;",
                   {"x": 2, "y": 6})

    def test_array_reference(self):
        self.check("let a={7}; let b={.[a].};", {"a": [7], "b": [[7]]})

    def test_empty(self):
        self.check("* Только комментарий", {})

    def test_invalid_syntax(self):
        for source in ["let x=-1;", "let X=1;", "let a1=2;", "let a=1",
                       "let a={1,};", "let a={1 2};", "let a=.[+ 1].;",
                       "let a=.[abs 2];", "let a=.[min 1 2 3].;",
                       "letfoo=1;", "let a=1; xyz"]:
            with self.subTest(source=source), self.assertRaisesRegex(
                    ValueError, "строка"):
                translate(source)

    def test_invalid_values(self):
        for source in ["let x=.[+ y 1].;", "let x=0; let x=1;",
                       "let x=.[abs {1}].;", "let x=.[+ {1} {2}].;"]:
            with self.subTest(source=source), self.assertRaises(ValueError):
                translate(source)

    def test_examples_from_cli(self):
        expected = {
            "greenhouse": {"cycle": 12, "reserve": 5, "duration": 17,
                           "schedule": [[6, 18], [7, 19]]},
            "audio": {"buffer": 256, "stereo": 512,
                      "blocks": [[128, 256], [384, 512]]},
        }
        for name, result in expected.items():
            path = ROOT / "examples" / f"{name}.conf"
            with self.subTest(name=name):
                output = subprocess.check_output(
                    [sys.executable, ROOT / "src/config.py", "-i", path])
                self.assertEqual(tomllib.loads(output.decode()), result)
