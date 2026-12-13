from pathlib import Path
import pandas as pd
from typing import Literal

from pandas.core.interchange.dataframe_protocol import DataFrame

project_root = Path(r"C:\Users\nilim\PycharmProjects\IFinance")

# file_path = (
#     project_root
#     / "data"
#     / "raw"
#     / "instrument_master"
#     / "nse"
#     / "NSE_LISTING_181126.csv"
# )
#
# df = pd.read_csv(file_path)

# print(df.head())

class InstrumentMasterFileReader:

    def __init__( self,  ingestion_mode: Literal['dagster', 'manual'] = 'manual'):
        self.ingestion_mode = ingestion_mode
        self.NORMALIZERS = {
            "NSE": self.normalize_nse,
            "BSE": self.normalize_bse,
        }
    def read_csv_file(self, file_path) -> pd.DataFrame:
        data = pd.read_csv(file_path, dtype=str, keep_default_na=False)
        return data

    def normalize_nse(self , raw_data) -> pd.DataFrame:
        return raw_data

    def normalize_bse(self , raw_data ) -> pd.DataFrame:
        return raw_data

    def read_instrument_data(self, file_path:str ,exchange : str,  file_type:Literal['csv']= 'csv' ):
        try:
            file_path = file_path.strip()
            if file_type == 'csv':
                raw = self.read_csv_file(file_path)
                normalizer = self.NORMALIZERS[exchange.upper()]
            else:
                raise ValueError(f"Unsupported file type: {file_type}")
            # currently only csv is allowed
            return normalizer(raw)
        except Exception as e:
            raise




if __name__ == '__main__':
    obj = InstrumentMasterFileReader( 'manual')
    data =obj.read_instrument_data(r'C:\Users\nilim\PycharmProjects\IFinance\data\raw\instrument_master\bse\BSE_LISTING_181126.csv', 'bse' )
    print(data)