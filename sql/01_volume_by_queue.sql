-- Ticket volume by queue (the dataset's category label), largest first.
SELECT
    queue,
    COUNT(*) AS tickets,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM tickets), 1) AS pct
FROM tickets
GROUP BY queue
ORDER BY tickets DESC;
