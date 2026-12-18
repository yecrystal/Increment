-- The only input relation is the verified training export.
WITH arms AS (
    SELECT assignment, count(*) AS n,
           sum(visit::INTEGER) AS visits,
           sum(conversion::INTEGER) AS purchases,
           sum(spend) AS dollars,
           count(*) FILTER (WHERE spend = 0) AS zeros,
           stddev_samp(spend) / sqrt(count(*)) AS spend_se,
           quantile_cont(spend, 0.99) AS p99,
           max(spend) AS max_spend
    FROM training
    GROUP BY assignment
)
SELECT *, visits / nullif(n, 0) AS visit_rate,
       purchases / nullif(n, 0) AS conversion_rate,
       dollars / nullif(n, 0) AS mean_spend
FROM arms
ORDER BY assignment
