import httpx

url = "http://127.0.0.1:8001/mcp"

try:
    with httpx.Client(trust_env=False, timeout=15) as client:
        response = client.post(
        url,
        headers={
            "Accept": "application/json, text/event-stream",
            "Content-Type": "application/json",
            "MCP-Protocol-Version": "2025-03-26",
        },
        json={
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-03-26",
                "capabilities": {},
                "clientInfo": {
                    "name": "diagnostic-client",
                    "version": "1.0"
                }
            }
        },
        timeout=15
    )

    print("HTTP status:", response.status_code)
    print("Headers:", dict(response.headers))
    print("Response body:")
    print(response.text)

except Exception as error:
    print(type(error).__name__, error)
