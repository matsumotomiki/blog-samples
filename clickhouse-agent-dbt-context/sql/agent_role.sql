-- エージェント用のロール。整備済みの層だけを読めるようにし、暴走するクエリを止める。
CREATE ROLE IF NOT EXISTS agent_role;

GRANT SELECT ON shop_marts.* TO agent_role;
GRANT SELECT ON shop_dds.* TO agent_role;
-- 列の調べ方（system.columns）と、データがあるかの検索（system.tables）に使う
GRANT SELECT ON system.columns TO agent_role;
GRANT SELECT ON system.tables TO agent_role;

ALTER ROLE agent_role SETTINGS
    readonly = 1,
    max_execution_time = 30,
    max_memory_usage = 2000000000,
    max_rows_to_read = 100000000,
    max_bytes_to_read = 5000000000,
    max_threads = 4;

-- xxx はパスワードに置き換える
CREATE USER IF NOT EXISTS agent_user IDENTIFIED BY 'xxx' DEFAULT ROLE agent_role;
GRANT agent_role TO agent_user;
