#!/usr/bin/env python3
"""Release metadata for the firmware, used by .github/workflows/firmware-release.yml.

  firmware_release_info.py version            prints FW_VERSION from firmware/platformio.ini
  firmware_release_info.py notes <version>    prints the CHANGELOG.md section "## [firmware <version>]"
  firmware_release_info.py check <tag>        checks that a tag fw-v<version> matches FW_VERSION and that the
                                              CHANGELOG has a section for it; prints the version

Exits with status 1 and a message on stderr when something does not match, so the release stops before it is
created. Standard library only.
"""

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
INI = ROOT / "firmware" / "platformio.ini"
CHANGELOG = ROOT / "CHANGELOG.md"
TAG_PREFIX = "fw-v"


def fail(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def fw_version(ini_text):
    # build_flags line: -D FW_VERSION=\"1.6.3\"
    found = re.findall(r'-D\s*FW_VERSION=\\?"([0-9]+\.[0-9]+\.[0-9]+)\\?"', ini_text)
    if len(set(found)) != 1:
        fail(f"expected one FW_VERSION in {INI.name}, found {found or 'none'}")
    return found[0]


def notes(changelog_text, version):
    # A section runs from its "## [firmware X.Y.Z]" heading to the next "## " heading (any kind: hardware,
    # enclosure or firmware), so hardware notes never leak into a firmware release.
    head = re.compile(r"^## \[firmware " + re.escape(version) + r"\][^\n]*\n", re.M)
    m = head.search(changelog_text)
    if not m:
        fail(f"no '## [firmware {version}]' section in {CHANGELOG.name}")
    nxt = re.compile(r"^## ", re.M).search(changelog_text, m.end())
    body = changelog_text[m.end():nxt.start() if nxt else len(changelog_text)].strip()
    if not body:
        fail(f"the '## [firmware {version}]' section in {CHANGELOG.name} is empty")
    return body


def main(argv):
    if len(argv) < 2 or argv[1] not in ("version", "notes", "check"):
        fail("usage: firmware_release_info.py version | notes <version> | check <tag>")
    ini_version = fw_version(INI.read_text(encoding="utf-8"))
    if argv[1] == "version":
        print(ini_version)
        return
    if len(argv) != 3:
        fail(f"'{argv[1]}' takes one argument")
    if argv[1] == "notes":
        print(notes(CHANGELOG.read_text(encoding="utf-8"), argv[2]))
        return
    tag = argv[2]
    if not tag.startswith(TAG_PREFIX):
        fail(f"tag '{tag}' does not start with '{TAG_PREFIX}' (v3.x tags are hardware releases)")
    version = tag[len(TAG_PREFIX):]
    if version != ini_version:
        fail(f"tag '{tag}' does not match FW_VERSION {ini_version} in {INI.name}")
    notes(CHANGELOG.read_text(encoding="utf-8"), version)  # fails if the section is missing or empty
    print(version)


if __name__ == "__main__":
    main(sys.argv)
