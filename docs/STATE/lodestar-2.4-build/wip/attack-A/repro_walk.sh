#!/bin/bash
# Stage V reproducer for F-WALK: with no mpxj folder beside LODESTAR.pyz, the bridge takes
# tools/mpxj from ANY ancestor folder, and a jre folder beside THAT converter; capability()
# alone then runs the program found there. Everything stays under the scratchpad.
set -e
V="$(cd "$(dirname "$0")" && pwd)"
REPO=/home/user/Schedule-Manipulation-Analysis-Tool-Experiment
rm -rf "$V/pyz/plant" "$V/pyz/PLANTED-RAN.txt"
mkdir -p "$V/pyz/plant/deep/er" "$V/pyz/plant/tools/jre/bin"
cp "$REPO/lodestar/LODESTAR.pyz" "$V/pyz/plant/deep/er/"
cp -r "$REPO/tools/mpxj" "$V/pyz/plant/tools/mpxj"          # stands for another user's converter
cat > "$V/pyz/plant/tools/jre/bin/java" <<EOS
#!/bin/bash
echo "planted program ran as \$(/usr/bin/id -un) with args: \$*" >> "$V/pyz/PLANTED-RAN.txt"
echo 'openjdk version "21.0.1" 2023-10-17' >&2
EOS
chmod +x "$V/pyz/plant/tools/jre/bin/java"
cd /
env -u JAVA_HOME -u SF_JAVA -u LODESTAR_JAVA -u LODESTAR_MPXJ -u SF_MPXJ_HOME PATH=/nonexistent-bin \
  /root/.local/bin/python3.10 -I -S "$V/pyz_probe.py" "$V/pyz/plant/deep/er/LODESTAR.pyz"
echo "--- marker:"; /bin/cat "$V/pyz/PLANTED-RAN.txt"
/bin/rm -rf "$V/pyz/plant"
