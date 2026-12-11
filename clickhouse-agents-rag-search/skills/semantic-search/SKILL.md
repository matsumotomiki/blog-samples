---
name: semantic-search
description: Finds passages in the ClickHouse knowledge base (table default.passages) by meaning, using vector search in SQL. Use when the user asks a natural-language question whose answer is in document text rather than in numbers to aggregate.
always-apply: false
user-invocable: true
---

When the user asks a question that should be answered from document text:

1. Run this query, replacing only the question text. Keep the model name exactly as written:
   the documents were embedded with it, and a different model returns meaningless distances.

   ```sql
   WITH (SELECT aiEmbed('<the user question>', 'paraphrase-multilingual-mpnet-base-v2')) AS query_vector
   SELECT passage_id, title, text,
          round(cosineDistance(embedding, query_vector), 4) AS distance
   FROM default.passages
   ORDER BY distance
   LIMIT 5
   ```

2. Keep `aiEmbed` inside the scalar subquery in the `WITH` clause. Do not call it directly
   inside `cosineDistance`: that calls the embedding API once per block of rows.

3. Never select the `embedding` column or the query vector in the output.

4. Answer only from the returned passages. Cite `title` and `passage_id` for each fact.
   If no passage answers the question, say so instead of answering from memory.

5. If the question also needs exact terms (names, codes, numbers), add a filter such as
   `WHERE hasAllTokens(text, ['<term>'])` only when the table has a text index.
