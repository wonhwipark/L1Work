#!/usr/bin/env bash
# Published 0.4.52 through the real updater, then the candidate. Synthetic pipeline with the public Kernel.
set -u
P="$HOME/l1sw-private-skills"; REQ="$GITHUB_WORKSPACE/release-request"; W="$RUNNER_TEMP/e2e"; mkdir -p "$W"; cd "$W"
read_job() { python3 -B "$P/job-list/bin/job-list-core.py" job-result-read --job-id "$1" | python3 -c 'import json,sys; d=json.load(sys.stdin); print("READ", d.get("query_status"), d.get("result_code"), d.get("job_run_id"),d.get("runner_receipt_state")); [print("  ", l) for l in d.get("lines") or []]'; }
wait_job() { for i in $(seq 1 60); do s=$(read_job "$1") || { echo "Unable to parse job output" >&2; return 1; }; case "$s" in *EVIDENCE_*|*SURVEYED*|*NO_WORKSPACE*) break;; esac; sleep 2; done; echo "$s"; }
for z in skill-updater_v0_5_45_1212 work-ledger-kernel_v0_7_51_1222; do gh release download public-skills-20261227-job-list-0452 -R wonhwipark/L1Work -p "$z.zip" || exit 1; done
echo 'bb60d74231ee1d6beccd302c59fbf85591f91126a0a2de50716ca5ee2fa7d6cd  skill-updater_v0_5_45_1212.zip' | sha256sum -c - || exit 1
echo '68f83a3331566fda124ee2aa70d022d9251b9114c01627ef614d52d5dc8a4e80  work-ledger-kernel_v0_7_51_1222.zip' | sha256sum -c - || exit 1
for z in skill-updater_v0_5_45_1212 work-ledger-kernel_v0_7_51_1222; do unzip -q "$z.zip" -d "$z" || exit 1; done
python3 -B skill-updater_v0_5_45_1212/*/install.py --l1work-release --targets job-list > su.log 2>&1; echo updater_install_rc=$?
K=$(dirname "$(find work-ledger-kernel_v0_7_51_1222 -name work_ledger_kernel -type d | head -1)"); mkdir -p "$P/work-ledger-kernel" && cp -r "$K/." "$P/work-ledger-kernel/"
U="$P/l1-knowledge-updater"; S="$HOME/l1-workspace"; mkdir -p "$U/scripts" "$U/output" "$S/Knowledge/tx" "$S/source-map" "$S/Reference" "$S/Work/W1" "$HOME/srv/team-viewer"
echo 1.0.0 > "$U/VERSION"; printf -- '---\nversion: 1.0.0\n---\n' > "$U/SKILL.md"
printf 'def f(p, knowledge):\n    source_map = p.read_text()\n    knowledge.write_text(source_map)\n' > "$U/scripts/run.py"
python3 - "$U/output/final_report.md" "$S/Knowledge/tx/README.md" <<'PY'
import sys
flow = "".join("- `OnReq%d()` -> `DoCfg%d()`\n" % (i, i) for i in range(8))
open(sys.argv[1], "w").write("# r\n\nA plain sentence that sums up everything.\n\n## MSG\n" + flow)
open(sys.argv[2], "w").write("# k\n\n## MSG\n" + flow)
PY
echo '{"revision":"r","build":"b","n":"OnReq1 DoCfg1"}' > "$S/source-map/m.json"; echo 'https://x.invalid version 2 tx' > "$S/Reference/tx_guide.md"; echo 'ABC-123' > "$S/Work/W1/README.md"
PYTHONPATH="$P/work-ledger-kernel" python3 - <<'PY'
from work_ledger_kernel.kernel import WorkLedgerKernel
print("KERNEL_IMPORT ok")
PY
printf 'def page(knowledge):\n    return open(knowledge).read()  # markdown <table\n' > "$HOME/srv/team-viewer/server.py"
GITHUB_TOKEN="$GH_TOKEN" python3 -B "$P/skill-updater/bin/skill-updater-auto.py" --yes > c1.log 2>&1; echo cycle1_rc=$? job-list $(cat "$P/job-list/VERSION")
test "$(cat "$P/job-list/VERSION")" = 0.4.52 || exit 1
before=$(wait_job JOB-20261227-KNOWLEDGE-READ-CHECK-01)
echo "$before" | grep 'READ OK EVIDENCE_' || exit 1
sleep 4
cd "$P/job-list"
sha256sum output/knowledge_read_check/v0452/*.json > "$W/previous.sha256" || exit 1
cd "$W"
mkdir -p "$HOME/.config/opencode/skills" "$HOME/.config/opencode-onprem/skills" || exit 1
ln -s "$U" "$HOME/.config/opencode/skills/l1-knowledge-updater" || exit 1
cp -r "$U" "$HOME/.config/opencode-onprem/skills/l1-knowledge-updater" || exit 1
echo '# different' >> "$HOME/.config/opencode-onprem/skills/l1-knowledge-updater/scripts/run.py"
mkdir -p new && unzip -q "$REQ/job-list_v0_4_53_1227.zip" -d new && python3 -B new/job-list_v0_4_53/install.py > in.log 2>&1; echo install_rc=$?
GITHUB_TOKEN="$GH_TOKEN" python3 -B "$P/skill-updater/bin/skill-updater-auto.py" --yes > c2.log 2>&1; echo cycle2_rc=$? job-list $(cat "$P/job-list/VERSION")
test "$(cat "$P/job-list/VERSION")" = 0.4.53 || exit 1
after=$(wait_job JOB-20261227-KNOWLEDGE-ROUTE-01)
echo "$after"
echo "$after" | grep 'READ OK EVIDENCE_' || exit 1
echo "$after" | grep 'NO_PRIOR' && exit 1
echo "$after" | grep 'U: 1 1 ' || exit 1
echo "$after" | grep 'O: 1 1 1 1 ' || exit 1
echo "$after" | grep 'P: 1 4 2 1 ' || exit 1
sleep 3
echo "Checking previous run id, receipt, code and all survey lines"
prior=$(read_job JOB-20261227-KNOWLEDGE-READ-CHECK-01)
test "$before" = "$prior" || { echo 'Previous readback differs'; exit 1; }
(cd "$P/job-list" && sha256sum -c "$W/previous.sha256") || exit 1
echo "Checking previous document cleanup"
test ! -f "$P/job-list/RELEASE_NOTES_v0_4_52.md" || { echo 'Previous note left in place'; exit 1; }
echo PRIOR_AND_UPGRADE_OK
