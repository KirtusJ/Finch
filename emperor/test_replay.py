"""Local tamper controls. Each damaged input lives only in memory or in scratch."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import replay


class SavedProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.counts, _ = replay.oracle()
        cls.record = json.loads((replay.HERE / "receipt.json").read_text())["family"]

    def test_original(self):
        replay.inspect_record(self.record, self.counts)

    def test_change_one_verdict_or_cut(self):
        rows = (replay.HERE / "outcomes.csv").read_text().splitlines()
        with tempfile.TemporaryDirectory() as folder, patch.object(replay, "HERE", Path(folder)):
            for m in replay.DOMAIN:
                for field in (1, 2):
                    changed = rows.copy()
                    row = changed[m + 1].split(",")
                    row[field] = str(1 - int(row[field]))
                    changed[m + 1] = ",".join(row)
                    (replay.HERE / "outcomes.csv").write_bytes(("\n".join(changed) + "\n").encode())
                    with self.subTest(mask=m, field=field), self.assertRaisesRegex(RuntimeError, "CSV differs"):
                        replay.oracle()

    def test_bad_witness(self):
        bad = copy.deepcopy(self.record)
        bad["mutant"]["splendida_response"] = "020000000100"
        with self.assertRaisesRegex(RuntimeError, "bad least witness"):
            replay.inspect_record(bad, self.counts)

    def test_drop_any_mutant_error(self):
        self.assertEqual(len(self.record["mutant"]["misclassified_masks"]), 22)
        for i in range(22):
            bad = copy.deepcopy(self.record)
            bad["mutant"]["misclassified_masks"].pop(i)
            with self.subTest(i=i), self.assertRaisesRegex(RuntimeError, "bad mask projection"):
                replay.inspect_record(bad, self.counts)


if __name__ == "__main__":
    unittest.main()
