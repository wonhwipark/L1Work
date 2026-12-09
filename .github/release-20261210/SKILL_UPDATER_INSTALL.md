# L1Work 공개 Skill Updater 설치

이번 Release의 설치본은 기존 공개 Skill Updater v0.5.44와 동일한 ZIP입니다. Python 3.10 이상을 사용합니다. Linux에서 먼저 점검하고, Windows 설치는 필요한 호스트에서 같은 절차로 진행합니다.

## 1. 설치본 확인

[Release](https://github.com/wonhwipark/L1Work/releases/tag/public-skills-20261210)에서 `skill-updater_v0_5_44_1027.zip`과 `SHA256SUMS`를 같은 폴더에 내려받습니다. 기존 Updater가 있다면 실제 실행 경로와 `VERSION`을 확인하고 설치 폴더, 호출용 엔트리 및 활성 설정을 백업합니다. 0.5.44보다 높은 버전이 설치된 호스트는 현재 엔진으로 3절의 Releases 조회를 확인합니다.

Linux

```bash
grep '  skill-updater_v0_5_44_1027.zip$' SHA256SUMS | sha256sum -c -
```

Windows PowerShell

```powershell
$zip = 'skill-updater_v0_5_44_1027.zip'
$expected = (Select-String '^([a-f0-9]{64})  skill-updater_v0_5_44_1027\.zip$' SHA256SUMS).Matches.Groups[1].Value
if ((Get-FileHash -Algorithm SHA256 $zip).Hash -ne $expected) { throw 'SHA-256 mismatch' }
```

## 2. Updater만 설치

해시 확인 후 압축을 빈 폴더에 풀고 ZIP 안의 기존 설치기를 실행합니다. 기존 엔트리와 설치 경로가 기본값과 다르면 실제 경로를 `--dest`, `--entry`에 지정합니다. 설치기는 지정된 엔트리를 다시 구성하므로 백업한 경로와 일치하는지 확인합니다.

Linux

```bash
python3 skill-updater_v0_5_44_1027/install.py
python3 "$HOME/l1sw-private-skills/skill-updater/scripts/skill_updater.py" --version
```

Windows PowerShell

```powershell
py -3 .\skill-updater_v0_5_44_1027\install.py
py -3 "$env:USERPROFILE\l1sw-private-skills\skill-updater\scripts\skill_updater.py" --version
```

같은 사용자로 `INSTALL PASS`와 실행본 `0.5.44`를 확인합니다.

## 3. Releases 조회 확인

기존 설정을 별도 파일에 복사해 대상과 프록시·사내 CA 설정을 보존합니다. 최초 설치에서 설정이 없다면 Updater에 `setup --repository wonhwipark/L1Work --mode release --targets skill-updater --config <확인용 설정 파일> --non-interactive`를 실행해 확인용 설정을 만듭니다.

확인용 설정의 `source`에 다음 값들을 반영합니다. 처음 확인할 대상은 기존 승인 목록 중 Release 매니페스트에 있는 한 스킬로 제한합니다.

```json
{
  "repository": "wonhwipark/L1Work",
  "mode": "release",
  "manifest_asset": "skill-index.json",
  "allow_root_zip_discovery": false,
  "channel": "stable"
}
```

사내 승인 CA·프록시로 `doctor --config <확인용 설정 파일>`과 `check --config <확인용 설정 파일> --skill <등록된 스킬명>`을 실행합니다. `check`의 소스 모드와 원격 버전이 Release 목록과 일치해야 합니다. 활성 설정을 바꾸기 전에 기존 관리 대상 전체가 Release의 `skill-index.json`에 실려 있는지 대조합니다. 실제 적용은 대상별 현장 검증 후 기존 운영 절차로 수행합니다. Job-list v0.4.39에 포함된 Viewer G0 작업의 적용과 실행은 기존 Job 승인 절차를 따릅니다.
