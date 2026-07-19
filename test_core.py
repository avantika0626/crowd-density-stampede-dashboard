import unittest
import numpy as np

from core.detector import get_zone_densities, classify_zones
from services.analytics import calculate_flow_velocity, run_what_if_scenario

class TestCoreLogic(unittest.TestCase):
    def test_zone_densities_partition(self):
        # Create a mock 9x9 density map filled with 1s
        density_map = np.ones((9, 9))
        # Total sum of density_map is 81
        grid_size = 3
        # 3x3 grid means each zone is 3x3 array = sum is 9
        zones = get_zone_densities(density_map, grid_size)
        self.assertEqual(len(zones), 9)
        for z in zones:
            self.assertAlmostEqual(z["density"], 9.0)

    def test_classify_zones(self):
        zones = [
            {"row": 0, "col": 0, "density": 10.0},
            {"row": 0, "col": 1, "density": 1.0}
        ]
        thresholds = {"Safe": 1.5, "Caution": 2.5, "High": 4.0}
        # Monitored area = 10m2, grid = 2x2. Each zone area = 2.5m2
        # Zone 0 density per m2 = 10.0 / 2.5 = 4.0 -> Absolute "Critical"
        # Zone 1 density per m2 = 1.0 / 2.5 = 0.4 -> Relative ratio is 1/10 = 0.1 -> "Safe"
        classified = classify_zones(zones, thresholds, total_area_m2=10.0, grid_size=2)
        self.assertEqual(classified[0]["tier"], "Critical")
        self.assertEqual(classified[1]["tier"], "Safe")

    def test_calculate_flow_velocity(self):
        zones_before = [{"row": 0, "col": 0, "density": 10.0}]
        zones_after = [{"row": 0, "col": 0, "density": 25.0}]
        # Change is +15. Time is 5 minutes -> rate is +3.0 people/min
        res = calculate_flow_velocity(zones_before, zones_after, time_elapsed_min=5)
        self.assertEqual(res[0]["rate"], 3.0)
        self.assertEqual(res[0]["status"], "Stable")

    def test_run_what_if_scenario(self):
        zones = [
            {"row": 0, "col": 0, "density": 80.0, "tier": "Safe"},
            {"row": 0, "col": 1, "density": 20.0, "tier": "Safe"}
        ]
        thresholds = {"Safe": 1.5, "Caution": 2.5, "High": 4.0}
        # Add 100 people. Slices: 80% to zone 0, 20% to zone 1
        # Zone 0 becomes 80 + 80 = 160. Zone 1 becomes 20 + 20 = 40
        proj = run_what_if_scenario(zones, additional_people=100, thresholds=thresholds, total_area_m2=10.0, grid_size=2)
        self.assertAlmostEqual(proj[0]["density"], 160.0)
        self.assertAlmostEqual(proj[1]["density"], 40.0)

if __name__ == '__main__':
    unittest.main()
