# Bakery demand

Forecasts the units sold tomorrow. It runs every night after closing, when the day's sales are already
recorded, and the kitchen uses the result the next morning.

`data/sales.csv`: `date`, `units` sold, and `promo` (1 if there is a promotion that day). Promotions are
fixed in a monthly calendar, printed before the month starts.

    python forecast.py
