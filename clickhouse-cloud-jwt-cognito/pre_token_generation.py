RESOURCE_SERVER_ID = "clickhouse"


def handler(event, context):
    # マシン間認証（client credentials）のトークンだけを書き換える
    if event["triggerSource"] != "TokenGeneration_ClientCredentials":
        return event

    # スコープ "clickhouse/jwt_reader" から、ロール名 "jwt_reader" を取り出す
    prefix = RESOURCE_SERVER_ID + "/"
    scopes = event["request"].get("scopes") or []
    roles = sorted(s[len(prefix):] for s in scopes if s.startswith(prefix))

    event["response"] = {
        "claimsAndScopeOverrideDetails": {
            "accessTokenGeneration": {
                "claimsToAddOrOverride": {
                    "aud": event["callerContext"]["clientId"],
                    "clickhouse:roles": roles,
                }
            }
        }
    }
    return event
