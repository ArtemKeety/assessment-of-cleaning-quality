from fastapi import Request


async def get_header_data(request: Request) -> str:
    return request.headers.get("User-Agent")


def client_ip(request: Request) -> str:
    """Client IP for rate limits / logs. Prefers proxy headers from nginx."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip.strip()
    if request.client:
        return request.client.host
    return "unknown"


async def user_address(request: Request) -> str:
    ua = request.headers.get("User-Agent") or ""
    ip = client_ip(request)
    if request.headers.get("X-Forwarded-For") or request.headers.get("X-Real-IP"):
        return f"{ip}:{ua}"
    port = request.client.port if request.client else 0
    return f"{ip}:{port}:{ua}"
