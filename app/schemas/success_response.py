from .base_response import BaseResponse


class SuccessResponse[T](BaseResponse):
    """Success response: BaseResponse's message and status_code, plus the data.

    Generic over the data type, like a Dart class `SuccessResponse<T>`:
    SuccessResponse[UserPublic] is a success whose `data` is a UserPublic.
    """

    data: T
