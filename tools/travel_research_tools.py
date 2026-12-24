
import re
import requests

from datetime import date
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class TravelResearchTools:

    GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
    WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
    WIKIPEDIA_API = "https://en.wikipedia.org/w/api.php"
    WIKIPEDIA_SUMMARY = "https://en.wikipedia.org/api/rest_v1/page/summary/"

    COUNTRY_CODES = {
        "india": "IN",
        "japan": "JP",
        "france": "FR",
        "united states": "US",
        "united states of america": "US",
        "usa": "US",
        "uk": "GB",
        "united kingdom": "GB",
        "great britain": "GB",
        "england": "GB",
        "australia": "AU",
        "singapore": "SG",
        "canada": "CA",
        "germany": "DE",
        "italy": "IT",
        "spain": "ES",
        "thailand": "TH",
        "indonesia": "ID",
        "malaysia": "MY",
        "south korea": "KR",
        "china": "CN",
        "uae": "AE",
        "united arab emirates": "AE",
        "new zealand": "NZ",
        "switzerland": "CH",
        "netherlands": "NL",
        "ireland": "IE",
        "portugal": "PT",
        "brazil": "BR",
        "mexico": "MX",
        "south africa": "ZA",
        "nepal": "NP",
        "sri lanka": "LK",
        "bangladesh": "BD",
        "vietnam": "VN",
        "turkey": "TR",
        "turkiye": "TR",
        "greece": "GR",
        "sweden": "SE",
        "norway": "NO",
        "denmark": "DK",
        "finland": "FI",
        "egypt": "EG",
        "saudi arabia": "SA",
        "qatar": "QA"
    }

    LOCATION_ALIASES = {
        "bangalore": "Bengaluru",
        "bombay": "Mumbai",
        "calcutta": "Kolkata",
        "madras": "Chennai",
        "nyc": "New York",
        "newyork": "New York",
        "new york city": "New York"
    }

    def __init__(self):

        self.session = requests.Session()

        retry = Retry(
            total=3,
            connect=3,
            read=3,
            backoff_factor=0.8,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"]
        )

        adapter = HTTPAdapter(max_retries=retry)

        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

        self.session.headers.update({
            "User-Agent": "TripMindAI/1.0 (educational travel research project)"
        })

    @staticmethod
    def normalize(value):

        return re.sub(
            r"[^a-z0-9 ]",
            "",
            str(value).lower()
        ).strip()

    def split_destination(self, destination):

        parts = [
            part.strip()
            for part in destination.split(",")
            if part.strip()
        ]

        city = parts[0] if parts else destination.strip()

        country = parts[-1] if len(parts) > 1 else None

        city = self.LOCATION_ALIASES.get(
            city.lower(),
            city
        )

        return city, country

    def get_location(self, destination):

        if not isinstance(destination, str) or not destination.strip():

            return {
                "success": False,
                "message": "A valid destination is required."
            }

        city, country_hint = self.split_destination(destination)

        requested_city = self.normalize(city)

        requested_country = (
            self.normalize(country_hint)
            if country_hint else None
        )

        country_code = None

        if country_hint:

            country_code = self.COUNTRY_CODES.get(
                country_hint.lower()
            )

        params = {
            "name": city,
            "count": 100,
            "language": "en",
            "format": "json"
        }

        if country_code:
            params["countryCode"] = country_code

        try:

            response = self.session.get(
                self.GEOCODING_URL,
                params=params,
                timeout=15
            )

            response.raise_for_status()

            results = response.json().get("results", [])

            if not results:

                return {
                    "success": False,
                    "message": (
                        f"No location results found for {destination}."
                    )
                }

            # Only accept exact city-name matches.
            # Partial matches can select unrelated locations.

            exact_matches = []

            for item in results:

                returned_name = self.normalize(
                    item.get("name", "")
                )

                if returned_name != requested_city:
                    continue

                returned_country = self.normalize(
                    item.get("country", "")
                )

                returned_code = item.get(
                    "country_code", ""
                ).upper()

                # If the user provided a country, it must match.
                if country_hint:

                    if country_code:

                        if returned_code != country_code:
                            continue

                    elif returned_country != requested_country:

                        continue

                exact_matches.append(item)

            if not exact_matches:

                return {
                    "success": False,
                    "message": (
                        f"Could not verify {destination}. "
                        "Please check the city and country spelling."
                    )
                }

            # Without a country, check whether the exact city
            # exists in multiple countries.

            if not country_hint:

                countries = {
                    item.get("country_code", "").upper()
                    for item in exact_matches
                }

                if len(countries) > 1:

                    country_names = sorted({
                        item.get("country", "Unknown")
                        for item in exact_matches
                    })

                    return {
                        "success": False,
                        "message": (
                            f"{city} is ambiguous. Multiple locations "
                            f"were found: {', '.join(country_names)}. "
                            "Please enter the destination with its country."
                        )
                    }

            # Prefer a populated city when multiple exact matches
            # exist within the same country.

            matched = max(
                exact_matches,
                key=lambda item: (
                    item.get("population") or 0
                )
            )

            return {
                "success": True,
                "name": matched.get("name"),
                "country": matched.get("country"),
                "country_code": matched.get("country_code"),
                "latitude": matched.get("latitude"),
                "longitude": matched.get("longitude"),
                "timezone": matched.get("timezone"),
                "population": matched.get("population")
            }

        except (
            requests.RequestException,
            ValueError,
            TypeError
        ) as error:

            return {
                "success": False,
                "message": f"Location service unavailable: {error}"
            }

    def get_wikipedia_information(self, destination, location=None):

        if not isinstance(destination, str) or not destination.strip():

            return {
                "success": False,
                "message": "A valid destination is required."
            }

        # Do not research an unverified destination.

        if location is not None and not location.get("success"):

            return {
                "success": False,
                "message": (
                    "Wikipedia research skipped because the "
                    "destination could not be verified."
                )
            }

        city, country_hint = self.split_destination(destination)

        country = (
            location.get("country")
            if location else country_hint
        )

        try:

            # Search using both the city and verified country.

            search_query = (
                f"{city} city {country}"
                if country else f"{city} city"
            )

            response = self.session.get(
                self.WIKIPEDIA_API,
                params={
                    "action": "query",
                    "list": "search",
                    "srsearch": search_query,
                    "format": "json",
                    "srlimit": 20
                },
                timeout=15
            )

            response.raise_for_status()

            results = response.json().get(
                "query", {}
            ).get("search", [])

            if not results:

                return {
                    "success": False,
                    "message": (
                        "No relevant destination article was found."
                    )
                }

            requested = self.normalize(city)

            # Accept destination-focused titles only.
            # This prevents unrelated articles such as hospitals,
            # companies and people from being selected.

            candidates = []

            for item in results:

                title = item.get("title", "")
                normalized_title = self.normalize(title)

                score = 0

                if normalized_title == requested:
                    score = 100

                elif normalized_title in {
                    requested + " city",
                    requested + " metropolitan area",
                    requested + " metropolitan region"
                }:
                    score = 90

                elif normalized_title.startswith(
                    requested + " "
                ):
                    extra_words = normalized_title.split()[len(requested.split()):]

                    if extra_words and extra_words[0] in {
                        "city",
                        "municipality",
                        "town"
                    }:
                        score = 80

                if score > 0:
                    candidates.append((score, title))

            candidates.sort(
                key=lambda item: item[0],
                reverse=True
            )

            if not candidates:

                return {
                    "success": False,
                    "message": (
                        "No sufficiently relevant destination article "
                        "was found. Unrelated articles were rejected."
                    )
                }

            # Try relevant candidates until a valid article is found.

            for score, title in candidates:

                summary_response = self.session.get(
                    self.WIKIPEDIA_SUMMARY
                    + requests.utils.quote(title, safe=""),
                    timeout=15
                )

                summary_response.raise_for_status()

                summary_data = summary_response.json()

                if summary_data.get("type") == "disambiguation":
                    continue

                extract = summary_data.get("extract", "")

                if not extract.strip():
                    continue

                return {
                    "success": True,
                    "title": summary_data.get("title", title),
                    "summary": extract,
                    "article_url": summary_data.get(
                        "content_urls", {}
                    ).get("desktop", {}).get(
                        "page",
                        "https://en.wikipedia.org/wiki/"
                        + requests.utils.quote(
                            title.replace(" ", "_")
                        )
                    )
                }

            return {
                "success": False,
                "message": (
                    "Wikipedia returned no usable destination article. "
                    "The results were not used as verified information."
                )
            }

        except (
            requests.RequestException,
            ValueError,
            TypeError,
            KeyError
        ) as error:

            return {
                "success": False,
                "message": f"Wikipedia service unavailable: {error}"
            }

    def get_weather(self, location, departure_date, return_date):

        if not location or not location.get("success"):

            return {
                "success": False,
                "message": (
                    "Weather lookup requires a verified destination."
                )
            }

        try:

            start = date.fromisoformat(str(departure_date))
            end = date.fromisoformat(str(return_date))

            if end <= start:

                return {
                    "success": False,
                    "message": "Invalid weather date range."
                }

            today = date.today()

            if start < today:

                return {
                    "success": False,
                    "message": (
                        "Weather forecasts are not available "
                        "for past dates."
                    )
                }

            if (end - today).days > 15:

                return {
                    "success": False,
                    "message": (
                        "The requested dates are outside the available "
                        "Open-Meteo forecast window. Check again closer "
                        "to your travel dates."
                    )
                }

            response = self.session.get(
                self.WEATHER_URL,
                params={
                    "latitude": location["latitude"],
                    "longitude": location["longitude"],
                    "daily": (
                        "weather_code,"
                        "temperature_2m_max,"
                        "temperature_2m_min,"
                        "precipitation_probability_max"
                    ),
                    "timezone": "auto",
                    "start_date": start.isoformat(),
                    "end_date": end.isoformat()
                },
                timeout=15
            )

            response.raise_for_status()

            data = response.json()

            daily = data.get("daily")

            if not daily or not daily.get("time"):

                return {
                    "success": False,
                    "message": (
                        "Weather service returned no daily forecast."
                    )
                }

            forecast = []

            for index, forecast_date in enumerate(daily["time"]):

                forecast.append({
                    "date": forecast_date,
                    "weather_code": daily["weather_code"][index],
                    "temperature_max": daily["temperature_2m_max"][index],
                    "temperature_min": daily["temperature_2m_min"][index],
                    "precipitation_probability": daily[
                        "precipitation_probability_max"
                    ][index]
                })

            return {
                "success": True,
                "timezone": data.get("timezone"),
                "daily_forecast": forecast,
                "source": "Open-Meteo",
                "forecast_note": (
                    "Forecast information can change. "
                    "Recheck before travelling."
                )
            }

        except (
            requests.RequestException,
            ValueError,
            TypeError,
            KeyError,
            IndexError
        ) as error:

            return {
                "success": False,
                "message": f"Weather service unavailable: {error}"
            }

    def research_destination(
        self,
        destination,
        departure_date,
        return_date
    ):

        location = self.get_location(destination)

        wikipedia = self.get_wikipedia_information(
            destination,
            location
        )

        weather = self.get_weather(
            location,
            departure_date,
            return_date
        )

        return {
            "destination": destination,
            "location_information": location,
            "destination_information": wikipedia,
            "weather_information": weather,
            "research_status": {
                "location": location.get("success", False),
                "wikipedia": wikipedia.get("success", False),
                "weather": weather.get("success", False)
            }
        }
