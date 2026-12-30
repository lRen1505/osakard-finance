from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute


class ProfileRoute(APIRoute):
    """Keep financial inputs out of validation responses and HTTP caches."""

    def get_route_handler(self):
        handle = super().get_route_handler()

        async def private_response(request: Request):
            try:
                response = await handle(request)
            except RequestValidationError:
                # Even the validator's location can contain arbitrary submitted keys.
                response = JSONResponse(status_code=422, content={"detail": [{
                    "loc": ["body"], "msg": "Invalid financial profile", "type": "value_error",
                }]})
            except HTTPException as exc:
                exc.headers = {**(exc.headers or {}), "Cache-Control": "no-store"}
                raise
            response.headers["Cache-Control"] = "no-store"
            return response

        return private_response
