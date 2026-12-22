INSERT INTO audit.query_log_archive
SELECT
    hostname, event_time, event_time_microseconds,
    toString(type) AS type,
    user, initial_user, query_id, initial_query_id,
    address, initial_address, query, query_kind,
    databases, tables, query_duration_ms,
    read_rows, written_rows, exception_code, exception
FROM clusterAllReplicas('default', merge('system', '^query_log'))
WHERE is_initial_query = 1
  AND event_time < now() - INTERVAL 1 MINUTE
  AND (hostname, query_id, toString(type), event_time_microseconds) GLOBAL NOT IN
      (SELECT hostname, query_id, type, event_time_microseconds
       FROM audit.query_log_archive);
