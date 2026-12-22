from rest_framework.views import exception_handler as drf_exception_handler


def api_exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    if response is None:
        return None
    detail = response.data
    if isinstance(detail, dict) and "detail" in detail:
        message = str(detail["detail"])
        code = getattr(detail["detail"], "code", "REQUEST_ERROR")
    else:
        message = "Request validation failed." if response.status_code == 400 else "The request could not be completed."
        code = "VALIDATION_ERROR" if response.status_code == 400 else "REQUEST_ERROR"
    response.data = {"error": {"code": str(code).upper(), "message": message, "details": detail if response.status_code == 400 else None}}
    return response
