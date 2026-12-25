"""Turn saved connector responses into one internal shape.

An MCP client, such as Claude, makes the connector calls. This file only normalises what came back,
so it never holds a login, reads an account or sends an order.
"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")


def _t(seconds): return datetime.fromtimestamp(seconds, NY)


def tradingview_bars(response):
    """TradingView OHLCV in columns format."""
    b = response["bars"]
    return [dict(t=_t(t), o=o, h=h, l=l, c=c, v=v) for t, o, h, l, c, v in zip(*(b[k] for k in "tohlcv"))]


def moomoo_bars(response, minutes=5):
    """Moomoo stamps the END of each bar, so the start time is one interval earlier."""
    return [dict(t=_t(k["time_key"] / 1000) - timedelta(minutes=minutes), o=k["open"], h=k["high"], l=k["low"], c=k["close"],
                 v=k["volume"], a=k["turnover"]) for k in response["data"]["kline_list"]]


def moomoo_chain(response):
    """Option snapshots keyed like 'C740' or 'P737.5'."""
    out = {}
    for s in response["data"]["snapshot_list"]:
        right, strike = s["code"][-7], int(s["code"][-6:]) / 1000
        out[f"{right}{strike:g}"] = dict(
            bid=s["bid_price"], ask=s["ask_price"], volume=s["volume"], oi=s["option_open_interest"], iv=s["option_implied_volatility"],
            delta=s["delta"], gamma=s["gamma"], theta=s["theta"], vega=s["vega"], time=_t(s["update_time"] / 1000).isoformat())
    return out


def ibkr_bars(response):
    parse = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(NY)
    return [dict(t=parse(t), o=o, h=h, l=l, c=c, v=v) for t, o, h, l, c, v in
            zip(*(response[k] for k in ("time", "open", "high", "low", "close", "volume")))]


def intraday_volume_ok(bars, daily_volume, minimum=.6):
    """False when a feed holds only part of the market's volume. Do not build VWAP from such a feed."""
    return sum(b["v"] for b in bars) >= minimum * daily_volume


def occ_symbol(ticker, expiry, right, strike): return f"{ticker}{expiry:%y%m%d}{right}{round(strike * 1000):08d}"
