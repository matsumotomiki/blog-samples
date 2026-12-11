-- Credentials for the embedding provider.
-- Local test: an OpenAI-compatible server on the host, no API key.
-- OpenAI:     endpoint = 'https://api.openai.com/v1/embeddings', api_key = 'sk-...'
CREATE NAMED COLLECTION IF NOT EXISTS local_embed AS
    provider = 'openai',
    endpoint = 'http://host.docker.internal:8089/v1/embeddings';

-- The embedding is computed by ClickHouse on INSERT: the application only sends text.
CREATE TABLE IF NOT EXISTS docs
(
    id UInt32,
    body String,
    embedding Array(Float32) MATERIALIZED aiEmbed(body, 'paraphrase-multilingual-mpnet-base-v2')
)
ENGINE = MergeTree ORDER BY id;
