-- Int8 の QBit を使う 2 段階の検索: 2 ビットで候補を 200 件に絞り、元の精度で並べ直す。
-- 質問のベクトルにも、列と同じ回転（シード 42）をかける。
SELECT docid, title
FROM vec.miracl_ja
WHERE (article_id, passage_no) IN
(
    SELECT article_id, passage_no
    FROM vec.miracl_ja
    ORDER BY cosineDistanceTransposedQuantized(emb_q8, randomHadamardTransform({q:Array(Float32)}, 42), 2)
    LIMIT 200
)
ORDER BY cosineDistance(emb, {q:Array(Float32)})
LIMIT 10;
