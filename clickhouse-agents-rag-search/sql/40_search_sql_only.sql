-- Approach B: the agent writes this SQL itself. The question is embedded inside the query.
WITH (SELECT aiEmbed({q:String}, 'paraphrase-multilingual-mpnet-base-v2')) AS query_vector
SELECT passage_id, title, substringUTF8(text, 1, 60) AS text,
       round(cosineDistance(embedding, query_vector), 4) AS distance
FROM passages
ORDER BY distance
LIMIT 5
FORMAT TSV
