import unittest
from unittest.mock import Mock, patch
from consolidate_branch_refs import eligible, tag_exact, delete_with_leases

class CleanupTests(unittest.TestCase):
    def test_eligibility(self):
        row = {"branch": "results/a", "sha": "a"*40}
        live = {"results/a": {"name": "results/a", "commit": {"sha": row["sha"]}}}
        self.assertTrue(eligible(row, live, set()))
        self.assertFalse(eligible(row, live, {"results/a"}))
        self.assertFalse(eligible(dict(row, sha="b"*40), live, set()))
        live["results/a"]["protected"] = True
        self.assertFalse(eligible(row, live, set()))
        self.assertFalse(eligible(dict(row, branch="main"), live, set()))

    @patch("consolidate_branch_refs.time.sleep")
    def test_verified_tag(self, _):
        api = Mock()
        api.tag_sha.side_effect = [None, "a"*40]
        tag_exact(api, "results/a", "a"*40)
        api.request.assert_called_once_with("POST", "git/refs", {"ref": "refs/tags/results/a", "sha": "a"*40})
        api.tag_sha.side_effect = ["b"*40, "b"*40]
        with self.assertRaises(RuntimeError):
            tag_exact(api, "results/a", "a"*40)

    @patch("consolidate_branch_refs.subprocess.run")
    def test_exact_lease(self, run):
        delete_with_leases([{"branch": "results/a", "sha": "a"*40}])
        run.assert_called_once_with(["git", "push", "--atomic", "--force-with-lease=refs/heads/results/a:"+"a"*40, "origin", ":refs/heads/results/a"], check=True)
