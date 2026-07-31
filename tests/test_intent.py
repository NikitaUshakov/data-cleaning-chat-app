from core.intent import parse_command

COLUMNS = ["age", "income", "sales", "city"]


def test_parse_impute_with_strategy_and_column():
    intent = parse_command("fill missing age with median", COLUMNS)
    assert intent.action == "impute"
    assert intent.column == "age"
    assert intent.strategy == "median"


def test_parse_impute_default_strategy_omitted():
    intent = parse_command("clean up income column", COLUMNS)
    assert intent.action == "impute"
    assert intent.column == "income"
    assert intent.strategy is None


def test_parse_describe():
    intent = parse_command("give me a summary of the data", COLUMNS)
    assert intent.action == "describe"


def test_parse_plot():
    intent = parse_command("plot sales over time", COLUMNS)
    assert intent.action == "plot"
    assert intent.column == "sales"


def test_parse_forecast():
    intent = parse_command("forecast sales for next month", COLUMNS)
    assert intent.action == "forecast"
    assert intent.column == "sales"


def test_parse_unknown():
    intent = parse_command("what's the weather like today", COLUMNS)
    assert intent.action == "unknown"


def test_parse_drop_strategy():
    intent = parse_command("drop rows with missing city", COLUMNS)
    assert intent.action == "impute"
    assert intent.strategy == "drop"
    assert intent.column == "city"
