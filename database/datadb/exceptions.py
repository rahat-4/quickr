class ConnectionException(Exception):
    __default_message__ = "Invalid credentials"

    def __init__(self, message: str = None):
        if message and not isinstance(message, str):
            raise ValueError("Message should be string.")
        super().__init__()
        self.message = message or self.__default_message__


class InvalidCredential(ConnectionException):
    __default_message__ = "Invalid credentials"


class InvalidAddress(Exception):
    __default_message__ = "Invalid address"


class InvalidPort(Exception):
    __default_message__ = "Invalid port"


class InvalidDialect(Exception):
    __default_message__ = "Invalid dialect"


class InvalidDatabase(Exception):
    __default_message__ = "Invalid database"
