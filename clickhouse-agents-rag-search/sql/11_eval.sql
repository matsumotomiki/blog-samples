-- Search quality against the JQaRA relevance labels.
-- Every question is searched against all passages (exact search), top 10 kept.
WITH
ranked AS
(
    SELECT q.q_id AS q_id, p.passage_id AS passage_id,
           row_number() OVER (PARTITION BY q.q_id ORDER BY cosineDistance(q.embedding, p.embedding)) AS rnk
    FROM questions AS q CROSS JOIN passages AS p
    QUALIFY rnk <= 10
),
hits AS
(
    SELECT r.q_id AS q_id, r.rnk AS rnk, ifNull(l.label, 0) AS label
    FROM ranked AS r LEFT JOIN qrels AS l ON l.q_id = r.q_id AND l.passage_id = r.passage_id
),
per_query AS
(
    SELECT h.q_id AS q_id,
           sum(label) AS found,
           sum(label / log2(rnk + 1)) AS dcg,
           minIf(rnk, label = 1) AS first_hit,
           any(pos.positives) AS positives
    FROM hits AS h
    INNER JOIN (SELECT q_id, sum(label) AS positives FROM qrels GROUP BY q_id) AS pos ON pos.q_id = h.q_id
    GROUP BY h.q_id
)
SELECT
    count() AS questions,
    round(avg(found > 0), 3) AS hit_at_10,
    round(avg(first_hit = 1), 3) AS hit_at_1,
    round(avg(if(found > 0, 1 / first_hit, 0)), 3) AS mrr_at_10,
    round(avg(dcg / arraySum(arrayMap(i -> 1 / log2(i + 1), range(1, toUInt32(least(positives, 10)) + 1)))), 3) AS ndcg_at_10,
    round(avg(found / least(positives, 10)), 3) AS recall_at_10
FROM per_query
FORMAT Vertical;
