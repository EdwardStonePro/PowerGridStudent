
from enum import Enum

class Case(Enum):
    VIDE = 0
    OBSTACLE = 1
    CLIENT = 2
    ENTREE = 4

class Terrain:
    def __init__(self):
        self.largeur = 0
        self.hauteur = 0
        self.cases = []
        self.entree = (-1, -1)

    def charger(self, fichier):
        self.cases.clear()
        self.entree = (-1, -1)
        with open(fichier, "r") as f:
            ligne_max = 0
            y = 0
            for ligne in f:
                ligne = ligne.rstrip("\n")
                ligne_cases = []
                n = 0
                for c in ligne:
                    if c == " ":
                        ligne_cases.append(Case.OBSTACLE)
                    elif c == "C":
                        ligne_cases.append(Case.CLIENT)
                    elif c == "~":
                        ligne_cases.append(Case.VIDE)
                    elif c == "E":
                        ligne_cases.append(Case.ENTREE)
                        self.entree = (n,y)
                    else:
                        ligne_cases.append(Case.OBSTACLE)
                    n += 1
                self.cases.append(ligne_cases)
                y += 1 
                
                if ligne_max < n:
                    ligne_max = n
        for i, l in enumerate(self.cases):
            while len(l) < ligne_max:
                self.cases[i].append(Case.OBSTACLE)
        self.largeur = ligne_max
        self.hauteur = len(self.cases)

    def __getitem__(self, l):
        return self.cases[l]

    def get_clients(self) -> list[tuple[int, int]]:
        clients = []
        for i, l in enumerate(self.cases):
            for j, c in enumerate(l):
                if c == Case.CLIENT:
                    clients.append((i, j))
        return clients

    def get_entree(self) -> tuple[int, int]: 
        return self.entree
        
    def afficher(self):
        for l in self.cases:
            for c in l:
                if c == Case.OBSTACLE:
                    print("X", end="")
                elif c == Case.CLIENT:
                    print("C", end="")
                elif c == Case.VIDE:
                    print("~", end="")
                elif c == Case.ENTREE:
                    print("E", end="")
                else:
                    print(" ", end="")
            print()


def voisins(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
