"""Regression tests for the Quiet Council scripts. Run: python3 -m unittest discover -s tests"""
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))

import domain  # noqa: E402
import kg_write  # noqa: E402
import normalise  # noqa: E402
import temporal  # noqa: E402


class DisputedClaims(unittest.TestCase):
    def test_first_dispute_under_a_topic_keeps_its_body(self):
        d = pathlib.Path(tempfile.mkdtemp())
        kg_write.write_disputed_claim(
            {"id": "D1", "claim_a": {"text": "alpha"}, "claim_b": {"text": "beta"}}, "topic", d, [])
        text = (d / "disputed-claims.md").read_text()
        self.assertIn("## topic", text)
        self.assertIn("alpha", text)
        self.assertIn("beta", text)

    def test_second_dispute_does_not_repeat_the_heading(self):
        d = pathlib.Path(tempfile.mkdtemp())
        for i in ("D1", "D2"):
            kg_write.write_disputed_claim({"id": i, "claim_a": {}, "claim_b": {}}, "topic", d, [])
        text = (d / "disputed-claims.md").read_text()
        self.assertEqual(text.count("## topic"), 1)
        self.assertIn("D2", text)


class Temporal(unittest.TestCase):
    def test_unknown_date_is_penalised_in_the_registry(self):
        r = temporal.apply_temporal_to_registry([{"url": "https://example.com/x"}], "GENERAL")
        self.assertAlmostEqual(r[0]["temporal_penalty"], 0.15)

    def test_unknown_date_fact_is_flagged_stale(self):
        out = temporal.check_confirmed_facts_staleness([{"claim": "x"}], "GENERAL", stale_threshold_pct=10)
        self.assertEqual(len(out), 1)

    def test_old_fast_source_is_penalised(self):
        adj, _ = temporal.apply_temporal_penalty(1.0, "2020-01-01", "FAST", "2026-01-01")
        self.assertLess(adj, 0.6)

    def test_penalty_has_a_floor(self):
        adj, _ = temporal.apply_temporal_penalty(1.0, "1990-01-01", "BREAKING", "2026-01-01")
        self.assertAlmostEqual(adj, 0.40)

    def test_url_date_and_arxiv(self):
        self.assertEqual(temporal.extract_source_date("https://x.com/2024/03/15/story"), "2024-03-15")
        self.assertEqual(temporal.extract_source_date("https://arxiv.org/abs/2412.01234"), "2024-12-01")
        self.assertIsNone(temporal.extract_source_date("https://x.com/about"))


class Domain(unittest.TestCase):
    def test_substrings_inside_words_do_not_count(self):
        self.assertEqual(domain.classify_domain("maintain certain said")["domain_class"], "GENERAL")
        self.assertEqual(domain.classify_domain("lawn mowing")["domain_class"], "GENERAL")

    def test_acronyms_match_as_words(self):
        self.assertEqual(domain.classify_domain("GDPR compliance and ICO enforcement")["domain_class"],
                         "LEGAL_REGULATORY")

    def test_multi_word_phrase_matches(self):
        self.assertEqual(domain.classify_domain("machine learning inference on a GPU")["domain_class"],
                         "TECHNOLOGY_AI")

    def test_merge_clamps_weights(self):
        merged = domain._merge_domain_configs("LEGAL_REGULATORY", "TECHNOLOGY_AI")
        for w in merged["researcher_weights"].values():
            self.assertTrue(0.5 <= w <= 2.0)

    def test_classify_does_not_hand_out_shared_state(self):
        a = domain.classify_domain("GDPR compliance and ICO enforcement")
        a["researcher_weights"]["The Lawyer"] = 99
        b = domain.classify_domain("GDPR compliance and ICO enforcement")
        self.assertNotEqual(b["researcher_weights"]["The Lawyer"], 99)


class Normalise(unittest.TestCase):
    def test_tier_uses_the_host_not_the_whole_url(self):
        self.assertEqual(normalise.classify_tier("https://www.wix.com/a"), "TIER_3")
        self.assertEqual(normalise.classify_tier("https://notnature.com/x"), "TIER_3")
        self.assertEqual(normalise.classify_tier("https://example.edu.fake.com/"), "TIER_3")
        self.assertEqual(normalise.classify_tier("https://evil.com/?u=nature.com"), "TIER_3")

    def test_real_hosts_and_subdomains_keep_their_tier(self):
        self.assertEqual(normalise.classify_tier("https://www.nature.com/articles/x"), "TIER_1")
        self.assertEqual(normalise.classify_tier("https://ox.ac.uk/p"), "TIER_1")
        self.assertEqual(normalise.classify_tier("https://news.bbc.co.uk/n"), "TIER_2")
        self.assertEqual(normalise.classify_tier("https://old.reddit.com/r/x"), "TIER_4")
        self.assertEqual(normalise.classify_tier("https://x.com/u/status/1"), "TIER_4")

    def test_tracking_params_go_but_real_ones_stay(self):
        clean = normalise.strip_tracking_params("https://e.com/A?utm_source=a&fbclid=1&source=abc&reference=9&id=5")
        self.assertIn("id=5", clean)
        self.assertIn("reference=9", clean)
        self.assertNotIn("utm_", clean)
        self.assertNotIn("fbclid", clean)

    def test_path_case_is_preserved_but_host_is_lowered(self):
        self.assertEqual(normalise.strip_tracking_params("https://EXAMPLE.com/CaseSensitive"),
                         "https://example.com/CaseSensitive")

    def test_dedupe_and_convergence(self):
        outs = [{"researcher": r, "citation_map": {"[SOURCE_1]": "https://a.com/p?utm_x=1"}}
                for r in ("A", "B", "C")]
        res = normalise.normalise_citations(outs)
        self.assertEqual(res["summary"]["total"], 1)
        self.assertEqual(res["convergent_sources"], [1])

    def test_remap_does_not_clobber_ten_with_one(self):
        out = normalise.remap_content("[SOURCE_1] and [SOURCE_10]",
                                      {"[SOURCE_1]": "[SOURCE_7]", "[SOURCE_10]": "[SOURCE_2]"})
        self.assertEqual(out, "[SOURCE_7] and [SOURCE_2]")


import kg_read  # noqa: E402
import session  # noqa: E402


class KnowledgeGraphReadBack(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp())
        kg_write.write_confirmed_fact(
            {"id": "FACT-001", "claim": "Tea is hot", "confirmed_by": ["The Scientist", "The Historian"],
             "sessions": ["session-2026-01-01-001"], "confidence": "HIGH", "notes": "n1"},
            "tea-temperature", self.d, [])
        kg_write.write_confirmed_fact(
            {"id": "FACT-002", "claim": "Coffee is bitter", "confirmed_by": ["The Scientist"],
             "sessions": ["session-2026-01-01-001"]}, "coffee", self.d, [])

    def test_facts_round_trip(self):
        facts = kg_read.load_confirmed_facts(self.d / "confirmed-facts.md")
        self.assertEqual([f["id"] for f in facts], ["FACT-001", "FACT-002"])
        self.assertEqual(facts[0]["claim"], "Tea is hot")
        self.assertEqual(facts[0]["confirmed_by"], ["The Scientist", "The Historian"])
        self.assertEqual(facts[0]["topic"], "tea-temperature")
        self.assertEqual(facts[0]["notes"], "n1")

    def test_facts_carry_an_established_date(self):
        facts = kg_read.load_confirmed_facts(self.d / "confirmed-facts.md")
        self.assertRegex(facts[0]["established"], r"^\d{4}-\d{2}-\d{2}$")

    def test_missing_file_is_empty_not_an_error(self):
        self.assertEqual(kg_read.load_confirmed_facts(self.d / "nope.md"), [])

    def test_relevance_filters_by_topic_words(self):
        facts = kg_read.load_confirmed_facts(self.d / "confirmed-facts.md")
        hits = kg_read.relevant(facts, "How hot should tea be")
        self.assertEqual([f["id"] for f in hits], ["FACT-001"])

    def test_staleness_runs_on_loaded_facts(self):
        facts = kg_read.load_confirmed_facts(self.d / "confirmed-facts.md")
        facts[0]["established"] = "2015-01-01"
        stale = temporal.check_confirmed_facts_staleness(facts, "TECHNOLOGY_AI")
        self.assertEqual([f["id"] for f in stale], ["FACT-001"])

    def test_next_fact_id_continues_the_sequence(self):
        self.assertEqual(kg_read.next_fact_id(self.d / "confirmed-facts.md"), "FACT-003")
        self.assertEqual(kg_read.next_fact_id(self.d / "nope.md"), "FACT-001")


class Session(unittest.TestCase):
    def test_model_names_have_one_source(self):
        try:
            import aiohttp  # noqa: F401
        except ImportError:
            self.skipTest('aiohttp not installed')
        import dispatch
        self.assertEqual(dispatch.MODEL_MAP, session.MODEL_MAP)

    def test_ack_flag_is_accepted_by_the_cli(self):
        self.assertTrue(session.build_parser().parse_args(["--topic", "t", "--ack"]).ack)

    def test_model_env_override(self):
        import os
        os.environ["QC_MODEL_SONAR_PRO"] = "custom-pro"
        try:
            self.assertEqual(session.resolve_model("sonar-pro"), "custom-pro")
        finally:
            del os.environ["QC_MODEL_SONAR_PRO"]
        self.assertEqual(session.resolve_model("sonar-pro"), "sonar-pro")

    def test_cost_estimate_flags_itself_as_unverified(self):
        self.assertIn("verify", session.estimate_session_cost("standard")["note"].lower())


class Pipeline(unittest.TestCase):
    """Whole run with the network stubbed out."""

    def test_full_run_with_stubbed_dispatch(self):
        try:
            import aiohttp  # noqa: F401
        except ImportError:
            self.skipTest("aiohttp not installed")
        import os
        import shutil
        import run_council
        from session import ResearcherOutput

        root = pathlib.Path(tempfile.mkdtemp())
        shutil.copytree(pathlib.Path(__file__).resolve().parent.parent / "wiki", root / "wiki")
        (root / "knowledge-graph").mkdir()

        def fake(payloads, key):
            return [ResearcherOutput(researcher=n, lens="", status="UNAVAILABLE" if n == "The Futurist" else "OK",
                                     content="See [SOURCE_1] for Tea Council data.",
                                     citation_map={"[SOURCE_1]": "https://www.nature.com/a?utm_source=x"},
                                     citations=["https://www.nature.com/a"], tokens_used=10)
                    for n, _ in payloads]

        os.environ["PERPLEXITY_API_KEY"] = "test"
        original = run_council.run_dispatch
        run_council.run_dispatch = fake
        try:
            out = run_council.run("How hot should tea be", kg_dir=root / "knowledge-graph",
                                  wiki_dir=root / "wiki", output_dir=root / "out")
        finally:
            run_council.run_dispatch = original
            del os.environ["PERPLEXITY_API_KEY"]
        self.assertEqual(out["unavailable"], ["The Futurist"])
        self.assertTrue(pathlib.Path(out["output_file"]).exists())
        self.assertEqual(out["kg_write_failures"], [])
        self.assertTrue(out["wiki_page"])
        self.assertIn("session-", (root / "knowledge-graph" / "session-log.md").read_text())


if __name__ == "__main__":
    unittest.main()
