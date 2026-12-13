"""The hook must label every shared fixture case correctly."""
import json, os, re, subprocess, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(ROOT, ".claude/hooks/voice-guard.sh")
CASES = json.load(open(os.path.join(ROOT, "tests/fixtures/guard-cases.json"), encoding="utf-8"))


def hook_labels(text):
    with tempfile.TemporaryDirectory() as d:
        out_dir = os.path.join(d, "output")
        os.makedirs(out_dir)
        path = os.path.join(out_dir, "case.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        payload = json.dumps({"tool_input": {"file_path": path}})
        r = subprocess.run(["bash", HOOK], input=payload, capture_output=True, text=True)
        return sorted(set(re.findall(r"^  ([A-Z][A-Z -]+):", r.stderr, re.M)))


class HookMatchesFixtures(unittest.TestCase):
    def test_cases(self):
        for c in CASES:
            with self.subTest(text=c["text"]):
                self.assertEqual(hook_labels(c["text"]), sorted(c["labels"]))


if __name__ == "__main__":
    unittest.main()
