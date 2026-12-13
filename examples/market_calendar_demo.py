from src.connectors.market_data import BaseApi
class TestApi(BaseApi):

    def get_company_info(self):
        pass

    def get_historical_data(self):
        pass

    def corporate_actions(self):
        pass

    def get_indexes_data(self):
        pass


if __name__ == '__main__':

    obj = TestApi()

    result = obj.get_market_calendar(
        ['NSE', 'BSE'],
        '2025-04-22',
        '2026-04-22'
    )

    print(result)
