from dataclasses import dataclass
from datetime import timedelta

@dataclass
class Rotta:
    id: int
    id_magazzino1: int
    id_magazzino2: int
    distanza: float
    tipo_strada: str
    durata: timedelta
    anno: int

    def __hash__(self):
        return hash(self.id)

    def __eq__(self, other):
        if isinstance(other, Rotta):
            return self.id == other.id
        return False