import argparse

from Reseau import Reseau
from StrategieReseau import StrategieReseauAuto, StrategieReseauManuelle, StrategieReseauSimple
from Terrain import Terrain


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("terrain", nargs="?", default="terrains/t1.txt")
    parser.add_argument("--strategy", choices=["auto", "manual", "simple", "compare", "both"],
                        default="both")
    args = parser.parse_args()
    terrain = Terrain()
    terrain.charger(args.terrain)
    print("Terrain chargé :")
    terrain.afficher()
    strategies = {"auto": StrategieReseauAuto, "manual": StrategieReseauManuelle,
                  "simple": StrategieReseauSimple}
    modes = {"compare": ["simple", "auto"], "both": ["auto", "manual"]}
    status = 0
    for name in modes.get(args.strategy, [args.strategy]):
        print(f"======= {name}")
        reseau = Reseau()
        reseau.set_strategie(strategies[name]())
        reseau.configurer(terrain)
        if reseau.valider_distribution(terrain):
            print(f"Coût : {reseau.calculer_cout(terrain):.1f} M€")
            reseau.afficher_avec_terrain(terrain)
        else:
            print("Configuration invalide.")
            status = 1
    return status


if __name__ == "__main__":
    raise SystemExit(main())
