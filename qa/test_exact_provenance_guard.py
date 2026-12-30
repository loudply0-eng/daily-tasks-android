"""Synthetic-only exact provenance gate. Not a workflow or release authority."""
import re
import unittest

_FIELDS = {"source_sha", "baseline_ref", "baseline_sha", "build", "version",
           "input_sha256", "recovery_manifest_sha256"}
_SHA = re.compile(r"[0-9a-f]{40}", re.ASCII)
_DIGEST = re.compile(r"[0-9a-f]{64}", re.ASCII)
_VERSION = re.compile(r"(0|[1-9][0-9]{0,4})\.(0|[1-9][0-9]{0,4})\.(0|[1-9][0-9]{0,4})", re.ASCII)

def qualify(reviewed, observed, *, allowed_ref, is_ancestor):
    """Compare facts already obtained by trusted callers.
    Does NOT verify Git ancestry, checkout, hashes, access or reviewer identity.
    The caller must obtain those facts in the protected environment, not from
    free-form dispatch inputs. Missing proof is a refusal, not a bootstrap.
    """
    if type(reviewed) is not dict or type(observed) is not dict:
        raise ValueError("missing evidence")
    if set(reviewed) != _FIELDS or set(observed) != _FIELDS:
        raise ValueError("unexpected or missing evidence")
    for evidence in (reviewed, observed):
        for name in ("source_sha", "baseline_sha"):
            if type(evidence[name]) is not str or not _SHA.fullmatch(evidence[name]):
                raise ValueError("invalid revision")
        for name in ("input_sha256", "recovery_manifest_sha256"):
            if type(evidence[name]) is not str or not _DIGEST.fullmatch(evidence[name]):
                raise ValueError("invalid digest")
        if type(evidence["build"]) is not int or not 1 <= evidence["build"] <= 2100000000:
            raise ValueError("invalid Android version code")
        if type(evidence["version"]) is not str or not _VERSION.fullmatch(evidence["version"]):
            raise ValueError("invalid version")
        if type(allowed_ref) is not str or not allowed_ref.startswith("refs/heads/"):
            raise ValueError("invalid fixed reference")
        if type(evidence["baseline_ref"]) is not str or evidence["baseline_ref"] != allowed_ref:
            raise ValueError("baseline not allowlisted")
    if reviewed != observed:
        raise ValueError("exact release proof mismatch")
    if is_ancestor is not True:
        raise ValueError("ancestry not independently proven")
    return True

class Cases(unittest.TestCase):
    def setUp(self):
        self.ref = "refs/heads/synthetic-approved-baseline"
        self.reviewed = dict(source_sha="a"*40, baseline_ref=self.ref, baseline_sha="b"*40,
            build=117, version="1.0.100", input_sha256="c"*64,
            recovery_manifest_sha256="d"*64)
        self.observed = self.reviewed.copy()
    def gate(self, ancestry=True, ref=None):
        return qualify(self.reviewed, self.observed, allowed_ref=self.ref if ref is None else ref,
            is_ancestor=ancestry)
    def reject(self, field, value):
        self.observed[field] = value
        with self.assertRaises(ValueError): self.gate()
    def test_valid(self): self.assertTrue(self.gate())
    def test_wrong_source(self): self.reject("source_sha","f"*40)
    def test_baseline_moved(self): self.reject("baseline_sha","f"*40)
    def test_unreviewed_ref(self): self.reject("baseline_ref","refs/heads/other")
    def test_input_diff(self): self.reject("input_sha256","f"*64)
    def test_recovery_diff(self): self.reject("recovery_manifest_sha256","f"*64)
    def test_wrong_version(self): self.reject("version","1.0.101")
    def test_wrong_build(self): self.reject("build",118)
    def test_bool_build(self): self.reject("build",True)
    def test_huge_build(self): self.reject("build",2100000001)
    def test_noncanonical_version(self): self.reject("version","1.0.0100")
    def test_short_hash(self): self.reject("input_sha256","a"*63)
    def test_unverified_ancestry(self):
        for value in (False, None, 1):
            with self.subTest(value=value), self.assertRaises(ValueError): self.gate(value)
    def test_missing_evidence(self):
        del self.observed["baseline_sha"]
        with self.assertRaises(ValueError): self.gate()
    def test_extra_field(self): self.reject("dispatch_override",True)
    def test_wrong_ref(self):
        with self.assertRaises(ValueError): self.gate(ref="main")
if __name__ == "__main__": unittest.main(verbosity=2)
