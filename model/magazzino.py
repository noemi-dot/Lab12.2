from dataclasses import dataclass

@dataclass
class Magazzino:
    id: int
    nome: str
    citta: str
    superficie: int
    capienza: int
    attivo: bool

    # FONDAMENTALE PER NETWORKX:
    # Un grafo NetworkX usa dei dizionari interni per memorizzare nodi e archi.
    # In Python, per essere inserito in un dizionario/set, un oggetto deve essere "hashable".
    # Poiché 'id' è la chiave primaria univoca nel DB, usiamo hash(self.id).
    def __hash__(self):
        return hash(self.id)

    # Due oggetti Magazzino rappresentano lo stesso nodo se hanno lo stesso id.
    def __eq__(self, other):
        if isinstance(other, Magazzino):
            return self.id == other.id
        return False

    # Definisce come viene stampato l'oggetto nell'interfaccia grafica (es. "[1] Magazzino Alfa (Sassoalto)")
    def __str__(self):
        return f"[{self.id}] {self.nome} ({self.citta})"