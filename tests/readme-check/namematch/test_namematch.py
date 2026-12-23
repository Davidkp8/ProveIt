import unittest

from namematch import normalise, similarity


class TestNames(unittest.TestCase):
    def test_lower(self): self.assertEqual(normalise("Sable"), "sable")
    def test_suffix_ltd(self): self.assertEqual(normalise("Sable Ltd"), "sable")
    def test_suffix_gmbh(self): self.assertEqual(normalise("Sable GmbH"), "sable")
    def test_suffix_sl(self): self.assertEqual(normalise("Sable SL"), "sable")
    def test_punctuation(self): self.assertEqual(normalise("Sable, Inc."), "sable")
    def test_spaces(self): self.assertEqual(normalise("  Sable   Foods "), "sable foods")
    def test_same(self): self.assertEqual(similarity("Sable Ltd", "SABLE"), 1)
    def test_different(self): self.assertLess(similarity("Sable", "Granite"), 0.5)
    def test_typo(self): self.assertGreater(similarity("Bluefin Foods", "Blufin Foods"), 0.9)


if __name__ == "__main__":
    unittest.main()
