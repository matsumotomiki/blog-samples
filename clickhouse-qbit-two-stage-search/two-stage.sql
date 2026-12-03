-- 2 段階の検索: QBit の 4 ビットで候補を 200 件に絞り、元の精度で並べ直す。
-- {q:Array(Float32)} には質問のベクトルを渡す。
SELECT docid, title
FROM vec.miracl_ja
WHERE (article_id, passage_no) IN
(
    SELECT article_id, passage_no
    FROM vec.miracl_ja
    ORDER BY cosineDistanceTransposed(emb_qbit, {q:Array(Float32)}, 4)
    LIMIT 200
)
ORDER BY cosineDistance(emb, {q:Array(Float32)})
LIMIT 10;
