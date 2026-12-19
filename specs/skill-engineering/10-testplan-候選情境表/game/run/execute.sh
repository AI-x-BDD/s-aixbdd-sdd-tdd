#!/bin/bash
set -eu
cd "$(dirname "$0")"
root=$(head -1 ../snapshots.txt)
stage=$1
rev=$2
methods=$3
dest="$root/$rev/connect-four/backend"
src="$dest/src/test/java/tw/connectfour/online"
log="$PWD/$stage-$rev.log"
test ! -e "$log"
shasum -a 256 -c "$stage.sha256"
for file in "$stage/ScenarioContract.java" GameScenarioIT.java; do
    target="$src/$(basename "$file")"
    if [[ -e "$target" ]]; then
        cmp "$file" "$target" || { [[ "$file" != GameScenarioIT.java ]] && cmp ../blind/ScenarioContract.java "$target"; }
    fi
    cp "$file" "$target"
    cmp "$file" "$target"
done
(
    cd "$dest"
    shasum -a 256 "$src/ScenarioContract.java" "$src/GameScenarioIT.java"
    mvn -o -B -Ponline-tests "-Dit.test=GameScenarioIT#$methods" test-compile failsafe:integration-test failsafe:verify
) > "$log" 2>&1 || { tail -20 "$log"; exit 1; }
tail -8 "$log"
