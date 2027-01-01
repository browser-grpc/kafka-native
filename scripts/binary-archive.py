"""Build a stable libkafka_native archive with the expected platform layout."""
import gzip
from pathlib import Path
import sys
import tarfile

base = Path("dist") / ("libkafka_native-" + sys.argv[1])
with open(base.name + ".tar.gz", "wb") as output:
    with gzip.GzipFile(filename="", fileobj=output, mode="wb", mtime=0) as buf:
        with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as archive:
            for file in sorted(base.iterdir()):
                data = archive.gettarinfo(str(file), arcname=base.name + "/" + file.name)
                data.mtime = data.uid = data.gid = 0
                data.uname = data.gname = ""
                data.mode = 0o644
                with file.open("rb") as reader:
                    archive.addfile(data, reader)