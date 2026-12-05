# Experimental Log

## Setup

- Data: 12 months of anonymized support tickets (about 48,000 tickets).
- Split: first 9 months for training, last 3 months for testing.
- Baselines:
  - Moving average of the previous 7 days.
  - Seasonal naive forecast (same weekday last week).
- Proposed model: seasonal baseline plus gradient-boosted residual model.

## Metrics

Mean absolute error (MAE) on the 3-month test window, in tickets per day:

| Method                 | MAE  |
| ---------------------- | ---- |
| Moving average (7d)    | 41.8 |
| Seasonal naive         | 36.4 |
| Seasonal + GBM residual| 29.1 |

Forecast horizon: 7 days. The proposed model reduced MAE by 20.1% versus the
seasonal naive baseline.

## Observations

- Release days produce a repeatable spike of roughly 12-18% in ticket volume.
- Monday volume is consistently the highest weekday; Saturday is the lowest.
- The residual model contributes most of its gain on release days.
- Training the pipeline end-to-end takes about 4 minutes on a laptop.

## Limitations

- Only one company and one year of data; results may not generalize.
- Holiday effects are estimated from a small number of observations.
- The capacity recommendation assumes a fixed tickets-per-agent throughput.
