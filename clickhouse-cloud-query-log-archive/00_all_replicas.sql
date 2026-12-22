SELECT
    hostname,
    min(event_time) AS oldest,
    max(event_time) AS newest,
    count() AS events
FROM clusterAllReplicas('default', merge('system', '^query_log'))
WHERE event_date >= today() - 30
GROUP BY hostname
ORDER BY hostname;
