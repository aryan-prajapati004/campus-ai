import unittest

import rag


class NormalizeAnswerTests(unittest.TestCase):
    def test_citation_only_becomes_not_found(self) -> None:
        self.assertEqual(rag.normalize_answer("[Page 5]"), rag.NOT_FOUND)
        self.assertEqual(rag.normalize_answer("  [Page 5] [Page 7]  "), rag.NOT_FOUND)

    def test_first_sentence_refusal_becomes_not_found(self) -> None:
        cases = [
            "The hostel fee is not mentioned in the provided document. [Page 150]",
            "The average placement package is not provided in the document. [Page 7]",
            "[Page 72] The minimum attendance percentage is not explicitly stated in the provided document. [Page 67]",
            "That detail is not found in the excerpts.",
        ]
        for text in cases:
            with self.subTest(text=text):
                self.assertEqual(rag.normalize_answer(text), rag.NOT_FOUND)

    def test_fact_first_then_hedge_is_kept(self) -> None:
        text = (
            "The grade for 91-100 is AA/A+. [Page 21] "
            "The specific grade mapping is not explicitly mentioned on page 72."
        )
        self.assertEqual(rag.normalize_answer(text), text)

    def test_normal_answer_is_kept(self) -> None:
        text = "The total number of credits is 163. [Page 15]"
        self.assertEqual(rag.normalize_answer(text), text)

    def test_empty_answer_becomes_not_found(self) -> None:
        self.assertEqual(rag.normalize_answer("   "), rag.NOT_FOUND)


if __name__ == "__main__":
    unittest.main()
