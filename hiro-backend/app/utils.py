from fastapi.responses import JSONResponse


def envelope(success: bool, status_code: int, message: str, data=None):
    """Wraps every API response in the standard shape:
    { "success": bool, "status": int, "message": str, "data": ... }
    """
    return JSONResponse(
        status_code=status_code,
        content={
            "success": success,
            "status": status_code,
            "message": message,
            "data": data,
        },
    )
