
from Terrain import Terrain, Case

class StrategieReseau:
    def configurer(self, t: Terrain) -> tuple[int, dict[int, tuple[int, int]], list[tuple[int, int]]]:
        return -1, {}, []

class StrategieReseauManuelle(StrategieReseau):
    def configurer(self, t: Terrain) -> tuple[int, dict[int, tuple[int, int]], list[tuple[int, int]]]:
        # TODO
        return -1, {}, []

class StrategieReseauAuto(StrategieReseau):
    def configurer(self, t: Terrain) -> tuple[int, dict[int, tuple[int, int]], list[tuple[int, int]]]:
        entree = None
        for i, ligne in enumerate(t.cases):
            for j, case in enumerate(ligne):
                if case == Case.ENTREE:
                    entree = (i, j)
                    break
            if entree is not None:
                break

        if entree is None:
            return -1, {}, []

        noeuds: dict[int, tuple[int, int]] = {}
        coord_vers_id: dict[tuple[int, int], int] = {}
        arcs_set: set[tuple[int, int]] = set()
        prochain_id = 0

        def obtenir_ou_creer_noeud(coord: tuple[int, int]) -> int:
            nonlocal prochain_id
            if coord not in coord_vers_id:
                coord_vers_id[coord] = prochain_id
                noeuds[prochain_id] = coord
                prochain_id += 1
            return coord_vers_id[coord]

        def ajouter_connexion(c1: tuple[int, int], c2: tuple[int, int]) -> None:
            if c1 == c2:
                return
            id1 = obtenir_ou_creer_noeud(c1)
            id2 = obtenir_ou_creer_noeud(c2)
            a, b = (id1, id2) if id1 < id2 else (id2, id1)
            arcs_set.add((a, b))

        noeud_entree = obtenir_ou_creer_noeud(entree)

        for client in t.get_clients():
            r_courant, c_courant = entree
            r_cible, c_cible = client

            pas_r = 1 if r_cible >= r_courant else -1
            for r in range(r_courant + pas_r, r_cible + pas_r, pas_r):
                prochaine = (r, c_courant)
                ajouter_connexion((r_courant, c_courant), prochaine)
                r_courant = r

            pas_c = 1 if c_cible >= c_courant else -1
            for c in range(c_courant + pas_c, c_cible + pas_c, pas_c):
                prochaine = (r_courant, c)
                ajouter_connexion((r_courant, c_courant), prochaine)
                c_courant = c

        return noeud_entree, noeuds, sorted(arcs_set)

