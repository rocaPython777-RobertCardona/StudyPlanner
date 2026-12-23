from dataclasses import dataclass


# @dataclass  nos permite constructor _init_ inicilizador
# de la instancia no sea necesario crearlo
@dataclass
class User:
    username: str
    password_hash: str
    id: int | None = None
    is_active: bool = True
