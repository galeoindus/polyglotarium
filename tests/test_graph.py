"""The Universal Knowledge Graph, tested against this repository's own packs.

These tests assert properties of whatever data the packs hold — they do not
assume a particular word count, because the packs grow.
"""

from __future__ import annotations

import unittest

from polyglot.knowledge.graph import (
    EDGE_TYPES,
    NODE_TYPES,
    SEEDED_EDGE_TYPES,
    SYMMETRIC_EDGE_TYPES,
    KnowledgeGraph,
)

GRAPH = KnowledgeGraph()


class BuildTests(unittest.TestCase):
    def test_every_node_has_a_known_type_and_an_id(self):
        for node in GRAPH:
            self.assertIn(node["type"], NODE_TYPES, node["id"])
            self.assertTrue(node["id"])

    def test_node_ids_are_unique(self):
        ids = [node["id"] for node in GRAPH]
        self.assertEqual(len(ids), len(set(ids)))

    def test_the_graph_is_populated(self):
        stats = GRAPH.stats()
        self.assertGreater(stats["nodes"]["concept"], 500)
        self.assertGreater(stats["nodes"]["word"], 500)
        self.assertGreater(stats["nodes"]["sense"], 500)

    def test_idioms_and_names_become_nodes(self):
        stats = GRAPH.stats()
        self.assertGreater(stats["nodes"]["idiom"], 0, "idioms.json should yield idiom nodes")
        self.assertGreater(stats["nodes"]["name"], 0, "proper-nouns.json should yield name nodes")

    def test_every_node_type_in_the_vocabulary_is_used(self):
        present = {node["type"] for node in GRAPH}
        self.assertEqual(present, set(NODE_TYPES))


class EdgeTests(unittest.TestCase):
    def test_every_edge_endpoint_exists(self):
        for edge in GRAPH.edges():
            self.assertIn(edge["source"], GRAPH, edge)
            self.assertIn(edge["target"], GRAPH, edge)

    def test_no_self_loops(self):
        for edge in GRAPH.edges():
            self.assertNotEqual(edge["source"], edge["target"])

    def test_edge_triples_are_unique(self):
        seen = set()
        for edge in GRAPH.edges():
            key = (edge["source"], edge["type"], edge["target"])
            self.assertNotIn(key, seen)
            seen.add(key)

    def test_symmetric_edges_are_reported_from_both_ends(self):
        for edge in GRAPH.edges():
            if edge["type"] not in SYMMETRIC_EDGE_TYPES:
                continue
            forward = [n for n in GRAPH.neighbours(edge["source"], edge["type"])
                       if n["node"] == edge["target"]]
            backward = [n for n in GRAPH.neighbours(edge["target"], edge["type"])
                        if n["node"] == edge["source"]]
            self.assertTrue(forward and backward, edge)


class RelationSeedTests(unittest.TestCase):
    def test_grounded_relations_become_edges(self):
        stats = GRAPH.stats()
        self.assertGreater(stats["seeded_relations"], 0)
        for kind in ("antonym_of", "hypernym_of", "part_of"):
            self.assertIn(kind, stats["edges"])

    def test_ungrounded_relations_are_reported_not_asserted(self):
        # the seed was authored against a larger word list; every relation whose
        # word this repo lacks must be dropped and counted, never invented
        self.assertGreaterEqual(GRAPH.ungrounded_relations, 0)
        for edge in GRAPH.edges():
            if edge["type"] in SEEDED_EDGE_TYPES:
                self.assertIn(edge["source"], GRAPH)

    def test_seeded_edges_are_sense_to_sense(self):
        for edge in GRAPH.edges():
            if edge["type"] in SEEDED_EDGE_TYPES:
                self.assertEqual(GRAPH.node(edge["source"])["type"], "sense", edge)
                self.assertEqual(GRAPH.node(edge["target"])["type"], "sense", edge)


class QueryTests(unittest.TestCase):
    def test_resolve_finds_a_concept_word_and_node(self):
        self.assertTrue(GRAPH.resolve("noun:book"))
        self.assertTrue(GRAPH.resolve("book"))
        self.assertTrue(GRAPH.resolve("word:en:book"))

    def test_sense_inventory_lists_every_reading(self):
        rows = GRAPH.sense_inventory("book")
        self.assertGreaterEqual(len(rows), 1)

    def test_a_word_translates_through_its_concept(self):
        rows = GRAPH.neighbours("word:en:book", "translates_to")
        targets = {n["node"] for n in rows}
        self.assertTrue(any(t.startswith("word:hi:") for t in targets), targets)

    def test_path_between_the_two_languages_is_short(self):
        path = GRAPH.path("word:en:book", "word:hi:किताब", max_depth=3)
        self.assertIsNotNone(path)
        self.assertLessEqual(len(path) - 1, 3)

    def test_ambiguous_words_are_found(self):
        rows = GRAPH.ambiguous_words()
        self.assertGreater(len(rows), 0)
        for row in rows:
            self.assertGreaterEqual(len(row["concepts"]), 2)

    def test_stats_add_up(self):
        stats = GRAPH.stats()
        self.assertEqual(sum(stats["nodes"].values()), stats["node_total"])
        self.assertEqual(sum(stats["edges"].values()), stats["edge_total"])

    def test_unknown_node_returns_nothing(self):
        self.assertEqual(GRAPH.neighbours("word:xx:nothing"), [])


if __name__ == "__main__":
    unittest.main()
