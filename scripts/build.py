"""Build the resource-only plugin and refresh the offline color proof."""
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from preview import render
from verify import ARCHIVE, JAR, PREVIEW, RESOURCES, check_sources, verify_archive


def pack(files):
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        for name, data in sorted(files.items()):
            # Fixed timestamps, file modes and ordering keep repeated builds identical.
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED)
    return stream.getvalue()


if __name__ == "__main__":
    themes = check_sources()
    preview = render(themes)
    bundle = pack({JAR: pack({name: path.read_bytes() for name, path in RESOURCES.items()})})
    verify_archive(bundle)
    ARCHIVE.parent.mkdir(exist_ok=True)
    PREVIEW.parent.mkdir(exist_ok=True)
    PREVIEW.write_bytes(preview)
    ARCHIVE.write_bytes(bundle)
    print(f"Built {ARCHIVE} ({len(bundle):,} bytes)\nPreview {PREVIEW}")
