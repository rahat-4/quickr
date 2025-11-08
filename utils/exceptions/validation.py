class ValidationError(Exception):
    def __init__(self, message):
        super().__init__()
        match message.__class__.__name__:
            case "str":
                self.str_error = message
            case "list":
                self.list_error = [
                    (
                        ValidationError(e).errors
                        if not isinstance(e, ValidationError)
                        else e
                    )
                    for e in message
                ]
            case "dict":
                self.dict_error = {
                    key: (
                        ValidationError(value).errors
                        if not isinstance(value, ValidationError)
                        else value
                    )
                    for key, value in message.items()
                }
            case "ValidationError":
                self.validation_error = message.errors
            case "Exception":
                self.exception_error = str(message)

    @property
    def errors(self):
        error_types = ["str", "list", "dict", "validation", "exception"]
        for etype in error_types:
            if hasattr(self, etype + "_error"):
                return getattr(self, etype + "_error")
