"""The private API currently accepts no request bodies or cross-origin GUI traffic."""

from starlette.responses import JSONResponse


class LocalBoundary:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        headers = dict(scope["headers"])
        error = None
        try:
            if int(headers.get(b"content-length", b"0")) != 0 or b"transfer-encoding" in headers:
                error = (413, "Request bodies are not accepted")
        except ValueError:
            error = (400, "Invalid request")
        if len(headers.get(b"authorization", b"")) > 1024:
            error = (401, "Unauthorized")
        if scope.get("query_string"):
            error = (422, "Unexpected query parameters")
        if headers.get(b"origin") not in {None, b"http://127.0.0.1:8765", b"http://localhost:8765"}:
            error = (403, "Origin not allowed")
        if error:
            return await JSONResponse({"error": {"message": error[1]}}, status_code=error[0])(
                scope, receive, send
            )

        async def secure_send(message):
            if message["type"] == "http.response.start":
                message["headers"] = list(message.get("headers", [])) + [
                    (b"cache-control", b"no-store"),
                    (b"x-content-type-options", b"nosniff"),
                    (b"content-security-policy", b"default-src 'none'; frame-ancestors 'none'"),
                ]
            await send(message)

        await self.app(scope, receive, secure_send)
