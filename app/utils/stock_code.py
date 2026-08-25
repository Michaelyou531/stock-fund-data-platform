def normalize_symbol_to_ts_code(symbol: str) -> str:
    symbol = symbol.strip()

    if "." in symbol:
        return symbol.upper()

    if symbol.startswith(("000", "001", "002", "003", "300", "301")):
        return f"{symbol}.SZ"

    if symbol.startswith(("600", "601", "603", "605", "688", "689")):
        return f"{symbol}.SH"

    return symbol


def normalize_ts_code_to_symbol(ts_code: str) -> str:
    return ts_code.split(".")[0].upper()