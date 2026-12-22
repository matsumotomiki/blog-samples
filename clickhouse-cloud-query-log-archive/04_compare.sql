SELECT
    hostname,
    s.events AS source_events,
    a.events AS archive_events,
    s.events - a.events AS missing
FROM
(
    SELECT hostname, count() AS events
    FROM clusterAllReplicas('default', merge('system', '^query_log'))
    WHERE is_initial_query = 1
      AND event_date >= today() - 1
      AND event_time >= now() - INTERVAL 1 HOUR
      AND event_time < now() - INTERVAL 1 MINUTE
    GROUP BY hostname
) AS s
LEFT JOIN
(
    SELECT hostname, count() AS events
    FROM audit.query_log_archive
    WHERE event_time >= now() - INTERVAL 1 HOUR
      AND event_time < now() - INTERVAL 1 MINUTE
    GROUP BY hostname
) AS a USING (hostname)
ORDER BY hostname;
