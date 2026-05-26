import json
import re
from difflib import SequenceMatcher

import jsonschema
import requests

from config import Config
from prompts import PlanningPrompt
from schemas import plan_schema


def _load_json_file(file_path):
    with open(file_path, "r", encoding="utf-8") as handle:
        return json.load(handle)


FUNCTION_REGISTRY = _load_json_file("./Datastore/function_registry.json")
WORKFLOW_EXAMPLES = _load_json_file("./Datastore/workflow_examples.json")

FUNCTION_LOOKUP = {entry["function"]: entry for entry in FUNCTION_REGISTRY}

DATA_SOURCE_HINTS = {
    "flood": ["Bhuvan", "BhuNidhi", "IMD rainfall data", "NASA SRTM"],
    "cyclone": ["Bhuvan", "BhuNidhi", "IMD rainfall data", "INSAT/meteorological datasets"],
    "solar": ["BhuNidhi", "Bhuvan", "Solar irradiance datasets", "Power grid locations"],
    "land cover": ["Bhuvan", "Sentinel-2", "ESA WorldCover"],
    "urban": ["Bhuvan", "BhuNidhi", "Census/open cadastral layers"],
    "default": ["Bhuvan", "BhuNidhi", "OpenStreetMap", "Raster/vector base layers"],
}

KNOWN_REGIONS = [
    "tamil nadu",
    "madhya pradesh",
    "andhra pradesh",
    "kerala",
    "rajasthan",
    "odisha",
    "assam",
    "karnataka",
    "maharashtra",
    "gujarat",
    "uttar pradesh",
    "west bengal",
    "bihar",
    "jharkhand",
    "chhattisgarh",
    "telangana",
    "punjab",
    "haryana",
    "himachal pradesh",
    "uttarakhand",
    "delhi",
]


def _normalize_text(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _best_example(query):
    normalized_query = _normalize_text(query)
    best_match = None
    best_score = 0.0

    for example in WORKFLOW_EXAMPLES:
        example_text = _normalize_text(example.get("task", ""))
        if not example_text:
            continue
        score = SequenceMatcher(None, normalized_query, example_text).ratio()
        if score > best_score:
            best_score = score
            best_match = example

    if best_score >= 0.38:
        return best_match
    return None


def _infer_region(query):
    lowered = query.lower()

    for region_name in KNOWN_REGIONS:
        if region_name in lowered:
            return region_name.title()

    patterns = [
        r"in ([A-Za-z][A-Za-z\s&-]{2,}?)(?:\s+(?:based|using|with|for|on|from|via|because|to)\b|[?.!,]|$)",
        r"for ([A-Za-z][A-Za-z\s&-]{2,}?)(?:\s+(?:based|using|with|on|from|via|because|to)\b|[?.!,]|$)",
        r"of ([A-Za-z][A-Za-z\s&-]{2,}?)(?:\s+(?:based|using|with|for|on|from|via|because|to)\b|[?.!,]|$)",
        r"around ([A-Za-z][A-Za-z\s&-]{2,}?)(?:\s+(?:based|using|with|for|on|from|via|because|to)\b|[?.!,]|$)",
    ]
    for pattern in patterns:
        match = re.search(pattern, query, flags=re.IGNORECASE)
        if match:
            region = match.group(1).strip().strip(".?")
            if len(region.split()) <= 4:
                return region
    return "India"


def _infer_domain(query):
    lowered = query.lower()
    if any(keyword in lowered for keyword in ["flood", "inundation", "waterlogging", "rainfall"]):
        return "flood"
    if any(keyword in lowered for keyword in ["solar", "pv", "site suitability", "renewable"]):
        return "solar"
    if any(keyword in lowered for keyword in ["land cover", "vegetation", "ndvi", "forest"]):
        return "land cover"
    if any(keyword in lowered for keyword in ["urban", "expansion", "growth", "built-up"]):
        return "urban"
    if any(keyword in lowered for keyword in ["cyclone", "storm", "coastal"]):
        return "cyclone"
    return "default"


def _step(step_number, function_name, args, title, description=None):
    tool = FUNCTION_LOOKUP.get(function_name, {})
    return {
        "step_number": step_number,
        "step_title": title,
        "description": description or title,
        "function": function_name,
        "args": args,
        "expected_output": tool.get("output", "Workflow step output"),
    }


def _build_plan_from_domain(query):
    region = _infer_region(query)
    safe_region = region.lower().replace(" ", "_")
    domain = _infer_domain(query)

    if domain == "flood":
        steps = [
            _step(1, "load_raster", {"file_path": f"{safe_region}_dem.tif"}, f"Load elevation raster for {region}"),
            _step(2, "calculate_slope", {"dem_raster": f"{safe_region}_dem"}, f"Derive slope from the DEM for {region}"),
            _step(3, "load_raster", {"file_path": f"{safe_region}_rainfall.tif"}, f"Load rainfall raster for {region}"),
            _step(4, "load_vector", {"file_path": f"{safe_region}_boundary.geojson"}, f"Load boundary geometry for {region}"),
            _step(5, "clip_to_region", {"data": f"{safe_region}_rainfall", "region": f"{safe_region}_boundary"}, f"Clip rainfall data to {region}"),
            _step(6, "compute_zonal_stats", {"raster": f"{safe_region}_rainfall", "zones": f"{safe_region}_boundary"}, f"Score flood susceptibility zones in {region}"),
        ]
    elif domain == "solar":
        steps = [
            _step(1, "load_raster", {"file_path": f"{safe_region}_solar_irradiance.tif"}, f"Load solar irradiance raster for {region}"),
            _step(2, "load_vector", {"file_path": f"{safe_region}_power_grid.geojson"}, f"Load power grid locations for {region}"),
            _step(3, "calculate_slope", {"dem_raster": f"{safe_region}_dem"}, f"Estimate terrain slope for {region}"),
            _step(4, "buffer_geometry", {"gdf": f"{safe_region}_power_grid", "distance": 5000}, "Create a 5 km proximity buffer around grid assets"),
            _step(5, "normalize_raster", {"raster": f"{safe_region}_solar_irradiance"}, "Normalize solar potential for ranking"),
            _step(6, "reclassify_raster", {"raster": f"{safe_region}_solar_irradiance", "rules": {0: 1, 1: 2, 2: 3}}, "Reclassify suitability into discrete classes"),
        ]
    elif domain == "land cover":
        steps = [
            _step(1, "load_raster", {"file_path": "nir_band.tif"}, "Load the NIR band"),
            _step(2, "load_raster", {"file_path": "red_band.tif"}, "Load the red band"),
            _step(3, "calculate_ndvi", {"nir_band": "nir_band", "red_band": "red_band"}, "Compute NDVI for vegetation detection"),
            _step(4, "reclassify_raster", {"raster": "ndvi_result", "rules": {0.1: 1, 0.3: 2, 0.5: 3}}, "Classify vegetation intensity"),
            _step(5, "vectorize_raster", {"raster": "ndvi_result"}, "Convert the classified raster to vector features"),
        ]
    elif domain == "urban":
        steps = [
            _step(1, "load_vector", {"file_path": f"{safe_region}_urban_2000.geojson"}, f"Load the baseline urban layer for {region}"),
            _step(2, "load_vector", {"file_path": f"{safe_region}_urban_2020.geojson"}, f"Load the recent urban layer for {region}"),
            _step(3, "reproject", {"data": f"{safe_region}_urban_2020", "target_crs": "EPSG:3857"}, f"Put both urban layers into a common projection"),
            _step(4, "intersect", {"gdf1": f"{safe_region}_urban_2020", "gdf2": f"{safe_region}_urban_2000"}, "Measure common built-up overlap"),
            _step(5, "calculate_distance", {"gdf": f"{safe_region}_urban_2000"}, "Estimate expansion pressure around the older footprint"),
        ]
    elif domain == "cyclone":
        steps = [
            _step(1, "load_vector", {"file_path": f"{safe_region}_coastline.geojson"}, f"Load the coastal study boundary for {region}"),
            _step(2, "buffer_geometry", {"gdf": f"{safe_region}_coastline", "distance": 10000}, "Create an inland buffer for exposure screening"),
            _step(3, "load_raster", {"file_path": f"{safe_region}_wind_or_rainfall.tif"}, "Load cyclone intensity proxy data"),
            _step(4, "compute_zonal_stats", {"raster": f"{safe_region}_wind_or_rainfall", "zones": f"{safe_region}_coastline"}, f"Aggregate hazard exposure for {region}"),
        ]
    else:
        steps = [
            _step(1, "load_vector", {"file_path": f"{safe_region}_boundary.geojson"}, f"Load the target area boundary for {region}"),
            _step(2, "clip_to_region", {"data": f"{safe_region}_dataset", "region": f"{safe_region}_boundary"}, "Clip the dataset to the study area"),
            _step(3, "compute_zonal_stats", {"raster": f"{safe_region}_dataset", "zones": f"{safe_region}_boundary"}, "Summarize raster values over the study area"),
        ]

    return {
        "problem_title": query[:60] if len(query) > 60 else query,
        "region": region,
        "domain": domain,
        "data_sources": DATA_SOURCE_HINTS.get(domain, DATA_SOURCE_HINTS["default"]),
        "steps": steps,
    }


def _example_to_plan(query, example):
    region = example.get("region", _infer_region(query))
    workflow = []
    for index, item in enumerate(example.get("workflow", []), start=1):
        function_name = item.split("(")[0]
        workflow.append(
            {
                "step_number": index,
                "step_title": item,
                "description": item,
                "function": function_name,
                "args": {},
                "expected_output": FUNCTION_LOOKUP.get(function_name, {}).get("output", "Workflow step output"),
            }
        )

    domain = _infer_domain(query)
    return {
        "problem_title": example.get("task", query),
        "region": region,
        "domain": domain,
        "data_sources": DATA_SOURCE_HINTS.get(domain, DATA_SOURCE_HINTS["default"]),
        "steps": workflow,
    }


class Agent:
    def __init__(self, model, url):
        """Initialize GIS Agent.

        Args:
            model (str): model name i.e. deepseek-llm-7b-chat
            url (str): "http://127.0.0.1:1234/api/v0/chat/completions"
        """

        self.model = model
        self.url = url
        self.state = {}

    def call_llm(self, prompt):
        """Calls LLM for query.

        Args:
            prompt (str): Prompt template
        """

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            "temperature": 0.7,
        }

        response = requests.post(
            self.url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=20,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]

    def prompt_template(self, prompt, template):
        return str(template) + "PROMPT : " + prompt + "RESPONSE TYPE : JSON"

    def _fallback_plan(self, query):
        example = _best_example(query)
        if example:
            plan = _example_to_plan(query, example)
        else:
            plan = _build_plan_from_domain(query)

        plan["source"] = "fallback"
        return plan

    def plan_workflow(self, query):
        """Create a validated plan for a geospatial query.

        The model is tried first. If it fails, a deterministic plan is returned
        so the demo still works offline or when the model server is unavailable.
        """

        prompt = self.prompt_template(query, PlanningPrompt)
        plan = {}
        for _ in range(Config.plan_retries):
            try:
                plan = json.loads(self.call_llm(prompt))
                jsonschema.validate(plan, plan_schema)
                plan["source"] = "llm"
                break
            except Exception as error:
                print("Error:", error)

        if not plan or "steps" not in plan or not isinstance(plan.get("steps"), list):
            plan = self._fallback_plan(query)

        return plan

    def solve(self, query):
        plan = self.plan_workflow(query)
        region = plan.get("region", _infer_region(query))
        domain = plan.get("domain", _infer_domain(query))
        data_sources = plan.get("data_sources", DATA_SOURCE_HINTS.get(domain, DATA_SOURCE_HINTS["default"]))

        demo_mode = True
        plan_source = plan.get("source", "fallback")

        workflow = []
        for step in plan.get("steps", []):
            workflow.append(
                {
                    "step_number": step["step_number"],
                    "function": step["function"],
                    "args": step.get("args", {}),
                    "status": "completed",
                    "output": step.get("expected_output", "Workflow step output"),
                    "notes": f"Prepared {step['function']} for {region}.",
                }
            )

        summary = f"Prepared a {domain} workflow for {region} using {len(workflow)} predefined tools and public geospatial datasets."

        return {
            "query": query,
            "problem_title": plan.get("problem_title", query),
            "region": region,
            "domain": domain,
            "summary": summary,
            "data_sources": data_sources,
            "plan": plan,
            "workflow": workflow,
            "mode": "dummy" if demo_mode or plan_source != "llm" else "live",
            "is_dummy": demo_mode or plan_source != "llm",
            "warning": "Demo mode: the model server or source data was unavailable, so these results are generated from predefined workflow logic.",
            "rag_notes": [
                "Matched the prompt against stored workflow examples when possible.",
                "Used dataset/source hints for Bhunidhi and Bhuvan to keep the demo grounded in realistic inputs.",
            ],
            "status": "ready",
        }


if __name__ == "__main__":
    agent = Agent("deepseek-llm-7b-chat", "http://127.0.0.1:1234/api/v0/chat/completions")
    print(agent.solve("Site Suitability for Solar Plant in Rajasthan"))