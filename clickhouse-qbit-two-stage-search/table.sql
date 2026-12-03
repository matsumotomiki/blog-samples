-- 検証に使ったテーブル。emb は通常の配列、emb_qbit は QBit、emb_q8 は Int8 に量子化した QBit。
CREATE TABLE vec.miracl_ja
(
    docid String,
    article_id UInt32 DEFAULT toUInt32(splitByChar('#', docid)[1]),
    passage_no UInt16 DEFAULT toUInt16(splitByChar('#', docid)[2]),
    title String,
    text String,
    emb Array(Float32) CODEC(NONE),
    emb_qbit QBit(Float32, 768) DEFAULT emb,
    emb_q8 QBit(Int8, 768) DEFAULT quantizeBFloat16ToInt8(CAST(arrayMap(x -> x * sqrt(768),
        randomHadamardTransform(emb, 42)) AS Array(BFloat16))),
    CONSTRAINT emb_dim CHECK length(emb) = 768
)
ENGINE = MergeTree
ORDER BY (article_id, passage_no);
