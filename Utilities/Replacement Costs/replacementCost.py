import json
import os
import re
import time
from datetime import datetime, timezone
from typing import Any, Literal, Optional

from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from pymongo import MongoClient, UpdateOne

# ---------------------------------------------------------------------------
# Configuration & Deterministic Add-On Rates (adjust to taste)
# ---------------------------------------------------------------------------
DB_NAME = os.getenv("RAILS_DB_NAME", "rails")
MODEL_ID = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
AGENT_VERSION = "repcost-agent-v1"
#MONGODB_URI="mongodb://localhost:27017"
# Standard per-item add-ons when modifications are present
KADEE_COUPLER_ADDON = 3.00          # Per car pair
METAL_WHEEL_PER_AXLE_ADDON = 1.25   # Multiplied by numAxles (e.g., 4 axles -> $5.00)
DCC_NON_SOUND_DECODER = 35.00
DCC_NON_SOUND_LABOR = 35.00
DCC_SOUND_DECODER_SPEAKER = 135.00
DCC_SOUND_LABOR = 75.00


# ---------------------------------------------------------------------------
# Structured Output Schema for Base Value Valuation
# ---------------------------------------------------------------------------
class BaseValuationResult(BaseModel):
    base_retail_value: float = Field(
        ge=0.0,
        description="Estimated current replacement cost in USD for the base rolling stock model (excluding add-on upgrades).",
    )
    method: Literal["CURRENT_RETAIL_EQUIVALENT", "SOLD_COMP", "ESTIMATE"] = Field(
        description="Pricing basis used."
    )
    confidence: Literal["HIGH", "MEDIUM", "LOW"] = Field(
        description="Confidence in the matched model and current price."
    )
    rationale: str = Field(
        description="Concise 1-2 sentence explanation of matched product/equivalent and pricing source."
    )


# ---------------------------------------------------------------------------
# Purchase Matching & Modification Helpers
# ---------------------------------------------------------------------------
def _parse_road_numbers(raw: Any) -> list[str]:
    if not raw:
        return []
    return [token.strip() for token in re.split(r"[,\s;]+", str(raw)) if token.strip()]


def find_matching_purchase(
    purchases_col, car_doc: dict[str, Any]
) -> Optional[dict[str, Any]]:
    """Best-effort match from rollingstocks car to a purchases line item."""
    road_name = (car_doc.get("roadName") or "").strip().upper()
    road_number = (car_doc.get("roadNumber") or "").strip()
    desc = (car_doc.get("description") or "").strip().lower()

    # Candidate purchases matching roadname (case-insensitive)
    candidates = list(
        purchases_col.find(
            {"roadname": {"$regex": f"^{re.escape(road_name)}$", "$options": "i"}}
            if road_name
            else {}
        )
    )

    for p in candidates:
        nums = _parse_road_numbers(p.get("roadnumbers"))
        if road_number and road_number in nums:
            return p

    # Fallback: match by description keywords if roadnumber wasn't listed individually
    for p in candidates:
        p_desc = (p.get("desciption") or p.get("description") or "").strip().lower()
        if desc and p_desc and (desc in p_desc or p_desc in desc):
            return p

    return candidates[0] if len(candidates) == 1 else None


def detect_modifications(
    car_doc: dict[str, Any], purchase_doc: Optional[dict[str, Any]]
) -> dict[str, Any]:
    """Extract modification flags from structured fields or notes/project text."""
    combined_text = " ".join(
        str(x or "")
        for x in [
            car_doc.get("notes"),
            car_doc.get("description"),
            purchase_doc.get("notes") if purchase_doc else "",
            purchase_doc.get("project") if purchase_doc else "",
            purchase_doc.get("desciption") if purchase_doc else "",
        ]
    ).lower()

    has_kadee = bool(car_doc.get("kadeeCouplers")) or ("kadee" in combined_text)
    has_metal_wheels = bool(car_doc.get("metalWheels")) or any(
        k in combined_text for k in ("metal wheel", "rp-25", "rp25", "turned metal")
    )

    dcc_mode = (car_doc.get("dccMode") or "").upper()
    if not dcc_mode:
        if "dcc" in combined_text and ("sound" in combined_text or "loksound" in combined_text or "tsunami" in combined_text):
            dcc_mode = "DCC_SOUND"
        elif "dcc" in combined_text:
            dcc_mode = "DCC_NON_SOUND"
        else:
            dcc_mode = "DC"

    return {
        "kadeeCouplers": has_kadee,
        "metalWheels": has_metal_wheels,
        "dccMode": dcc_mode,
        "decoderModel": car_doc.get("decoderModel"),
        "customDetails": (car_doc.get("notes") or "").strip(),
    }


def compute_upgrade_addons(
    mods: dict[str, Any], num_axles: int
) -> tuple[float, float, float, float]:
    """Return (coupler_addon, wheel_addon, dcc_decoder_addon, dcc_labor_addon)."""
    axles = num_axles if isinstance(num_axles, int) and num_axles > 0 else 4
    coupler_addon = KADEE_COUPLER_ADDON if mods["kadeeCouplers"] else 0.0
    wheel_addon = round(METAL_WHEEL_PER_AXLE_ADDON * axles, 2) if mods["metalWheels"] else 0.0

    dcc_mode = mods["dccMode"]
    if dcc_mode == "DCC_SOUND":
        decoder_addon = DCC_SOUND_DECODER_SPEAKER
        labor_addon = DCC_SOUND_LABOR
    elif dcc_mode == "DCC_NON_SOUND":
        decoder_addon = DCC_NON_SOUND_DECODER
        labor_addon = DCC_NON_SOUND_LABOR
    else:
        decoder_addon = 0.0
        labor_addon = 0.0

    return coupler_addon, wheel_addon, decoder_addon, labor_addon


# ---------------------------------------------------------------------------
# Gemini Agent: Search-Grounded Lookup + Structured JSON Extraction
# ---------------------------------------------------------------------------
def estimate_base_value(
    client: genai.Client, context: dict[str, Any]
) -> BaseValuationResult:
    prompt = f"""
Determine the current replacement cost (in USD) for the BASE model of this HO scale model railroad rolling stock item.
Do NOT include Kadee coupler, metal wheelset, or DCC upgrade add-ons in `base_retail_value` (those are calculated separately).
If the exact item is older or out of production, find current retail pricing for an equivalent modern HO scale model or recent secondary-market sold comps.

Item context:
{json.dumps(context, indent=2, default=str)}
"""

    # Step 1: Grounded search response
    search_resp = client.models.generate_content(
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(
           # tools=[{"google_search": {}}],
            thinking_config=types.ThinkingConfig(
                thinking_level=types.ThinkingLevel.LOW),
        ),
    )
    grounded_notes = search_resp.text or ""

    # Step 2: Enforce strict Pydantic JSON output from the grounded research
    struct_resp = client.models.generate_content(
        model=MODEL_ID,
        contents=(
            "Extract the valuation into the required JSON schema based strictly on this research:\n\n"
            + grounded_notes
            + "\n\nFallback item context:\n"
            + json.dumps(context, indent=2, default=str)
        ),
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=BaseValuationResult,
            thinking_config=types.ThinkingConfig(
                thinking_level=types.ThinkingLevel.LOW),
        ),
    )

    if struct_resp.parsed:
        return struct_resp.parsed
    return BaseValuationResult.model_validate_json(struct_resp.text)


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------
def run(limit: Optional[int] = None, refresh_existing: bool = False) -> None:
    mongo_uri = os.environ["MONGODB_URI"]
    gemini_api_key = os.environ["GEMINI_API_KEY"]

    mongo_client = MongoClient(mongo_uri)
    db = mongo_client[DB_NAME]
    rollingstocks_col = db["rollingstocks"]
    purchases_col = db["purchases"]
    repcost_col = db["replacementCosts"]

    # Ensure unique index on rollingstockId
    repcost_col.create_index("rollingstockId", unique=True)

    genai_client = genai.Client(api_key=gemini_api_key)

    existing_ids = set()
    if not refresh_existing:
        existing_ids = {
            doc["rollingstockId"]
            for doc in repcost_col.find({}, {"rollingstockId": 1})
            if "rollingstockId" in doc
        }

    cursor = rollingstocks_col.find({})
    if limit:
        cursor = cursor.limit(limit)

    ops: list[UpdateOne] = []
    now = datetime.now(timezone.utc)

    for car in cursor:
        car_id = car["_id"]
        if car_id in existing_ids:
            continue

        purchase = find_matching_purchase(purchases_col, car)
        mods = detect_modifications(car, purchase)

        raw_len = car.get("insideLength")
        try:
            inside_len_ft = float(raw_len) if raw_len not in (None, "") else None
        except (ValueError, TypeError):
            inside_len_ft = None

        num_axles = car.get("numAxles")
        if not isinstance(num_axles, int) or num_axles <= 0:
            num_axles = 4

        context = {
            "scale": "HO",
            "roadName": car.get("roadName"),
            "roadNumber": car.get("roadNumber"),
            "aarCode": car.get("aarCode"),
            "carType": car.get("description"),
            "insideLengthFt": inside_len_ft,
            "numAxles": num_axles,
            "manufacturer": purchase.get("manufacturer") if purchase else None,
            "itemNumber": purchase.get("item") if purchase else None,
            "purchaseDate": purchase.get("date") if purchase else None,
            "purchaseUnitCost": purchase.get("unitcost") if purchase else None,
            "project": purchase.get("project") if purchase else None,
        }

        try:
            valuation_res = estimate_base_value(genai_client, context)
            base_val = round(float(valuation_res.base_retail_value), 2)
            confidence = valuation_res.confidence
            method = valuation_res.method
            rationale = valuation_res.rationale
        except Exception as exc:
            base_val = round(float(purchase.get("unitcost") or 25.0), 2) if purchase else 25.0
            confidence = "LOW"
            method = "ESTIMATE"
            rationale = f"Fallback estimate due to agent error: {exc}"

        coupler_add, wheel_add, dcc_dec_add, dcc_lab_add = compute_upgrade_addons(
            mods, num_axles
        )
        rep_cost = round(base_val + coupler_add + wheel_add + dcc_dec_add + dcc_lab_add, 2)

        needs_review = (
            confidence == "LOW"
            or purchase is None
            or num_axles > 4
            or mods["dccMode"] == "DCC_SOUND"
        )

        doc = {
            "rollingstockId": car_id,
            "purchaseId": purchase["_id"] if purchase else None,
            "context": context,
            "modifications": mods,
            "repCost": rep_cost,
            "breakdown": {
                "baseRetailValue": base_val,
                "couplerAddOn": coupler_add,
                "wheelAddOn": wheel_add,
                "dccDecoderAddOn": dcc_dec_add,
                "dccLaborAddOn": dcc_lab_add,
            },
            "valuation": {
                "method": method,
                "confidence": confidence,
                "rationale": rationale,
                "needsManualReview": needs_review,
                "valuedAt": now,
                "agentVersion": AGENT_VERSION,
            },
        }

        ops.append(
            UpdateOne(
                {"rollingstockId": car_id},
                {"$set": doc},
                upsert=True,
            )
        )
        print(f"Prepared {car.get('roadName')} #{car.get('roadNumber')} -> ${rep_cost:.2f} ({confidence})")
        time.sleep(8)
    if ops:
        result = repcost_col.bulk_write(ops, ordered=False)
        print(
            f"Done. Upserted: {result.upserted_count}, Modified: {result.modified_count}"
        )
    else:
        print("No new rolling stock records to process.")


if __name__ == "__main__":
    # Test with limit=5 first before running across your full roster
    run(limit=250, refresh_existing=False)
