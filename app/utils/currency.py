from enum import StrEnum


class Currency(StrEnum):
    """Currencies a shop can price its items in (ISO 4217 codes).

    To support a new currency, add a line here: no migration is needed,
    because the column stores the code as plain text.
    """

    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"
    PKR = "PKR"
    INR = "INR"
    AED = "AED"
    SAR = "SAR"
