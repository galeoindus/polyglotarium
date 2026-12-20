import json
import tempfile
import unittest
from pathlib import Path

from polyglot.knowledge import ConceptGraph, LanguagePackRegistry, TranslationPlanner


ROOT = Path(__file__).resolve().parents[1]


class RegistryTests(unittest.TestCase):
    def test_lists_curated_partial_and_scaffold_separately(self):
        records = {row.code: row for row in LanguagePackRegistry().list()}
        self.assertEqual(records['hi'].status, 'curated')
        self.assertEqual(records['en'].status, 'partial')
        self.assertEqual(records['mr'].status, 'scaffold')

    def test_hindi_profile_has_grammar_and_script_coverage(self):
        registry = LanguagePackRegistry()
        profile = registry.load('hi').profile
        self.assertEqual(profile['typology']['word_order'], 'SOV (canonical declarative clauses)')
        self.assertIn('ergative', profile['grammar_categories']['case']['values'])
        self.assertGreater(profile['coverage']['script']['inventory_items'], 0)

    def test_all_new_profiles_validate_structurally(self):
        registry = LanguagePackRegistry()
        for code in ('en', 'hi', 'mr'):
            self.assertEqual(registry.validate(code), [], code)


class ConceptGraphTests(unittest.TestCase):
    def setUp(self):
        self.graph = ConceptGraph.from_json(ROOT / 'data' / 'concept-bridge.seed.json')

    def test_shared_concept_aligns_english_hindi_and_marathi(self):
        hi = self.graph.translate_term('en', 'hi', 'water')
        mr = self.graph.translate_term('en', 'mr', 'water')
        self.assertEqual(hi[0]['target']['lemma'], 'पानी')
        self.assertEqual(mr[0]['target']['lemma'], 'पाणी')

    def test_polysemy_is_not_flattened_to_one_word(self):
        self.graph.add({'concept_id':'polyglot:test:bank-finance','language':'en','lemma':'bank','pos':'noun','confidence':0.98})
        self.graph.add({'concept_id':'polyglot:test:bank-river','language':'en','lemma':'bank','pos':'noun','confidence':0.98})
        self.graph.add({'concept_id':'polyglot:test:bank-finance','language':'hi','lemma':'बैंक','pos':'noun','confidence':0.95})
        self.graph.add({'concept_id':'polyglot:test:bank-river','language':'hi','lemma':'किनारा','pos':'noun','confidence':0.92})
        result = self.graph.translate_term('en','hi','bank')
        self.assertEqual({x['target']['lemma'] for x in result}, {'बैंक','किनारा'})


class PlannerTests(unittest.TestCase):
    def test_prefers_direct_adapter(self):
        planner = TranslationPlanner([{'id':'native-rule-engine','languages':['en','hi','fr'],'priority':10}])
        result = planner.plan('en','hi')
        self.assertEqual(result.status, 'ready')
        self.assertEqual(result.route, ('en','hi'))

    def test_only_uses_explicitly_registered_pivot_hops(self):
        planner = TranslationPlanner([{'id':'en-fr','pairs':[['en','fr']]},{'id':'fr-mr','pairs':[['fr','mr']]}])
        result = planner.plan('en','mr')
        self.assertEqual(result.status, 'ready_via_pivot')
        self.assertEqual(result.route, ('en','fr','mr'))
        self.assertTrue(result.needs_review)

    def test_does_not_invent_a_pivot(self):
        planner = TranslationPlanner([{'id':'en-hi','pairs':[['en','hi']]}])
        result = planner.plan('en','mr')
        self.assertEqual(result.status, 'unsupported')


if __name__ == '__main__':
    unittest.main()
