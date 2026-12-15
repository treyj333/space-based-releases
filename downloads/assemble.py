"""Assemble the Windows candidate from a verified 0.3.7 download. Python 3.11+."""
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

base = Path("city-homecoming.zip")
original = "7fd4b6c4ae67ec4cfdb93b33b9194b227f6dcd81a590db50e546d21bb04e8395"
def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

if digest(base) != original:
    raise ValueError("Unexpected 0.3.7 Windows build")
destination = Path("candidate")
destination.mkdir()
with zipfile.ZipFile(base) as archive:
    archive.extractall(destination)
app = destination / "SPACE BASED-win32-x64/resources/app.asar"
with zipfile.ZipFile(Path(__file__).with_name("Windows-0.3.8.delta.zip")) as delta:
    spec = json.loads(delta.read("ward.json"))
    payload = delta.read("ward.delta")
temp = app.with_suffix(".new")
with app.open("rb") as source, temp.open("xb") as result:
    for kind, offset, size in spec["parts"]:
        if kind == "base":
            source.seek(offset)
            while size:
                block = source.read(min(size, 4194304))
                if not block:
                    raise ValueError("Incomplete archive")
                result.write(block)
                size -= len(block)
        else:
            result.write(payload[offset:offset+size])
if digest(temp) != spec["sha256"]:
    raise ValueError("Candidate checksum failed")
temp.replace(app)
print("Verified", digest(app))
shutil.make_archive("SPACE-BASED-0.3.8-Windows-x64", "zip", destination)
