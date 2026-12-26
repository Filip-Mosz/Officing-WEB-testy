class WorkspaceError(Exception):
    """Base exception for WorkspaceService."""


class WorkspaceNotFoundError(WorkspaceError):
    pass


class WorkspaceValidationError(WorkspaceError):
    pass


class WorkspacePermissionError(WorkspaceError):
    pass


class WorkspaceAlreadyExistsError(WorkspaceError):
    pass


class WorkspaceUnavailableError(WorkspaceError):
    pass