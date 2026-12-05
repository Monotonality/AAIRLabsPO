# Idea: Forecast Support Ticket Volume

## Problem

A mid-size SaaS company staffs its support queue with a fixed weekly schedule.
Volume swings between weekdays and weekends, and unexpected spikes cause long
response times. The operations team wants a short-horizon forecast that is easy
to explain to non-technical managers.

## Proposed approach

Build a lightweight forecasting pipeline that combines:

- a seasonal baseline (day-of-week and holiday effects), and
- a gradient-boosted residual model trained on recent ticket volume,
  staffing, and product-release signals.

The forecast feeds a simple capacity recommendation: how many agents to schedule
per day for the next seven days.

## Contribution

- A compact, interpretable forecasting pipeline that runs in minutes.
- A capacity recommendation layer that translates forecasts into staffing.
- An evaluation on twelve months of historical ticket data.
