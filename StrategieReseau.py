import subprocess
from pathlib import Path

from Terrain import Terrain, Case, voisins

class StrategieReseau:
    def configurer(self, t: Terrain) -> tuple[int, dict[int, tuple[int, int]], list[tuple[int, int]]]:
        return -1, {}, []

class StrategieReseauManuelle(StrategieReseau):
    def configurer(self, t: Terrain) -> tuple[int, dict[int, tuple[int, int]], list[tuple[int, int]]]:
        noeuds: dict[int, tuple[int, int]] = {}
        arcs: list[tuple[int, int]] = []
        noeud_entree = -1
        prochain_id = 0

        print("Configuration manuelle du reseau")
        t.afficher()

        while True:
            print(f"\nNoeud dentree actuel : {noeud_entree}")
            print("Noeuds existants :", noeuds)
            print("Arcs existants :", arcs)
            print("1 - Ajouter un noeud (ligne, colonne)")
            print("2 - Ajouter un arc entre deux noeuds")
            print("3 - Definir le noeud d'entree")
            print("4 - Afficher le terrain")
            print("0 - Valider et quitter la saisie manuelle")

            choix = input("choix : ").strip()

            if choix == "1":
                try:
                    ligne = int(input("ligne : ").strip())
                    col = int(input("colonne : ").strip())
                except ValueError:
                    print("erreur: entrez deux entiers!")
                    continue

                if not (0 <= ligne < t.hauteur and 0 <= col < t.largeur):
                    print("erreur: coordonnees hors du terrain.")
                    continue

                if (ligne, col) in noeuds.values():
                    print("erreur: un noeud existe deja a cette position.")
                    continue

                noeuds[prochain_id] = (ligne, col)
                print(f"noeud {prochain_id} ajoute en {(ligne, col)}.")

                if noeud_entree == -1 and t.cases[ligne][col] == Case.ENTREE:
                    noeud_entree = prochain_id
                    print(f"noeud {prochain_id} automatiquement defini comme entree.")

                prochain_id += 1

            elif choix == "2":
                if len(noeuds) < 2:
                    print("il faut au moins 2 noeuds pour creer un arc..")
                    continue
                try:
                    n1 = int(input("ID du premier noeud: ").strip())
                    n2 = int(input("ID du second noeud: ").strip())
                except ValueError:
                    print("erreur : entrez des ID entiers.")
                    continue

                if n1 not in noeuds or n2 not in noeuds or n1 == n2:
                    print("erreur : ID invalides ou identiques.")
                    continue

                if not voisins(noeuds[n1], noeuds[n2]):
                    print("Les noeuds doivent être voisins.")
                    continue
                a, b = (n1, n2) if n1 < n2 else (n2, n1)
                if (a, b) in arcs:
                    print("Cet arc existe deja.")
                else:
                    arcs.append((a, b))
                    print(f"Arc {(a, b)} ajoute.")

            elif choix == "3":
                try:
                    nid = int(input("ID du noeud d'entree: ").strip())
                except ValueError:
                    print("Erreur: entrez un entier.")
                    continue

                if nid in noeuds and t[noeuds[nid][0]][noeuds[nid][1]] == Case.ENTREE:
                    noeud_entree = nid
                    print(f"Noeud d'entree defini sur {nid}.")
                else:
                    print("erreur : choisissez le noeud sur E.")

            elif choix == "4":
                t.afficher()

            elif choix == "0":
                break

            else:
                print("Choix INVALIDE.")
        
        return noeud_entree, noeuds, arcs

class StrategieReseauSimple(StrategieReseau):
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


class StrategieReseauAuto(StrategieReseau):
    def configurer(self, t: Terrain) -> tuple[int, dict[int, tuple[int, int]], list[tuple[int, int]]]:
        symbols = {Case.ENTREE: "E", Case.CLIENT: "C", Case.VIDE: "~", Case.OBSTACLE: " "}
        rows = ["".join(symbols[c] for c in row) for row in t.cases]
        if not rows:
            return -1, {}, []
        width = len(rows[0])
        if any(len(row) != width for row in rows):
            return -1, {}, []
        if sum(row.count("E") for row in rows) != 1:
            return -1, {}, []

        manifest = Path(__file__).resolve().with_name("Cargo.toml")
        result = subprocess.run(
            ["cargo", "run", "--quiet", "--locked", "--manifest-path", str(manifest)],
            input="\n".join(rows), text=True, stdout=subprocess.PIPE, check=True,
        )
        lines = result.stdout.splitlines()
        source = int(lines[0])
        nodes = {source: divmod(source, width)}
        edges = []
        for line in lines[1:]:
            a, b = map(int, line.split())
            nodes[a] = divmod(a, width)
            nodes[b] = divmod(b, width)
            edges.append((min(a, b), max(a, b)))
        return source, nodes, sorted(edges)
