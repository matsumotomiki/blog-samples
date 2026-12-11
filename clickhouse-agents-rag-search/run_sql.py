"""Run a .sql file one statement per HTTP request, printing the time each one took."""
import re, subprocess, sys, time
sql = re.sub(r'--.*', '', open(sys.argv[1]).read())
only = sys.argv[2] if len(sys.argv) > 2 else None
for st in [s.strip() for s in sql.split(';') if s.strip()]:
    if only and only not in st:
        continue
    t = time.time()
    r = subprocess.run(['curl', '-sS', '-u', 'default:clickhouse',
                        'http://localhost:18125/?max_http_get_redirects=10&max_execution_time=3000',
                        '--data-binary', st], capture_output=True, text=True)
    print(f"[{time.time()-t:7.1f}s] {' '.join(st.split())[:80]} -> {r.stdout.strip()[:400] or 'OK'}", flush=True)
