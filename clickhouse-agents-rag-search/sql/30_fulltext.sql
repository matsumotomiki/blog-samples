-- Retrieval without embeddings: a text index over the passage body.
-- Japanese has no spaces between words, so the index uses 2-character ngrams.
CREATE TABLE IF NOT EXISTS passages_fts
(
    passage_id String,
    title String,
    text String,
    INDEX idx_text text TYPE text(tokenizer = ngrams(2))
)
ENGINE = MergeTree ORDER BY passage_id;

INSERT INTO passages_fts SELECT passage_id, any(title), any(text) FROM jqara_raw GROUP BY passage_id;
