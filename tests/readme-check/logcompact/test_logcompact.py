import unittest

from logcompact import compact, expand

LINE = "10.0.0.1\t/a\tagent\t200\t512"


class TestCompact(unittest.TestCase):
    def test_round_trip(self): self.assertEqual(expand(compact([LINE, LINE])), [LINE, LINE])
    def test_empty(self): self.assertEqual(expand(compact([])), [])
    def test_newline(self): self.assertEqual(expand(compact([LINE + "\n"])), [LINE])
    def test_repeats_are_cheap(self): self.assertLess(len(compact([LINE] * 100)), 20 * 100 + 60)


if __name__ == "__main__":
    unittest.main()
