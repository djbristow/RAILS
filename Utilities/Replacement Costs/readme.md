# Rolling stock replacement costs

&copy; David Bristow, 2020-2026

## Version
v1.0.0 2026-12-12

## `repcost.py`

`repcost.py` estimates replacement costs for HO scale rolling stock. It reads
`rollingstocks` and `purchases` from MongoDB and writes results to
`replacementCosts`.

For each rolling stock item, the script:

1. Finds an existing valuation by road name and number or rolling stock ID.
   It reuses the valuation unless `valuation.recalculate` is true or
   `valuation.confidence` is `LOW`.
2. Matches a purchase by road number or description. Existing non-empty
   `modifications` are preserved and used for the Gemini request and add-on
   calculations. Missing modification fields are detected from rolling stock
   and purchase information for that run. Existing values are not overwritten;
   missing RFID fields are added when the valuation is refreshed. If
   modifications are missing or empty, detected values are saved.
3. Uses an existing non-empty `context` object for the Gemini request without
   replacing it. If context is missing or empty, it builds context from the
   rolling stock and matching purchase.
4. Asks Gemini for a base replacement value, adds fixed charges for applicable
   couplers, wheels, DCC upgrades, and RFID tags, and records the total, breakdown,
   confidence, rationale, and review status.

If the Gemini request fails, the script records a low-confidence fallback
estimate using the purchase unit cost, an existing base value, or $25. Such
valuations are eligible for recalculation on the next run. Items without a
purchase match, with more than four axles, or with sound DCC are also marked
for manual review.

The script creates a unique index on `replacementCosts.rollingstockId` and an
index on the context road name and number. It sends item context and
modifications to the Gemini API and writes valuation updates to MongoDB.

## License

    The code in this repository is licensed under the Apache License, Version 2.0 (the "License");
    you may not use this file except in compliance with the License.
    You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

    Unless required by applicable law or agreed to in writing, software
    distributed under the License is distributed on an "AS IS" BASIS,
    WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
    See the License for the specific language governing permissions and
    limitations under the License.

**NOTE**: This software depends on other packages that may be licensed under different open source licenses.

### Setup and execution

Install the Python dependencies in the intended environment:

```sh
python -m pip install pymongo google-genai pydantic
```

Set `MONGODB_URI` and `GEMINI_API_KEY` in your environment using a secure
secret-management method. Optional variables are `RAILS_DB_NAME` (default
`rails`), `GEMINI_MODEL` (default `gemini-3.5-flash-lite`), `REPCOST_LIMIT`
(default `250`; set to `0` for no limit), and `REPCOST_SLEEP_SECONDS` (default
`10`; set to `0` for no delay). The limit must be a non-negative integer and
the delay a finite non-negative number.

```sh
python repcost.py
```

When run directly, the script waits for the configured delay after each
attempted valuation and disables Google Search grounding. Settings are supplied
through environment variables, not command line arguments.

### Add-on rates

Edit `addon_rates.json` alongside `repcost.py` to change the upgrade charges
in US dollars. `kadee_coupler` is per car pair, `metal_wheel_per_axle` is
multiplied by the number of axles, and the DCC entries are decoder and labor
charges per item. `rfid_disc` and `rfid_glass` are per-tag charges. All eight
values are required and must be finite, non-negative
JSON numbers. Rates are loaded when the script starts; restart it after editing.
Changing rates does not recalculate existing valuations unless they are already
eligible for recalculation.

An existing non-empty rolling stock `rfid` value indicates a tag. The
`modifications.rfidTag` boolean and `modifications.rfidTagType` (`DISC` or
`GLASS`, or null without a tag) can also be maintained in the valuation.
An unspecified type for a tagged car defaults to `DISC`. The RFID charge is
included in `breakdown.rfidTagAddOn` and `repCost`; it is excluded from Gemini's
base value. Existing valuations are updated only when normally eligible for
recalculation.

## `replacementCost.sh`

`replacementCost.sh` installs the same Python packages and exports MongoDB and
Gemini environment variables. It does **not** run `repcost.py`; exports only
affect the current shell if the script is sourced.
