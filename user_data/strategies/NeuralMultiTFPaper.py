from pandas import DataFrame
import talib.abstract as ta
from freqtrade.strategy import IStrategy, informative


class NeuralMultiTFPaper(IStrategy):
    """
    NEURAL PAPER multi-timeframe starter.
    Uses 5m entries confirmed by 15m, 1h and 4h trend filters.
    Long-only; no live orders while config dry_run remains true.
    This is rule-based analysis, not a trained neural network.
    """

    INTERFACE_VERSION = 3
    timeframe = "5m"
    can_short = False
    process_only_new_candles = True
    startup_candle_count = 240

    minimal_roi = {"0": 0.025, "30": 0.015, "90": 0.005}

    @property
    def protections(self):
        return [
            {
                "method": "CooldownPeriod",
                "stop_duration_candles": 2
            },
            {
                "method": "StoplossGuard",
                "lookback_period_candles": 48,
                "trade_limit": 3,
                "stop_duration_candles": 12,
                "only_per_pair": False
            },
            {
                "method": "MaxDrawdown",
                "lookback_period_candles": 288,
                "trade_limit": 10,
                "stop_duration_candles": 24,
                "max_allowed_drawdown": 0.15
            }
        ]

    stoploss = -0.02
    trailing_stop = False

    @informative("15m")
    def populate_indicators_15m(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["ema_fast"] = ta.EMA(dataframe, timeperiod=9)
        dataframe["ema_slow"] = ta.EMA(dataframe, timeperiod=21)
        dataframe["rsi"] = ta.RSI(dataframe, timeperiod=14)
        return dataframe

    @informative("1h")
    def populate_indicators_1h(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["ema_fast"] = ta.EMA(dataframe, timeperiod=20)
        dataframe["ema_slow"] = ta.EMA(dataframe, timeperiod=50)
        dataframe["adx"] = ta.ADX(dataframe, timeperiod=14)
        return dataframe

    @informative("4h")
    def populate_indicators_4h(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["ema_fast"] = ta.EMA(dataframe, timeperiod=20)
        dataframe["ema_slow"] = ta.EMA(dataframe, timeperiod=50)
        return dataframe

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["ema_fast"] = ta.EMA(dataframe, timeperiod=9)
        dataframe["ema_slow"] = ta.EMA(dataframe, timeperiod=21)
        dataframe["rsi"] = ta.RSI(dataframe, timeperiod=14)
        dataframe["adx"] = ta.ADX(dataframe, timeperiod=14)
        dataframe["atr"] = ta.ATR(dataframe, timeperiod=14)
        dataframe["atr_pct"] = dataframe["atr"] / dataframe["close"].replace(0, float("nan"))
        typical = (dataframe["high"] + dataframe["low"] + dataframe["close"]) / 3
        pv = typical * dataframe["volume"]
        dataframe["vwap_20"] = pv.rolling(20).sum() / dataframe["volume"].rolling(20).sum().replace(0, float("nan"))
        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        trend_ok = (
            (dataframe["ema_fast_1h"] > dataframe["ema_slow_1h"])
            & (dataframe["adx_1h"] > 16)
            & (dataframe["ema_fast_4h"] > dataframe["ema_slow_4h"])
            & (dataframe["ema_fast_15m"] > dataframe["ema_slow_15m"])
            & (dataframe["rsi_15m"] > 45)
        )
        timing_ok = (
            (dataframe["ema_fast"] > dataframe["ema_slow"])
            & (dataframe["rsi"] > 50)
            & (dataframe["rsi"] < 68)
            & (dataframe["close"] > dataframe["vwap_20"])
            & (dataframe["adx"] > 15)
            & (dataframe["volume"] > 0)
        )
        dataframe.loc[trend_ok & timing_ok, ["enter_long", "enter_tag"]] = (1, "mtf_trend_vwap")
        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        exit_signal = (
            ((dataframe["ema_fast"] < dataframe["ema_slow"]) & (dataframe["rsi"] < 48))
            | (dataframe["rsi"] > 78)
        ) & (dataframe["volume"] > 0)
        dataframe.loc[exit_signal, ["exit_long", "exit_tag"]] = (1, "momentum_fade")
        return dataframe
