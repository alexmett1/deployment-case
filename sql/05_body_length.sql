-- Body length in characters by language. Drives the token estimate for the classifier.
SELECT
    language,
    COUNT(*) AS tickets,
    CAST(ROUND(AVG(LENGTH(body))) AS INTEGER) AS avg_chars,
    MIN(LENGTH(body)) AS min_chars,
    MAX(LENGTH(body)) AS max_chars
FROM tickets
GROUP BY language
ORDER BY tickets DESC;
