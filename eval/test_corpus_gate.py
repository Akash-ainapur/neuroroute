import unittest

from neuroroute import config
from neuroroute.brain import estimator
from neuroroute.contracts import Query


class CorpusGateTests(unittest.TestCase):
    def test_according_to_without_corpus_match_is_not_retrieval(self):
        r = estimator.estimate(Query("what is the meaning of life ? according to jiddu krishnamurthi"), 0.12)
        self.assertFalse(r.flags.needs_retrieval)
        self.assertNotIn(r.contract, {"document", "document_math"})

    def test_corpus_match_turns_retrieval_on_without_keywords(self):
        r = estimator.estimate(Query("What was Alphabet's capex guidance?"), 0.53)
        self.assertTrue(r.flags.needs_retrieval)
        self.assertEqual(r.contract, "document")

    def test_threshold_is_between_measured_groups(self):
        self.assertTrue(0.25 < config.RETRIEVAL_MIN_SIM < 0.53)

    def test_falls_back_to_keywords_when_similarity_unknown(self):
        self.assertTrue(estimator.estimate(Query("According to the filing, what was revenue?")).flags.needs_retrieval)


if __name__ == "__main__":
    unittest.main()
