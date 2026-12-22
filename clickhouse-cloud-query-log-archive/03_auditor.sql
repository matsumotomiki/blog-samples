CREATE ROLE query_log_auditor;
GRANT SELECT ON audit.query_log_archive TO query_log_auditor;
GRANT query_log_auditor TO auditor_user;
