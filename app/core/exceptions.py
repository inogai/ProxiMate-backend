from http import HTTPStatus


class ProxiMateException(Exception):
    """Base exception for ProxiMate application"""
    
    message: str
    status_code: int
    details: dict[str, str | int | float | bool]
    
    def __init__(
        self,
        message: str,
        status_code: int = HTTPStatus.INTERNAL_SERVER_ERROR,
        details: dict[str, str | int | float | bool] | None = None
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class NotFoundException(ProxiMateException):
    """Exception raised when a resource is not found"""
    
    def __init__(self, resource: str, identifier: str | int):
        super().__init__(
            message=f"{resource} with identifier {identifier} not found",
            status_code=HTTPStatus.NOT_FOUND,
            details={"resource": resource, "identifier": str(identifier)}
        )


class BadRequestException(ProxiMateException):
    """Exception raised for bad requests"""
    
    def __init__(self, message: str, details: dict[str, str | int | float | bool] | None = None):
        super().__init__(
            message=message,
            status_code=HTTPStatus.BAD_REQUEST,
            details=details
        )


class UnauthorizedException(ProxiMateException):
    """Exception raised for unauthorized access"""
    
    def __init__(self, message: str = "Unauthorized"):
        super().__init__(
            message=message,
            status_code=HTTPStatus.UNAUTHORIZED
        )


class ForbiddenException(ProxiMateException):
    """Exception raised for forbidden access"""
    
    def __init__(self, message: str = "Forbidden"):
        super().__init__(
            message=message,
            status_code=HTTPStatus.FORBIDDEN
        )


class ConflictException(ProxiMateException):
    """Exception raised for resource conflicts"""
    
    def __init__(self, message: str, details: dict[str, str | int | float | bool] | None = None):
        super().__init__(
            message=message,
            status_code=HTTPStatus.CONFLICT,
            details=details
        )