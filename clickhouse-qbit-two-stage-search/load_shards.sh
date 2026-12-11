#!/bin/zsh
# Insert finished Parquet shards into ClickHouse Cloud as they appear.
# Each shard is loaded once (tracked in <dir>/loaded.txt). Stops when the
# embedding job has written <dir>/DONE and every shard is loaded.
#
# Usage: load_shards.sh <shard_dir> <table> <env_file>
set -u
dir=$1
table=$2
set -a; . "${3:A}" || exit 1; set +a
touch "$dir/loaded.txt"

load_new() {
  for f in "$dir"/part-*.parquet(N); do
    name=${f:t}
    grep -qx "$name" "$dir/loaded.txt" && continue
    if clickhouse client --host "$CLICKHOUSE_HOST" --secure --user "$CLICKHOUSE_USER" --password "$CLICKHOUSE_PASSWORD" \
        --query "INSERT INTO $table (docid, title, text, emb) FROM INFILE '$f' FORMAT Parquet" 2>"$dir/load.err"; then
      echo "$name" >> "$dir/loaded.txt"
      echo "$(date '+%H:%M:%S') loaded $name ($(wc -l < "$dir/loaded.txt" | tr -d ' ') shards)"
    else
      echo "$(date '+%H:%M:%S') FAILED $name: $(grep -v 'Unknown settings' "$dir/load.err" | head -2)"
      return 1
    fi
  done
}

while true; do
  load_new || sleep 60
  if [[ -f "$dir/DONE" ]]; then
    load_new && break
  fi
  sleep 60
done
echo "all shards loaded"
