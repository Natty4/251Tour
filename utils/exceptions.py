"""Custom exception handling for the API."""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """Custom exception handler with structured error responses."""
    response = exception_handler(exc, context)

    if response is not None:
        # Structure the error response
        if isinstance(response.data, dict):
            errors = []
            for field, messages in response.data.items():
                if isinstance(messages, list):
                    for message in messages:
                        errors.append({"field": field, "message": str(message)})
                else:
                    errors.append({"field": field, "message": str(messages)})
            response.data = {"errors": errors, "status_code": response.status_code}
        else:
            response.data = {
                "errors": [{"message": str(response.data)}],
                "status_code": response.status_code
            }
    else:
        # Handle unexpected errors
        response = Response(
            {"errors": [{"message": "An unexpected error occurred."}], "status_code": 500},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    return response
