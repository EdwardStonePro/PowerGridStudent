import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from Reseau import Reseau
from StrategieReseau import StrategieReseauAuto, StrategieReseauManuelle, StrategieReseauSimple
from Terrain import Case, Terrain


class TestRouting(unittest.TestCase):
    def setUp(self) -> None:
        self.t = Terrain()
        self.r = Reseau()

    def test_last_client_without_newline(self) -> None:
        self.t.charger("terrains/t3.txt")
        self.assertEqual(self.t.get_clients(), [(1, 0), (1, 1), (1, 2)])

    def test_duplicate_node_and_invalid_ids(self) -> None:
        self.r.ajouter_noeud(1, (0, 0))
        for key in [1, -1, 2.5, True]:
            self.r.ajouter_noeud(key, (0, 1))
        self.assertEqual(self.r.noeuds, {1: (0, 0)})

    def test_invalid_edges(self) -> None:
        self.r.noeud_entree = 0
        for position in [(1, 1), (0, 2), (0, 0)]:
            self.r.noeuds = {0: (0, 0), 1: position}
            self.r.arcs = []
            self.r.ajouter_arc(0, 1)
            self.assertFalse(self.r.arcs)
            self.r.arcs = [(0, 1)]
            self.assertFalse(self.r.valider_reseau())

    def test_source_and_bounds(self) -> None:
        self.t.cases = [[Case.ENTREE, Case.CLIENT]]
        self.r.configurer(self.t)
        self.r.definir_entree(1)
        self.assertFalse(self.r.valider_distribution(self.t))
        self.r.definir_entree(0)
        self.r.ajouter_noeud(2, (-1, 0))
        self.r.ajouter_arc(0, 2)
        self.assertFalse(self.r.valider_distribution(self.t))

    def test_only_one_source(self) -> None:
        for row in [[], [Case.CLIENT], [Case.ENTREE, Case.ENTREE]]:
            self.t.cases = [row]
            self.r.configurer(self.t)
            self.assertFalse(self.r.valider_distribution(self.t))

    def test_manual(self) -> None:
        self.t.charger("terrains/t3.txt")
        self.r.set_strategie(StrategieReseauManuelle())
        commands = "1 0 2  1 1 1  2 0 1  1 1 2  1 1 0  3 1  2 0 2  2 2 1  2 1 3  0"
        with patch("builtins.input", side_effect=commands.split()), redirect_stdout(io.StringIO()):
            self.r.configurer(self.t)
        self.assertTrue(self.r.valider_distribution(self.t))
        self.assertEqual(self.r.calculer_cout(self.t), 8.5)

    def test_cost_and_display(self) -> None:
        self.t.cases = [[Case.ENTREE, Case.OBSTACLE, Case.CLIENT, Case.VIDE]]
        self.r.configurer(self.t)
        self.assertEqual(self.r.calculer_cout(self.t), 7)
        with redirect_stdout(io.StringIO()) as output:
            self.r.afficher_avec_terrain(self.t)
        self.assertEqual(output.getvalue(), "ETC~\n")

    def test_supplied_maps(self) -> None:
        for name, simple, auto in [("t1", 63.5, 63.5), ("t2", 174.5, 109.5), ("t3", 8.5, 8.5)]:
            self.t.charger(f"terrains/{name}.txt")
            for strategy, cost in [(StrategieReseauSimple(), simple), (StrategieReseauAuto(), auto)]:
                with self.subTest(name=name, strategy=type(strategy).__name__):
                    self.r.set_strategie(strategy)
                    self.r.configurer(self.t)
                    self.assertTrue(self.r.valider_distribution(self.t))
                    self.assertEqual(self.r.calculer_cout(self.t), cost)
