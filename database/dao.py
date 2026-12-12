from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # TODO
    @staticmethod
    def get_all_magazzini() -> list[Magazzino]:
        cnx = DBConnect.get_connection()
        result = []
        if cnx is None:
            print("Errore di connessione al database.")
            return result

        cursor = cnx.cursor(dictionary=True)
        query = "SELECT * FROM magazzino"
        try:
            cursor.execute(query)
            for row in cursor:
                result.append(Magazzino(
                    id=row["id"],
                    nome=row["nome"],
                    citta=row["citta"],
                    superficie=row["superficie"],
                    capienza=row["capienza"],
                    attivo=bool(row["attivo"])
                ))
        except Exception as e:
            print(f"Errore durante la lettura dei magazzini: {e}")
        finally:
            cursor.close()
            cnx.close()
        return result

    @staticmethod
    def get_rotte_by_year(year: int) -> list[Rotta]:
        cnx = DBConnect.get_connection()
        result = []
        if cnx is None:
            print("Errore di connessione al database.")
            return result

        cursor = cnx.cursor(dictionary=True)
        # Filtriamo direttamente in SQL le rotte aperte fino all'anno scelto (<=)
        query = """
                SELECT *
                FROM rotta
                WHERE anno <= %s
            """
        try:
            # La tupla (year,) sostituisce in sicurezza il segnaposto %s
            cursor.execute(query, (year,))
            for row in cursor:
                result.append(Rotta(
                    id=row["id"],
                    id_magazzino1=row["id_magazzino1"],
                    id_magazzino2=row["id_magazzino2"],
                    distanza=float(row["distanza"]),  # Conversione da Decimal a float
                    tipo_strada=row["tipo_strada"],
                    durata=row["durata"],
                    anno=row["anno"]
                ))
        except Exception as e:
            print(f"Errore durante la lettura delle rotte: {e}")
        finally:
            cursor.close()
            cnx.close()
        return result