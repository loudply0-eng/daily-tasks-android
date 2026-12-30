"""Synthetic-only release authority regression; NOT integrated or authorized to publish."""
import unittest
def monotonic(previous, candidate):
    if type(previous) is not dict or type(candidate) is not dict:
        raise ValueError("invalid metadata")
    for key in ("build","version","apk_sha256","private_request_sha256"):
        if key not in previous or key not in candidate: raise ValueError("missing field")
    if type(previous["build"]) is not int or type(candidate["build"]) is not int:
        raise ValueError("invalid build")
    if candidate["build"] <= previous["build"]: raise ValueError("not increasing")
    if candidate["apk_sha256"] == previous["apk_sha256"]: raise ValueError("reused apk")
    if candidate["private_request_sha256"] == previous["private_request_sha256"]: raise ValueError("reused request")
    def version(v):
        if type(v) is not str: raise ValueError("invalid version")
        p=v.split(".")
        if len(p)!=3 or any(not x.isascii() or not x.isdecimal() or len(x)>5 or len(x)>1 and x[0]=="0" for x in p): raise ValueError("invalid version")
        return tuple(map(int,p))
    if version(candidate["version"]) <= version(previous["version"]):
        raise ValueError("version not increasing")
    return True
class Cases(unittest.TestCase):
    def setUp(self):
        self.previous=dict(build=115,version="1.0.97",apk_sha256="a"*64,private_request_sha256="b"*64)
        self.candidate=dict(build=116,version="1.0.98",apk_sha256="c"*64,private_request_sha256="d"*64)
    def test_good(self): self.assertTrue(monotonic(self.previous,self.candidate))
    def test_downgrade(self):
        self.candidate["build"]=114
        with self.assertRaises(ValueError): monotonic(self.previous,self.candidate)
    def test_same_build(self):
        self.candidate["build"]=115
        with self.assertRaises(ValueError): monotonic(self.previous,self.candidate)
    def test_reused_apk(self):
        self.candidate["apk_sha256"]="a"*64
        with self.assertRaises(ValueError): monotonic(self.previous,self.candidate)
    def test_reused_request(self):
        self.candidate["private_request_sha256"]="b"*64
        with self.assertRaises(ValueError): monotonic(self.previous,self.candidate)
    def test_version_regression(self):
        self.candidate["version"]="1.0.96"
        with self.assertRaises(ValueError): monotonic(self.previous,self.candidate)
    def test_invalid_build(self):
        self.candidate["build"]=True
        with self.assertRaises(ValueError): monotonic(self.previous,self.candidate)
    def test_numeric_version(self):
        self.candidate["version"]="1.0.100"
        self.assertTrue(monotonic(self.previous,self.candidate))
    def test_invalid_version(self):
        self.candidate["version"]="1.00.98"
        with self.assertRaises(ValueError): monotonic(self.previous,self.candidate)
if __name__ == "__main__": unittest.main(verbosity=2)
