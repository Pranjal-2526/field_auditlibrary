class AuditTrailError(Exception):
    """Domain exception carrying a stable, localisable error code."""

    def __init__(self, code: str):
        self.code = code
        super().__init__(code)
