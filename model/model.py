import networkx as nx
import copy
from database.dao import DAO
from model.magazzino import Magazzino

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        self.G = nx.Graph()
        self._magazzini_list = DAO.get_all_magazzini()
        self._id_map: dict[int, Magazzino] = {m.id: m for m in self._magazzini_list}

        # Attributi per la ricerca ricorsiva
        self._best_path = []
        self._best_weight = float("inf")

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        # TODO
        self.G.clear()
        rotte = DAO.get_rotte_by_year(year)

        fattori = {
            "autostrada": 1.0,
            "statale": 1.5,
            "sterrata": 2.0
        }

        for r in rotte:
            u = self._id_map.get(r.id_magazzino1)
            v = self._id_map.get(r.id_magazzino2)
            if u is not None and v is not None:
                fattore = fattori.get(r.tipo_strada, 1.0)
                peso = r.distanza * fattore
                # Aggiungendo l'arco, NetworkX aggiunge automaticamente solo i nodi collegati
                # La traccia dice: "I nodi rappresentano i magazzini collegati da almeno una rotta fino all'anno selezionato".
                # Non facciamo self.G.add_nodes_from(self._magazzini_list) perché includerebbe magazzini isolati!
                # Chiamando solo add_edge(u, v), NetworkX aggiunge automaticamente SOLO i nodi u e v effettivamente collegati.
                self.G.add_edge(u, v, weight=peso)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO
        if self.G.number_of_edges() == 0:
            return None, None

        pesi = [data["weight"] for _, _, data in self.G.edges(data=True)]
        return min(pesi), max(pesi)

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO
        minori = 0
        maggiori = 0
        for _, _, data in self.G.edges(data=True):
            w = data["weight"]
            if w < soglia:
                minori += 1
            elif w > soglia:
                maggiori += 1
        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO
    #  METODO 1: ALGORITMO RICORSIVO
    def get_cammino_minimo_ricorsivo(self, soglia: float) -> list[tuple[Magazzino, Magazzino, float]]:
        """
        Cerca il cammino semplice di peso minimo composto da almeno 2 archi (3 nodi)
        in cui tutti gli archi hanno peso > soglia.
        Restituisce la lista di archi [(u, v, peso), ...] oppure [] se non esiste.
        """
        self._best_path = []
        self._best_weight = float("inf")

        for nodo_partenza in self.G.nodes():
            self._ricorsione([nodo_partenza], 0.0, soglia)

        if not self._best_path:
            return []

        # Converte la lista di nodi in lista di archi (u, v, peso)
        archi_risultato = []
        for i in range(len(self._best_path) - 1):
            u = self._best_path[i]
            v = self._best_path[i + 1]
            peso = self.G[u][v]["weight"]
            archi_risultato.append((u, v, peso))

        return archi_risultato

    def _ricorsione(self, parziale: list[Magazzino], peso_corrente: float, soglia: float):
        # Pruning: se il peso attuale supera già il miglior risultato trovato, interrompi
        if peso_corrente >= self._best_weight:
            return

        # Condizione di validità: almeno 2 archi -> almeno 3 nodi
        if len(parziale) >= 3:
            self._best_weight = peso_corrente
            self._best_path = copy.deepcopy(parziale)
            # Nota: poiché tutti i pesi sono positivi (> soglia > 0), aggiungere altri
            # archi aumenterebbe sempre il peso_corrente, quindi possiamo anche fare return qui!
            return

        ultimo_nodo = parziale[-1]
        for vicino in self.G.neighbors(ultimo_nodo):
            if vicino not in parziale:
                peso_arco = self.G[ultimo_nodo][vicino]["weight"]
                if peso_arco > soglia:
                    parziale.append(vicino)
                    self._ricorsione(parziale, peso_corrente + peso_arco, soglia)
                    parziale.pop()

    # METODO 2: NETWORKX (ALL PAIRS DIJKSTRA)

    def get_cammino_minimo_nx(self, soglia: float) -> list[tuple[Magazzino, Magazzino, float]]:
        """
        Implementazione alternativa tramite metodi NetworkX per confronto e verifica.
        """
        # 1. Costruisce un sottografo con i soli archi aventi peso > soglia
        G_filtrato = nx.Graph()
        for u, v, data in self.G.edges(data=True):
            if data["weight"] > soglia:
                G_filtrato.add_edge(u, v, weight=data["weight"])

        if G_filtrato.number_of_edges() < 2:
            return []

        best_path = []
        best_weight = float("inf")

        # 2. Calcola i cammini minimi tra tutte le coppie di nodi
        for source, (distances, paths) in nx.all_pairs_dijkstra(G_filtrato, weight="weight"):
            for target, path in paths.items():
                # Almeno 2 archi -> almeno 3 nodi
                if len(path) >= 3:
                    dist = distances[target]
                    if dist < best_weight:
                        best_weight = dist
                        best_path = path

        if not best_path:
            return []

        archi_risultato = []
        for i in range(len(best_path) - 1):
            u = best_path[i]
            v = best_path[i + 1]
            peso = G_filtrato[u][v]["weight"]
            archi_risultato.append((u, v, peso))

        return archi_risultato
