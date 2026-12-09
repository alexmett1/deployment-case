-- Queue by priority: where the high-priority work lands.
SELECT
    queue,
    SUM(priority = 'high') AS high,
    SUM(priority = 'medium') AS medium,
    SUM(priority = 'low') AS low,
    ROUND(100.0 * SUM(priority = 'high') / COUNT(*), 1) AS high_pct
FROM tickets
GROUP BY queue
ORDER BY high DESC;
