import json
import os
from dotenv import load_dotenv


class ConfigLoader:
    """Loads test configuration from JSON file and environment variables."""

    def __init__(self, config_path: str = None):
        load_dotenv()
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)), "config", "test_data.json"
            )
        with open(config_path, "r") as f:
            self._config = json.load(f)

    @property
    def base_url(self) -> str:
        return self._config["base_url"]

    @property
    def search_query(self) -> str:
        return self._config["search"]["query"]

    @property
    def max_price(self) -> float:
        return self._config["search"]["max_price"]

    @property
    def item_limit(self) -> int:
        return self._config["search"]["limit"]

    @property
    def headless(self) -> bool:
        return self._config["browser"]["headless"]

    @property
    def slow_mo(self) -> int:
        return self._config["browser"]["slow_mo"]

    @property
    def ebay_username(self) -> str:
        return os.getenv("EBAY_USERNAME", "")

    @property
    def ebay_password(self) -> str:
        return os.getenv("EBAY_PASSWORD", "")
