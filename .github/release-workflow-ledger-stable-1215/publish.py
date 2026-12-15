import hashlib
import json
import re
import shutil
import stat
import subprocess
import sys
import zipfile
from pathlib import Path, PurePosixPath

OLD_TAG = "public-skills-20261212-updater-v0.5.45"
TAG = "public-skills-20261215-workflow-ledger"
INDEX = "skill-index.json"
SUMS = "SHA256SUMS"
SKILLS = {
    "l1-fix-workflow": ("1.6.77", "1.6.78", "1.6.74", "d20b6406675fde5c101521b8748796ad86cc2cd64031e489e0b84160ccf7db31"),
    "work-ledger-kernel": ("0.7.48", "0.7.49", "0.7.42", "fd644dcafa9cfc0a5e75794eff6d8c2c3efe2bd9a5afd32e97ec08ffe8bd0ca8"),
}
PATCH_HASH = "7b9334c62d2b89030f547c50497525a9f8ed67b9ff502a67d267fc591322c133"
SECRET = re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{32,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[0-9A-Z]{16}")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def filename(name, version):
    return f"{name}_v{version.replace('.', '_')}_1215.zip"


def extract(archive, directory):
    with zipfile.ZipFile(archive) as handle:
        assert handle.testzip() is None, archive
        names = set()
        for member in handle.infolist():
            name = member.filename.rstrip("/")
            path = PurePosixPath(name)
            mode = member.external_attr >> 16
            assert not (path.is_absolute() or ".." in path.parts or "\\" in name or ":" in name or stat.S_ISLNK(mode)), name
            assert name.casefold() not in names, name
            names.add(name.casefold())
            handle.extract(member, directory)
            if not member.is_dir() and mode & 0o111:
                (directory / path).chmod(0o755)


def files(root, exclude=()):
    return {file.relative_to(root).as_posix(): digest(file) for file in sorted(root.rglob("*"))
            if file.is_file() and file.name not in exclude}


def pack(sources, patch, stage, output):
    assert digest(patch) == PATCH_HASH
    output.mkdir()
    for name, (old, version, _, source_hash) in SKILLS.items():
        source = sources / filename(name, old)
        assert digest(source) == source_hash, source
        directory = stage / name
        extract(source, directory)
        root = directory if name == "work-ledger-kernel" else directory / name
        manifest_path = root / "MANIFEST_SHA256.json"
        assert json.loads(manifest_path.read_bytes()) == files(root, (manifest_path.name,))
        if name == "work-ledger-kernel":
            subprocess.run(["git", "apply", "--check", str(patch.resolve())], cwd=root, check=True)
            subprocess.run(["git", "apply", str(patch.resolve())], cwd=root, check=True)
        for file in ("VERSION", "pyproject.toml", "SKILL.md", "README.md", "skillsilent/manifest.json", "skillsilent/contract.json", name.replace("-", "_") + "/__init__.py"):
            path = root / file
            original = path.read_text(encoding="utf-8")
            assert old in original, path
            updated = original.replace(old, version, 2).replace(f"v{version} · 개발 검증용", f"v{version} · L1Work 배포", 1)
            if file in ("SKILL.md", "README.md") and name == "work-ledger-kernel":
                updated = updated.replace("기존 Work 개정 조회,", "목록 페이지에서 표시된 번호로 Work 선택, 기존 Work 개정 조회,", 1)
            path.write_text(updated, encoding="utf-8")
        archive = output / filename(name, version)
        metadata_path = root / ".skill-release.json"
        metadata = json.loads(metadata_path.read_bytes())
        metadata.update(
            version=version, skill_version=version, archive=archive.name, based_on=old,
            revision=1, channel="stable", release_kind="stable",
            built_at="2026-12-15T22:30:00+09:00", source_baseline_sha256=source_hash,
        )
        if name == "work-ledger-kernel":
            metadata["incorporates"] += ", Work 목록 페이지 선택 번호 수정"
        write_json(metadata_path, metadata)
        write_json(manifest_path, files(root, (manifest_path.name,)))
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as handle:
            for file in sorted(root.rglob("*")):
                if not file.is_file():
                    continue
                relative = file.relative_to(directory).as_posix()
                data = file.read_bytes()
                assert not SECRET.search(data), f"Sensitive material pattern in {relative}"
                entry = zipfile.ZipInfo(relative, (2026, 12, 15, 13, 30, 0))
                entry.create_system = 3
                entry.external_attr = (stat.S_IFREG | (0o755 if file.stat().st_mode & 0o111 else 0o644)) << 16
                handle.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        with zipfile.ZipFile(archive) as handle:
            assert handle.testzip() is None
        print(archive.name, archive.stat().st_size, digest(archive))


def sums(path):
    return {name: checksum for checksum, name in
            (line.split(maxsplit=1) for line in path.read_text(encoding="utf-8").splitlines())}


def aggregate(prior, prior_release, packages, output, notes):
    release = json.loads(prior_release.read_bytes())
    assert release["tag_name"] == OLD_TAG and not release["draft"] and not release["prerelease"]
    prior_assets = {asset["name"]: asset["digest"] for asset in release["assets"]}
    assert set(prior_assets) == {file.name for file in prior.iterdir()}
    for name, checksum in prior_assets.items():
        assert checksum == "sha256:" + digest(prior / name), name
    assert sums(prior / SUMS) == {name: digest(prior / name) for name in prior_assets if name != SUMS}
    index = json.loads((prior / INDEX).read_bytes())
    assert index["schema_version"] == 1 and len(index["skills"]) == 17
    output.mkdir()
    old_packages = set()
    for name, (_, version, prior_version, _) in SKILLS.items():
        record = index["skills"][name]
        previous_name = record["asset"]
        assert record["version"] == prior_version and record["sha256"] == digest(prior / previous_name)
        old_packages.add(previous_name)
        source = packages / filename(name, version)
        shutil.copyfile(source, output / source.name)
        record.update(version=version, revision=1, channel="stable", asset=source.name, sha256=digest(source))
    for name in set(prior_assets) - old_packages - {INDEX, SUMS}:
        data = (prior / name).read_bytes()
        if name == "SKILL_UPDATER_INSTALL.md":
            data = data.replace(OLD_TAG.encode(), TAG.encode())
        (output / name).write_bytes(data)
    write_json(output / INDEX, index)
    for name, record in index["skills"].items():
        assert digest(output / record["asset"]) == record["sha256"], name
    (output / SUMS).write_text(
        "".join(f"{digest(file)}  {file.name}\n" for file in sorted(output.iterdir())), encoding="utf-8"
    )
    rows = ["| 스킬 | 버전 | ZIP | SHA-256 |", "| --- | --- | --- | --- |"]
    for name, record in index["skills"].items():
        asset = record["asset"]
        url = f"https://github.com/wonhwipark/L1Work/releases/download/{TAG}/{asset}"
        rows.append(f"| {name} | {record['version']} | [{asset}]({url}) | `{record['sha256']}` |")
    notes.write_text(
        "## Workflow 1.6.78 및 Ledger Kernel 0.7.49\n\n"
        "Workflow는 Work 목록·이력과 최신 유효 근거를 조회합니다. "
        "Ledger는 목록의 다음 페이지에서도 화면에 표시된 번호로 Work를 선택하도록 수정했습니다.\n\n"
        "이전 Latest의 다른 15개 스킬 ZIP은 보존했습니다. "
        "회귀 및 합성 연동 시험을 통과했고, 직전 개발 조합에 비해 전체 시험의 신규 실패는 없었습니다. "
        "기존 Workflow 전체 시험의 실패는 알려진 상태이며 업무 호스트 설치·인증 연동과 독립 리뷰는 미실행입니다.\n\n"
        + "\n".join(rows) + "\n", encoding="utf-8",
    )


def verify(expected, actual):
    assert files(expected) == files(actual)
    assert sums(actual / SUMS) == files(actual, (SUMS,))
    print("Release file and SHA-256 checks passed")


if __name__ == "__main__":
    operations = {"pack": pack, "aggregate": aggregate, "verify": verify}
    operations[sys.argv[1]](*(Path(value) for value in sys.argv[2:]))
