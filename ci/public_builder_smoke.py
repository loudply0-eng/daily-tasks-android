"""Build and verify a synthetic ZIP; no source checkout or APK generation."""
from io import BytesIO
from zipfile import ZIP_STORED, ZipFile, ZipInfo

FIXTURE = b'{"fixture":"synthetic-only","items":[1,2,3]}\n'
ENTRY = "synthetic.json"

def build():
    output = BytesIO()
    with ZipFile(output, "w", compression=ZIP_STORED) as archive:
        entry = ZipInfo(ENTRY, (2024, 1, 1, 0, 0, 0))
        entry.external_attr = 0o600 << 16
        archive.writestr(entry, FIXTURE)
    return output.getvalue()

def verify(contents):
    with ZipFile(BytesIO(contents)) as archive:
        if archive.namelist() != [ENTRY] or archive.testzip() is not None:
            raise ValueError("unexpected fixture structure")
        if archive.read(ENTRY) != FIXTURE:
            raise ValueError("unexpected fixture bytes")

def main():
    first = build()
    verify(first)
    if first != build():
        raise RuntimeError("fixture build is not reproducible")
    print("DAILY_PUBLIC_BUILDER_SYNTHETIC_OK")

if __name__ == "__main__":
    main()
