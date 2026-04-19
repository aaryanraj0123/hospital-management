from fastapi import status


class AppException(Exception):
    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code: str = "INTERNAL_ERROR"
    def __init__(self, message: str = "An unexpected error occurred") -> None:
        self.message = message
        super().__init__(message)

class NotFoundException(AppException):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = "NOT_FOUND"
    def __init__(self, message: str = "Resource not found") -> None: super().__init__(message)

class ConflictException(AppException):
    status_code = status.HTTP_409_CONFLICT
    error_code = "CONFLICT"
    def __init__(self, message: str = "Resource already exists") -> None: super().__init__(message)

class UnauthorizedException(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "UNAUTHORIZED"
    def __init__(self, message: str = "Authentication required") -> None: super().__init__(message)

class ForbiddenException(AppException):
    status_code = status.HTTP_403_FORBIDDEN
    error_code = "FORBIDDEN"
    def __init__(self, message: str = "Insufficient permissions") -> None: super().__init__(message)

class ValidationException(AppException):
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    error_code = "VALIDATION_ERROR"
    def __init__(self, message: str = "Validation failed") -> None: super().__init__(message)

class SlotUnavailableException(ConflictException):
    error_code = "SLOT_UNAVAILABLE"
    def __init__(self, message: str = "Slot is not available") -> None: super().__init__(message)

class InvalidTransitionException(ValidationException):
    error_code = "INVALID_TRANSITION"
    def __init__(self, from_s: str, to_s: str) -> None:
        super().__init__(f"Cannot transition from '{from_s}' to '{to_s}'")

class PaymentException(AppException):
    status_code = status.HTTP_402_PAYMENT_REQUIRED
    error_code = "PAYMENT_ERROR"
    def __init__(self, message: str = "Payment error") -> None: super().__init__(message)
