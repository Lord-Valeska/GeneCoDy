#!/usr/bin/env bash
set -euo pipefail
WORK=/data/projects/GeneCoDy_G04C2_R1_work
RET=/data/projects/GeneCoDy_G04C2_R1_return.zip
LOCAL=/data/projects/VirtualGenome/GeneCoDy/data/pseudotime/cd34_v1
[[ "$PWD" == "$WORK" && ! -e "$RET" && ! -e results ]] || exit 1
(cd package && sha256sum -c SHA256SUMS)
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
PY=/data/envs/gjepa/bin/python
mkdir results
set +e
/usr/bin/python3 -m unittest discover -s package -p test_archive.py -v >results/archive_tests.log 2>&1; archive_tests=$?
install=99; publish=99
if [[ $archive_tests -eq 0 ]]; then /usr/bin/python3 package/archive.py install results/archive >results/archive.log 2>&1; install=$?; fi
pre=99; tests=99; run=99; post=99; integrity=99
if [[ $install -eq 0 ]]; then
 "$PY" "$LOCAL/snapshot.py" results/protected_before.json >results/preflight.log 2>&1; pre=$?
 if [[ $pre -eq 0 ]]; then
  "$PY" -m unittest discover -s "$LOCAL" -p test_compare.py -v >results/tests.log 2>&1; tests=$?
  if [[ $tests -eq 0 ]] && ! grep -qi skipped results/tests.log; then "$PY" "$LOCAL/compare.py" results/analysis >results/run.log 2>&1; run=$?; fi
  "$PY" "$LOCAL/snapshot.py" results/protected_after.json results/protected_before.json >results/postflight.log 2>&1; post=$?
 fi
 /usr/bin/python3 package/archive.py verify >results/archive_verify.log 2>&1; integrity=$?
fi
if [[ $install -eq 0 && $pre -eq 0 && $tests -eq 0 && $run -eq 0 && $post -eq 0 && $integrity -eq 0 ]]; then
 /usr/bin/python3 package/publish_candidates.py results/analysis results >results/candidate_install.log 2>&1; publish=$?
fi
set -e
printf 'archive_tests=%s\ninstall=%s\npreflight=%s\ntests=%s\nrun=%s\npostflight=%s\narchive_integrity=%s\npublish=%s\n' "$archive_tests" "$install" "$pre" "$tests" "$run" "$post" "$integrity" "$publish" >results/exit_status.txt
printf 'path\tkind\tdelete_after_user_confirmation\n%s\twork\tyes\n%s\treturn_zip\tyes\n' "$WORK" "$RET" >results/cleanup_manifest.tsv
/usr/bin/python3 package/package_return.py results "$RET"
[[ $archive_tests -eq 0 && $install -eq 0 && $pre -eq 0 && $tests -eq 0 && $run -eq 0 && $post -eq 0 && $integrity -eq 0 && $publish -eq 0 ]]
