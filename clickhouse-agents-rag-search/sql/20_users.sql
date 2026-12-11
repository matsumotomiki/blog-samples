-- A read-only user: what an agent's SQL tool should run as.
CREATE USER IF NOT EXISTS rag_reader IDENTIFIED BY 'rag_reader' SETTINGS readonly = 1;
GRANT SELECT ON default.* TO rag_reader;
-- Needed only when the agent embeds the question in SQL with aiEmbed (approach B).
-- Without it: "Not enough privileges ... NAMED COLLECTION ON local_embed".
GRANT NAMED COLLECTION ON local_embed TO rag_reader;
