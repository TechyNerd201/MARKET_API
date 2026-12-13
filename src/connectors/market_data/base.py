from abc import ABC, abstractmethod
import pandas as pd
import pandas_market_calendars as mcal
from utils.yml_cache import get_configs

index_configs = get_configs('index_derivations')
stock_exchange_configs = get_configs('stock_exchange')

class BaseMarketDataProvider(ABC):
    """Common contract implemented by market-data provider adapters."""

    @abstractmethod
    def fetch_company_info(self, symbols: list[str]) -> pd.DataFrame:
        raise NotImplementedError

    @abstractmethod
    def fetch_daily_prices(
        self,
        symbols: list[str],
        start_date: str,
        end_date: str,
    ) -> pd.DataFrame:
        """Fetch daily bars for ``start_date <= trade_date < end_date``."""
        raise NotImplementedError

    @abstractmethod
    def fetch_corporate_actions(self, symbols: list[str]) -> pd.DataFrame:
        raise NotImplementedError

    @abstractmethod
    def fetch_index_prices(
        self,
        indexes: list[str],
        start_date: str,
        end_date: str,
    ) -> pd.DataFrame:
        """Fetch index bars for ``start_date <= trade_date < end_date``."""
        raise NotImplementedError


class BaseApi(ABC):
    @abstractmethod
    def get_company_info(self):
        pass
    @abstractmethod
    def get_historical_data(self):
        pass
    @abstractmethod
    def corporate_actions(self):
        pass

    @abstractmethod
    def get_indexes_data(self):
        pass

    def _get_valid_stock_exchange(self, stock_exchange):
        exchanges = stock_exchange_configs["stock_exchange"]

        for exchange_name, config in exchanges.items():

            abbreviation = config["abbrevation"].lower()

            synonyms = [
                s.strip().lower()
                for s in config["synonyms"].split(",")
            ]

            if (
                    stock_exchange.lower() == abbreviation
                    or stock_exchange.lower() in synonyms
            ):

                if not config["valid"]:
                    raise ValueError(
                        f"{stock_exchange} is disabled"
                    )

                return config

        raise ValueError(
            f"Unknown stock exchange: {stock_exchange}"
        )

    def get_market_calendar(
            self,
            stock_exchanges: list,
            start_date,
            end_date):

        stock_exchange_info = []

        for stock_exchange in stock_exchanges:
            config = self._get_valid_stock_exchange(
                stock_exchange
            )

            calendar = mcal.get_calendar(
                config['abbrevation']
            )

            schedule = calendar.schedule(
                start_date=start_date,
                end_date=end_date
            )

            stock_exchange_info.append({
                config['abbrevation']: schedule
            })

        return stock_exchange_info
