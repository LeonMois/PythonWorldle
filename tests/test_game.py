from unittest.mock import MagicMock

from GameController import Controller
from GameGui import View
from Model import Model


class TestNormalizeDirection:
    def setup_method(self):
        self.ctrl = object.__new__(Controller)

    def test_north_east(self):
        assert self.ctrl._normalize_direction("North-East") == "NE"

    def test_north_west(self):
        assert self.ctrl._normalize_direction("North-West") == "NW"

    def test_south_east(self):
        assert self.ctrl._normalize_direction("South-East") == "SE"

    def test_south_west(self):
        assert self.ctrl._normalize_direction("South-West") == "SW"

    def test_north(self):
        assert self.ctrl._normalize_direction("North-") == "N"

    def test_south(self):
        assert self.ctrl._normalize_direction("South-") == "S"

    def test_east(self):
        assert self.ctrl._normalize_direction("East") == "E"

    def test_west(self):
        assert self.ctrl._normalize_direction("West") == "W"

    def test_fallback(self):
        assert self.ctrl._normalize_direction("Unknown") == "N"


class TestInterpolateColor:
    def setup_method(self):
        self.view = object.__new__(View)

    def test_zero_distance_is_green(self):
        color = self.view._interpolate_color(0)
        r = int(color[1:3], 16)
        g = int(color[3:5], 16)
        assert g > r

    def test_max_distance_is_red(self):
        color = self.view._interpolate_color(20000)
        r = int(color[1:3], 16)
        g = int(color[3:5], 16)
        assert r > g

    def test_mid_distance_has_both_channels(self):
        color = self.view._interpolate_color(10000)
        r = int(color[1:3], 16)
        g = int(color[3:5], 16)
        assert r > 0 and g > 0

    def test_clamp_beyond_max(self):
        assert self.view._interpolate_color(20000) == self.view._interpolate_color(21000)


class TestCalcDirection:
    def setup_method(self):
        self.ctrl = object.__new__(Controller)

    def test_equatorial_returns_horizontal_only(self):
        country = ["A", "0", "20"]
        guess = ["B", "0", "-20"]
        result = self.ctrl.calc_direction(country, guess)
        assert result in ("East", "West")


class TestChooseCountry:
    def setup_method(self):
        self.ctrl = object.__new__(Controller)
        self.ctrl.model = Model()

    def test_in_bounds(self):
        countries = [
            ["A", "0", "0", "CA", "10.0", "20.0"],
            ["B", "0", "0", "CB", "15.0", "25.0"],
            ["C", "0", "0", "CC", "20.0", "30.0"],
        ]
        for _ in range(30):
            self.ctrl.choose_country(countries)
            assert self.ctrl.model.chosen_country[0] in ("A", "B", "C")


class TestDuplicateGuard:
    def test_duplicate_guess_rejected(self):
        model = Model()
        model.countries = [["France", "46.0", "2.0", "FR", "46.0", "2.0"]]
        model.chosen_country = ["Germany", "51.0", "10.0"]

        ctrl = object.__new__(Controller)
        ctrl.game_status = []
        ctrl.guessed_countries = set()
        ctrl.model = model
        ctrl.view = MagicMock()
        ctrl.view.get_guess.return_value = "France"

        ctrl.process_guess()
        assert ctrl.view.wrong_guess.call_count == 1

        ctrl.process_guess()
        assert ctrl.view.not_a_country.call_count == 1


class TestArrowPoints:
    def setup_method(self):
        self.view = object.__new__(View)

    def test_north_apex_above_base(self):
        pts = self.view._arrow_points(0, 0, 'N')
        apex_y = pts[0][1]
        base_y = (pts[1][1] + pts[2][1]) / 2
        assert apex_y < base_y

    def test_south_apex_below_base(self):
        pts = self.view._arrow_points(0, 0, 'S')
        apex_y = pts[0][1]
        base_y = (pts[1][1] + pts[2][1]) / 2
        assert apex_y > base_y
