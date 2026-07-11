from pydantic import BaseModel, Field
from typing import List

class Asset(BaseModel):
    asset_name: str
    asset_type: str
    value: float

class Liability(BaseModel):
    liability_name: str
    liability_type: str
    amount: float

class ClientProfile(BaseModel):
    client_name: str
    assets: List[Asset]
    liabilities: List[Liability]
    stated_net_worth: float

if __name__ == "__main__":
    test_payload = {
        "client_name": "Justin Mason",
        "assets": [
            {
                "asset_name": "Vanguard S&P 500",
                "asset_type": "Equity",
                "value": 150000.0
            },
            {
                "asset_name": "Chase Checking",
                "asset_type": "Cash",
                "value": 15000.0
            }
        ],
        "liabilities": [
            {
                "liability_name": "Federal Student Loan",
                "liability_type": "Education",
                "amount": 40000.0
            }
        ],
        "stated_net_worth": 125000.0
    }

    try:
        validated_profile = ClientProfile(**test_payload)
        print("SUCCESS: Data successfully validated against Pydantic Schema!\n")
        print(validated_profile.model_dump_json(indent=2))
    except Exception as e:
        print("FAILED: Data did not match schema constraints.")
        print(e)