CREATE TABLE audit.query_log_archive_refresh AS audit.query_log_archive;

CREATE MATERIALIZED VIEW audit.query_log_archive_refresh_mv
REFRESH EVERY 1 MINUTE APPEND
TO audit.query_log_archive_refresh
AS
SELECT
    hostname, event_time, event_time_microseconds,
    toString(type) AS type,
    user, initial_user, query_id, initial_query_id,
    address, initial_address, query, query_kind,
    databases, tables, query_duration_ms,
    read_rows, written_rows, exception_code, exception
FROM clusterAllReplicas('default', merge('system', '^query_log'))
WHERE is_initial_query = 1
  AND event_time_microseconds >
      (SELECT max(event_time_microseconds) FROM audit.query_log_archive_refresh)
  AND event_time_microseconds <= now64(6) - INTERVAL 1 MINUTE;
