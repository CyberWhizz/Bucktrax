from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    # Now add generic message to the 404
    if response is not None and response.status_code == 404:
        response.data['detail'] = "Not found."

    return response