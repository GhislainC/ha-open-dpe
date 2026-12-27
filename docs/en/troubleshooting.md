# Troubleshooting

## "Cannot reach open-dpe.fr" when adding the integration

Check the Internet access of Home Assistant, and that
[open-dpe.fr](https://open-dpe.fr/tempo-forecast/) opens. Then try again.

## "open-dpe.fr did not return a valid forecast"

The site answered something else than a forecast. Try later. If it lasts,
[open an issue](https://github.com/GhislainC/ha-open-dpe/issues/new/choose).

## The sensors are unavailable

The site could not be read for 24 hours, or since Home Assistant restarted.

## A sensor is unknown

The forecast does not reach that day, or no red or white day is forecast.

## The colour was wrong

It is an estimate. The forecast comes from
[open-dpe.fr](https://open-dpe.fr/tempo-forecast/): this integration only reads
it, so a wrong colour cannot be fixed here.

## Report a problem

On the integration, open the three-dot menu and choose *Download diagnostics*,
then attach the file to your
[issue](https://github.com/GhislainC/ha-open-dpe/issues/new/choose).
