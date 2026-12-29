"""Errors returned by the Portabyte API or upload gateway."""

from typing import Optional


class PortabyteError(Exception):
    """A failed Portabyte request.

    ``status`` is 0 for network or response parsing errors. ``request_id`` is
    available when the server returns one and can help support trace a request.
    """

    def __init__(
        self,
        message: str,
        status: int = 0,
        code: str = "request_failed",
        request_id: Optional[str] = None,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.request_id = request_id


class UploadProcessingError(PortabyteError):
    """An upload is still being published after the confirmation deadline.

    The file is safe: call ``files.confirm(error.asset_id)`` again later.
    """

    def __init__(self, asset_id: str) -> None:
        super().__init__(
            f"Upload {asset_id} is still processing. "
            "Call files.confirm() again to keep waiting.",
            202,
            "upload_processing",
        )
        self.asset_id = asset_id
