import pandas as pd
import yfinance as yf

from src.connectors.market_data.base import BaseMarketDataProvider
from utils.yml_cache import get_configs


class YahooFinanceAPI(BaseMarketDataProvider):
    """Yahoo Finance implementation of the shared market-data interface.

    ``symbols`` passed to the fetch methods may be Yahoo symbols (for example,
    ``RELIANCE.NS``) or bare NSE/BSE symbols, which use the configured default
    exchange suffix.
    """

    def __init__(self, stock_exchange: str = "NSE"):
        exchange_configs = get_configs("stock_exchange")["stock_exchange"]
        requested_exchange = stock_exchange.strip().casefold()
        self.stock_exchange_config = None

        for config in exchange_configs.values():
            abbreviation = config.get("abbreviation", config.get("abbrevation", ""))
            accepted_names = {
                abbreviation.strip().casefold(),
                *(
                    synonym.strip().casefold()
                    for synonym in config.get("synonyms", "").split(",")
                ),
            }
            if requested_exchange in accepted_names:
                if not config.get("valid", False):
                    raise ValueError(f"Stock exchange {stock_exchange!r} is disabled")
                self.stock_exchange_config = config
                break

        if self.stock_exchange_config is None:
            raise ValueError(f"Unsupported stock exchange: {stock_exchange!r}")

        self.stock_exchange = self.stock_exchange_config.get(
            "abbreviation", self.stock_exchange_config.get("abbrevation")
        ).upper()

        provider_configs = get_configs("index_derivations")["providers"]
        try:
            self.exchange_suffix = provider_configs["yahoo"]["exchange_suffixes"][
                self.stock_exchange
            ]
        except KeyError as exc:
            raise ValueError(
                f"Yahoo symbol suffix is not configured for {self.stock_exchange}"
            ) from exc

        self.index_configs = get_configs("index_derivations")["indexes"]

    def _ticker_symbol(self, symbol: str) -> str:
        symbol = symbol.strip()
        if not symbol:
            raise ValueError("Symbols cannot be empty")
        if "." in symbol:
            return symbol
        return f"{symbol}.{self.exchange_suffix}"

    @staticmethod
    def _history_frame(ticker_symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        history = yf.Ticker(ticker_symbol).history(
            start=start_date,
            end=end_date,
            auto_adjust=False,
        )
        frame = history.rename_axis("trade_date").reset_index()
        frame.insert(0, "symbol", ticker_symbol)
        return frame

    def fetch_company_info(self, symbols: list[str]) -> pd.DataFrame:
        records = []
        for symbol in symbols:
            ticker_symbol = self._ticker_symbol(symbol)
            record = dict(yf.Ticker(ticker_symbol).info)
            record["symbol"] = ticker_symbol
            records.append(record)
        return pd.DataFrame.from_records(records)

    def fetch_daily_prices(
        self,
        symbols: list[str],
        start_date: str,
        end_date: str,
    ) -> pd.DataFrame:
        """Fetch daily bars for ``start_date <= trade_date < end_date``.

        The end date is exclusive, matching yfinance's history API.
        """
        frames = [
            self._history_frame(self._ticker_symbol(symbol), start_date, end_date)
            for symbol in symbols
        ]
        if not frames:
            return pd.DataFrame(columns=["symbol", "trade_date"])
        return pd.concat(frames, ignore_index=True, sort=False)

    def fetch_corporate_actions(self, symbols: list[str]) -> pd.DataFrame:
        frames = []
        for symbol in symbols:
            ticker_symbol = self._ticker_symbol(symbol)
            actions = yf.Ticker(ticker_symbol).actions
            frame = actions.rename_axis("action_date").reset_index()
            frame.insert(0, "symbol", ticker_symbol)
            frames.append(frame)
        if not frames:
            return pd.DataFrame(columns=["symbol", "action_date"])
        return pd.concat(frames, ignore_index=True, sort=False)

    def fetch_index_prices(
        self,
        indexes: list[str],
        start_date: str,
        end_date: str,
    ) -> pd.DataFrame:
        """Fetch index bars for ``start_date <= trade_date < end_date``.

        yfinance treats ``end_date`` as exclusive, so callers that need data
        through a particular calendar date should pass the following date as
        ``end_date``.
        """
        frames = []
        for index in indexes:
            index_key = index.strip().upper()
            try:
                yahoo_symbol = self.index_configs[index_key]["symbols"][0]["yahoo"]
            except (KeyError, IndexError, TypeError) as exc:
                raise ValueError(f"Unknown or invalid index: {index!r}") from exc
            frames.append(self._history_frame(yahoo_symbol, start_date, end_date))
        if not frames:
            return pd.DataFrame(columns=["symbol", "trade_date"])
        return pd.concat(frames, ignore_index=True, sort=False)


if __name__ == "__main__":
    provider = YahooFinanceAPI()
    print(provider.fetch_index_prices(["SENSEX"], "2024-01-01", "2026-01-01"))
