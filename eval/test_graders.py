import unittest

from eval.graders import extract_final, grade


class GraderTests(unittest.TestCase):
    def test_letter_with_latex_and_markdown(self):
        self.assertTrue(grade("letter", ["H"], "...\n\nAnswer: \\( \\text{H} \\)"))
        self.assertTrue(grade("letter", ["I"], "so \\( \\boxed{I} \\)"))
        self.assertTrue(grade("letter", ["G"], "Answer: G. False, True"))
        self.assertTrue(grade("letter", ["B"], "**Answer: (B)**"))
        self.assertTrue(grade("letter", ["F"], "F"))
        self.assertFalse(grade("letter", ["B"], "Answer: A"))
        self.assertFalse(grade("letter", ["B"], "Thus, the number of paths is"))

    def test_numeric_is_not_one_percent_loose(self):
        self.assertFalse(grade("numeric", ["4976"], "**Answer: 4986**"))
        self.assertTrue(grade("numeric", ["4976"], "Answer: 4,976"))
        self.assertTrue(grade("numeric", ["7"], "Answer: $7.00"))
        self.assertTrue(grade("numeric", ["33.33"], "Answer: 33.333"))

    def test_numeric_reads_boxed_when_last_line_is_latex(self):
        self.assertTrue(grade("numeric", ["111707"], "x\n\\[\n\\boxed{111707}\n\\]"))

    def test_extract_final(self):
        self.assertEqual(extract_final("work\n\\[\n\\boxed{111707}\n\\]"), "111707")
        self.assertEqual(extract_final("blah\nAnswer: Tonto"), "Tonto")


if __name__ == "__main__":
    unittest.main()
