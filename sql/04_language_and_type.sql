-- Language and ticket-type mix. Only English tickets go into the test set.
SELECT
    language,
    type,
    COUNT(*) AS tickets
FROM tickets
GROUP BY language, type
ORDER BY language, tickets DESC;
