import hashlib
import json
import pathlib
import re
import shutil
import sys
import zipfile

REPOSITORY = "wonhwipark/L1Work"
OLD_TAG = "public-skills-20261212"
TAG = "public-skills-20261212-updater-v0.5.45"
OLD_ASSET = "skill-updater_v0_5_44_1027.zip"
ASSET = "skill-updater_v0_5_45_1212.zip"
OLD_HASH = "0185778e44f7cce2d11a5e6b78f6e3f86e4b886ea07861984caa7fc7965b4fcd"
HASH = "bb60d74231ee1d6beccd302c59fbf85591f91126a0a2de50716ca5ee2fa7d6cd"
INDEX = "skill-index.json"
GUIDE = "SKILL_UPDATER_INSTALL.md"
SUMS = "SHA256SUMS"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checksum_entries(path):
    entries = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        checksum, name = line.split(maxsplit=1)
        name = name.removeprefix("*").removeprefix("./")
        assert pathlib.Path(name).name == name and name not in entries, name
        entries[name] = checksum
    return entries


def prepare(prior, package, release, output, notes):
    metadata = json.loads(release.read_text(encoding="utf-8"))
    assert metadata["tag_name"] == OLD_TAG and not metadata["draft"]
    assert not metadata["prerelease"]
    assets = {item["name"]: item["digest"] for item in metadata["assets"]}
    assert {path.name for path in prior.iterdir()} == set(assets)
    for name, expected in assets.items():
        assert "sha256:" + digest(prior / name) == expected, name
    for name, expected in checksum_entries(prior / SUMS).items():
        assert digest(prior / name) == expected, name

    assert package.stat().st_size == 212808 and digest(package) == HASH
    with zipfile.ZipFile(package) as archive:
        assert archive.testzip() is None
        manifest = json.loads(archive.read(ASSET.removesuffix(".zip") + "/.skill-release.json"))
        assert (manifest["name"], manifest["version"], manifest["channel"]) == (
            "skill-updater", "0.5.45", "stable"
        )

    output.mkdir()
    for name in set(assets) - {OLD_ASSET, INDEX, GUIDE, SUMS}:
        shutil.copyfile(prior / name, output / name)
    shutil.copyfile(package, output / ASSET)

    index = json.loads((prior / INDEX).read_text(encoding="utf-8"))
    updater = index["skills"]["skill-updater"]
    assert (updater["version"], updater["asset"], updater["sha256"]) == (
        "0.5.44", OLD_ASSET, OLD_HASH
    )
    updater.update(
        version=manifest["version"], asset=ASSET, sha256=HASH,
        revision=manifest["revision"], channel=manifest["channel"]
    )
    (output / INDEX).write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    def revise(text):
        return (text.replace(OLD_TAG, TAG).replace(OLD_ASSET, ASSET)
                .replace(OLD_HASH, HASH).replace("0.5.44", "0.5.45"))

    guide = revise((prior / GUIDE).read_text(encoding="utf-8"))
    guide += (
        "\n\n## Skill Updater v0.5.45\n\n"
        "신규 L1Work 설치에는 Releases 소스가 기본 적용됩니다. "
        "기존 설치 설정은 보존되며, 기존 설치도 전환하려면 "
        "패키지의 `install.py --l1work-release` 옵션을 사용합니다.\n"
    )
    (output / GUIDE).write_text(guide, encoding="utf-8")
    (output / SUMS).write_text(
        "".join(f"{digest(path)}  {path.name}\n" for path in sorted(output.iterdir())),
        encoding="utf-8"
    )
    body = revise(metadata["body"])
    body, count = re.subn(
        r"(?s)\A\s*## 2026-12-12 업데이트\s*.*?(?=공개 배포용으로 확인된)",
        "## Skill Updater v0.5.45\n\n"
        "신규 L1Work 설치는 Releases 소스를 기본으로 사용합니다. "
        "기존 설치는 설정을 보존하며 필요 시 설치 옵션으로 전환합니다. "
        "다른 16종의 스킬 ZIP은 이전 공개 릴리즈와 동일합니다. "
        "사내 업무 호스트 설치 검증은 별도입니다.\n\n",
        body, count=1
    )
    assert count == 1
    body = body.replace(
        "Skill Updater 엔진은 기존 v0.5.45 배포본을 사용합니다.",
        "Skill Updater 엔진은 v0.5.45 배포본을 사용합니다."
    )
    notes.write_text(body, encoding="utf-8")

    assert len(index["skills"]) == 17
    expected_names = set(assets) - {OLD_ASSET} | {ASSET}
    assert {path.name for path in output.iterdir()} == expected_names
    for skill in index["skills"].values():
        assert digest(output / skill["asset"]) == skill["sha256"], skill["asset"]


def verify(expected, actual):
    files = {path.name: digest(path) for path in expected.iterdir()}
    assert files == {path.name: digest(path) for path in actual.iterdir()}
    assert checksum_entries(actual / SUMS) == {
        name: checksum for name, checksum in files.items() if name != SUMS
    }
    print("Verified", len(files), "release assets including", ASSET, HASH)


command, *args = sys.argv[1:]
{"prepare": prepare, "verify": verify}[command](*map(pathlib.Path, args))
