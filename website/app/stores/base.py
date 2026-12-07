from abc import ABC, abstractmethod


class Store(ABC):
    backend: str

    @abstractmethod
    def add_message(self, id: str, created_at: int, name: str, email: str, body: str) -> None: ...

    @abstractmethod
    def all_messages(self) -> list[dict]: ...
