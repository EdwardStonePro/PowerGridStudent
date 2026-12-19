
from Terrain import Terrain, Case, voisins
from StrategieReseau import StrategieReseau, StrategieReseauAuto

class Reseau:
    def __init__(self):
        self.strat = StrategieReseauAuto()
        self.noeuds = {}
        self.arcs = []

        self.noeud_entree = -1

    def definir_entree(self, n: int) -> None:
        if n in self.noeuds.keys():
            self.noeud_entree = n
        else:
            self.noeud_entree = -1

    def ajouter_noeud(self, n: int, coords: tuple[int, int]):
        if type(n) is not int or n < 0:
            return
        if n not in self.noeuds and coords not in self.noeuds.values():
            self.noeuds[n] = coords

    def ajouter_arc(self, n1: int, n2: int) -> None:
        if n1 not in self.noeuds or n2 not in self.noeuds:
            return
        arc = min(n1, n2), max(n1, n2)
        if voisins(self.noeuds[n1], self.noeuds[n2]) and arc not in self.arcs:
            self.arcs.append(arc)

    def set_strategie(self, strat: StrategieReseau):
        self.strat = strat

    def valider_reseau(self) -> bool:
        if not self.noeuds or self.noeud_entree not in self.noeuds:
            return False

        if len(set(self.noeuds.values())) != len(self.noeuds):
            return False
        adj = {cle: set() for cle in self.noeuds}
        for n1, n2 in self.arcs:
            if n1 not in adj or n2 not in adj or n2 in adj[n1]:
                return False
            if not voisins(self.noeuds[n1], self.noeuds[n2]):
                return False
            adj[n1].add(n2)
            adj[n2].add(n1)

        visites = {self.noeud_entree}
        file = [self.noeud_entree]

        while file:
            courant = file.pop()
            for voisin in adj[courant]:
                if voisin not in visites:
                    visites.add(voisin)
                    file.append(voisin)

        return len(visites) == len(self.noeuds)

    def valider_distribution(self, t: Terrain) -> bool:
        if not self.valider_reseau():
            return False

        coords_noeuds = set(self.noeuds.values())
        for i, j in coords_noeuds:
            if not (0 <= i < len(t.cases) and 0 <= j < len(t[i])):
                return False
        entries = [(i, j) for i, row in enumerate(t.cases)
                   for j, cell in enumerate(row) if cell == Case.ENTREE]
        return entries == [self.noeuds[self.noeud_entree]] and coords_noeuds.issuperset(t.get_clients())

    def configurer(self, t: Terrain):
        self.noeud_entree, self.noeuds, self.arcs  = self.strat.configurer(t)

    def afficher(self) -> None:
        print(f"noeud d'entree : {self.noeud_entree}")
        print("noeuds :")
        for cle, coords in self.noeuds.items():
            print(f"  - {cle} : {coords}")
        print("arcs :")
        for arc in self.arcs:
            print(f"  - {arc}")

    def afficher_avec_terrain(self, t: Terrain) -> None:
        symbols = {Case.OBSTACLE: "X", Case.VIDE: "~", Case.CLIENT: "C", Case.ENTREE: "E"}
        positions = set(self.noeuds.values())
        for i, row in enumerate(t.cases):
            line = []
            for j, cell in enumerate(row):
                symbol = symbols[cell]
                if (i, j) in positions:
                    if cell == Case.OBSTACLE:
                        symbol = "T"
                    elif cell == Case.VIDE:
                        symbol = "+"
                line.append(symbol)
            print("".join(line))

    def calculer_cout(self, t: Terrain) -> float:
        cout = 1.5 * len(self.arcs)
        for i, j in self.noeuds.values():
            cout += 2 if t[i][j] == Case.OBSTACLE else 1
        return cout
