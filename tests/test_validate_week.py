import copy, json, os, subprocess, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(ROOT, "tests/fixtures/week-valid.json")


def run(data):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(data, f)
    r = subprocess.run(["python3", os.path.join(ROOT, "tools/validate_week.py"), f.name],
                       capture_output=True, text=True)
    os.unlink(f.name)
    return r


class ValidateWeek(unittest.TestCase):
    def setUp(self):
        with open(FIX, encoding="utf-8") as f:
            self.ok = json.load(f)

    def test_valid(self):
        r = run(self.ok)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("OK", r.stdout)

    def test_bad_pillar(self):
        d = copy.deepcopy(self.ok); d["topics"][0]["pillar"] = "Not A Pillar"
        r = run(d); self.assertEqual(r.returncode, 1); self.assertIn("pillar", r.stdout)

    def test_too_few_topics(self):
        d = copy.deepcopy(self.ok); d["topics"] = d["topics"][:4]
        self.assertIn("5–7 topics", run(d).stdout)

    def test_non_https_link(self):
        d = copy.deepcopy(self.ok)
        d["topics"][0]["upToSpeed"]["references"]["docs"][0]["url"] = "http://x.test"
        self.assertIn("https", run(d).stdout)

    def test_guard_on_title(self):
        d = copy.deepcopy(self.ok); d["topics"][0]["title"] = "Leverage AI to transform your business"
        self.assertIn("BANNED WORDS", run(d).stdout)

    def test_duplicate_ids(self):
        d = copy.deepcopy(self.ok); d["topics"][1]["id"] = d["topics"][0]["id"]
        self.assertIn("duplicate", run(d).stdout)

    def test_missing_up_to_speed_field(self):
        d = copy.deepcopy(self.ok); del d["topics"][2]["upToSpeed"]["learningPath"]
        self.assertIn("learningPath", run(d).stdout)

    def test_no_references_needs_gaps_note(self):
        d = copy.deepcopy(self.ok)
        d["topics"][0]["upToSpeed"]["references"] = {"docs": [], "articles": [], "videos": []}
        d["topics"][0]["upToSpeed"]["gaps"] = ""
        self.assertIn("gaps", run(d).stdout)

    def test_trending_topic_skips_the_gate(self):
        d = copy.deepcopy(self.ok)
        t = d["topics"][0]
        t["kind"] = "trending"; t["pillar"] = "Trending"; t["decision"] = ""; t["resource"] = ""
        r = run(d); self.assertEqual(r.returncode, 0, r.stdout)

    def test_non_trending_topic_still_needs_a_pillar(self):
        d = copy.deepcopy(self.ok); d["topics"][0]["pillar"] = "Trending"
        self.assertIn("pillar", run(d).stdout)

    def test_kind_must_be_known(self):
        d = copy.deepcopy(self.ok); d["topics"][0]["kind"] = "viral"
        self.assertIn("kind", run(d).stdout)

    def test_not_json(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            f.write("{not json")
        r = subprocess.run(["python3", os.path.join(ROOT, "tools/validate_week.py"), f.name],
                           capture_output=True, text=True)
        os.unlink(f.name)
        self.assertEqual(r.returncode, 1)
        self.assertIn("not valid JSON", r.stdout)


if __name__ == "__main__":
    unittest.main()
