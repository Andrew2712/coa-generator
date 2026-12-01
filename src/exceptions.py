class CoAError(Exception):
    """Base error suitable for display to an application user."""


class WorkbookValidationError(CoAError):
    """Workbook is valid Excel but cannot be interpreted safely."""


class TemplateError(CoAError):
    """The configured certificate template is missing or incompatible."""
