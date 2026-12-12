import unittest

from generate import generate, make_chains


class GeneratorTests(unittest.TestCase):
    def test_pairs_preserve_repeated_transitions(self):
        words = "A b A b A c".split()
        self.assertEqual(make_chains(words, 2)[("A",)], ["b", "b", "c"])

    def test_triples_distinguish_contexts(self):
        words = "A b c D b e".split()
        chains = make_chains(words, 3)
        self.assertEqual(chains[("A", "b")], ["c"])
        self.assertEqual(chains[("D", "b")], ["e"])

    def test_unique_terminal_word(self):
        self.assertEqual(generate("Start middle end".split(), 7, 3, 1),
                         "Start middle end Start middle end Start")

    def test_chain_size_four(self):
        words = "Start a b c Start a b c Start a b c".split()
        self.assertEqual(generate(words, 8, 4, 1), "Start a b c Start a b c")

    def test_one_word(self):
        self.assertEqual(generate("Start middle end".split(), 1, 3, 1), "Start")

    def test_start_requires_uppercase(self):
        with self.assertRaises(ValueError):
            generate("first middle last".split(), 4)

    def test_chain_size_must_be_at_least_two(self):
        with self.assertRaises(ValueError):
            generate("Start middle end".split(), 4, 1)

    def test_same_seed(self):
        words = "A b A c D b c".split()
        self.assertEqual(generate(words, 20, seed=7), generate(words, 20, seed=7))


if __name__ == "__main__":
    unittest.main()
