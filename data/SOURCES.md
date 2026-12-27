# Where the data comes from

Collected on 23 December 2026. Nothing in these files is simulated.

| File | What it holds | Source |
|---|---|---|
| `stations.csv` | 32 river stations in Kuala Lumpur and Selangor, up to about 13 km from Universiti Malaya | Department of Environment (DOE), [MyEQMS RQIMS](https://eqms.doe.gov.my/RQIMS/manual_river) |
| `doe_samplings.csv` | The WQI of six samplings at each station, November 2025 to September 2026 | DOE MyEQMS RQIMS, manual river stations |
| `doe_sub_indexes.csv` | The six sub-indexes behind the July 2026 WQI | DOE MyEQMS RQIMS, public map |
| `eqr_yearly_wqi.csv` | The yearly WQI of each station, 2019 to 2023 | DOE, *Environmental Quality Report 2023*, station tables |
| `incidents.csv` | 11 reported pollution incidents, with the link to each news article | News articles in the `source` column |

`sample_readings.csv` is an example of a CSV file exported by the program.

## Things to know

- DOE publishes the finished WQI, not the laboratory results in mg/L. So the measurement
  boxes of these readings are empty in the program. We did not guess them.
- MyEQMS shows a time with each sampling. We keep only the date.
- Neither source lists a station on Sungai Way. Sungai Kinta is in Perak, outside our
  chosen area. The DOSM river basin dataset only has national totals, so it is not used.
- The station of an incident is the station in this list that we judged closest on the same
  river. For the three Karak spills it is far downstream of the accident.
- "(article date)" means the article does not give the day of the incident.
- The severity is our own judgement: High = dead fish or water supply stopped, Medium =
  pollution seen in the river, Low = cleaned up before it reached the river. The status is
  what the article said when it was published.
