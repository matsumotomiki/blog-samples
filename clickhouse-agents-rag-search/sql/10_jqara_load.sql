-- JQaRA (hotchpotch/JQaRA, test split): Japanese questions, 100 candidate passages each,
-- with relevance labels. 100 questions -> about 10,000 passages.
-- Run with: --max_http_get_redirects 10
CREATE TABLE IF NOT EXISTS jqara_raw
(
    q_id String, question String, passage_id String, title String, text String, label UInt8
)
ENGINE = MergeTree ORDER BY (q_id, passage_id);

INSERT INTO jqara_raw
SELECT q_id, question, passage_row_id, title, text, label
FROM url('https://huggingface.co/api/datasets/hotchpotch/JQaRA/parquet/default/test/0.parquet', Parquet)
WHERE q_id IN
(
    SELECT DISTINCT q_id
    FROM url('https://huggingface.co/api/datasets/hotchpotch/JQaRA/parquet/default/test/0.parquet', Parquet)
    ORDER BY q_id LIMIT 100
);

-- Text in, vector out: ClickHouse calls the embedding API during the INSERT.
CREATE TABLE IF NOT EXISTS passages
(
    passage_id String,
    title String,
    text String,
    embedding Array(Float32) MATERIALIZED aiEmbed(concat(title, ' ', text), 'paraphrase-multilingual-mpnet-base-v2')
)
ENGINE = MergeTree ORDER BY passage_id;

CREATE TABLE IF NOT EXISTS questions
(
    q_id String,
    question String,
    embedding Array(Float32) MATERIALIZED aiEmbed(question, 'paraphrase-multilingual-mpnet-base-v2')
)
ENGINE = MergeTree ORDER BY q_id;

-- Relevance labels: the ground truth for search quality.
CREATE TABLE IF NOT EXISTS qrels
(
    q_id String, passage_id String, label UInt8
)
ENGINE = MergeTree ORDER BY (q_id, passage_id);

INSERT INTO qrels SELECT q_id, passage_id, max(label) FROM jqara_raw GROUP BY q_id, passage_id;
INSERT INTO questions (q_id, question) SELECT DISTINCT q_id, question FROM jqara_raw;
INSERT INTO passages (passage_id, title, text) SELECT passage_id, any(title), any(text) FROM jqara_raw GROUP BY passage_id;
