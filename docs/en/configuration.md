# Configuration

Go to *Settings > Devices & services > Add integration* and pick **Open DPE**.
There is no account or key to enter.

![The options of Open DPE: number of days and reliability threshold](images/configure.png)

| Option | Values | Default | Meaning |
|---|---|---|---|
| **Number of days** | 1 to 12 | 9 | how many daily colour sensors to create, from D+1 |
| **Reliability threshold** | 0 to 100 % | 15 % | how far ahead of the second colour the most probable one must be for a day to be `reliable` |

To change them later, select the cog on the integration.

!!! warning

    Lowering the number of days removes the sensors of the days beyond, so
    automations which use them stop working. The other sensors always cover the
    whole forecast.

## Choose a threshold

Take a day forecast blue at 50 %, white at 35 % and red at 15 %. The margin
between the first two colours is 15 points. With a threshold of 15 %, this day is
reliable. With 20 %, it is not. A higher threshold is stricter.
