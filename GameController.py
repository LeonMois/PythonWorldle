import pandas as pd
import geopy.distance as dist
import random
import os
from Model import Model
from GameGui import View


class Controller:
    def __init__(self, model: Model, view: View):
        self.game_status = []
        self.guessed_countries = set()
        self.model = model
        self.view = view
        self.read_file("countries_codes_and_coordinates.csv")
        self.choose_country(self.model.countries)
        view.setup_window(self, self.model.chosen_country[0])
        view.fill_combobox(self.model.countries)

    def process_guess(self, *args):
        guess = self.view.get_guess()
        if not self.read_input(guess):
            self.view.not_a_country()
            return
        if guess.upper() in self.guessed_countries:
            self.view.not_a_country()
            return
        self.guessed_countries.add(guess.upper())
        if self.model.chosen_country[0].upper() == guess.upper():
            self.view.win()
        else:
            distance = self.calc_distance(self.model.chosen_country, self.model.guess)
            direction = self._normalize_direction(
                self.calc_direction(self.model.chosen_country, self.model.guess)
            )
            self.game_status.append([self.model.guess[0], distance, direction])
            if len(self.game_status) == 6:
                self.view.lose(self.model.chosen_country[0])
            else:
                self.view.wrong_guess(self.model.guess[0], distance, direction)

    def start_game(self):
        self.view.start_mainloop()

    def read_file(self, data_location):
        countries = pd.read_csv(data_location).values.tolist()
        self.model.countries = [c for c in countries if os.path.exists(f"country_pics/{c[0]}.png")]

    def read_input(self, guess) -> bool:
        for country in self.model.countries:
            if country[0].upper() == guess.upper():
                self.model.guess = [
                    country[0],
                    str(country[4]).replace('"', ''),
                    str(country[5]).replace('"', ''),
                ]
                return True
        return False

    def choose_country(self, countries: list) -> None:
        chosen = random.randint(0, len(countries) - 1)
        self.model.chosen_country = [
            countries[chosen][0],
            str(countries[chosen][4]).replace('"', ''),
            str(countries[chosen][5]).replace('"', ''),
        ]

    def calc_distance(self, country: list, guess: list) -> int:
        loc1 = [float(country[1]), float(country[2])]
        loc2 = [float(guess[1]), float(guess[2])]
        return int(dist.distance(loc1, loc2).km)

    def re_calc_longitude(self, lon: float) -> float:
        if lon < 0:
            return abs(lon)
        return 180 + (180 - lon)

    def calc_direction(self, country: list, guess: list) -> str:
        country_lat = float(country[1].strip())
        guess_lat = float(guess[1].strip())
        lat_part = ""
        if country_lat > guess_lat + 10:
            lat_part = "North-"
        elif country_lat < guess_lat - 10:
            lat_part = "South-"
        lon_country = self.re_calc_longitude(float(country[2].strip()))
        lon_guess = self.re_calc_longitude(float(guess[2].strip()))
        diff = lon_guess - lon_country
        if diff > 0:
            lon_part = "East" if diff < 180 else "West"
        else:
            lon_part = "West" if abs(diff) < 180 else "East"
        return lat_part + lon_part

    def _normalize_direction(self, raw: str) -> str:
        mapping = {
            "North-East": "NE",
            "North-West": "NW",
            "South-East": "SE",
            "South-West": "SW",
            "North-": "N",
            "South-": "S",
            "East": "E",
            "West": "W",
        }
        return mapping.get(raw, "N")
