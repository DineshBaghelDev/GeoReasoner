plan_schema = {
    "type": "object",
    "properties": {
        "problem_title": {
            "type": "string",
            "minLength": 1
        },
        "steps": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "properties": {
                    "step_number": {
                        "type": "integer",
                        "minimum": 1
                    },
                    "step_title": {
                        "type": "string",
                        "minLength": 1
                    },
                    "description": {
                        "type": "string",
                        "minLength": 1
                    }
                },
                "required": ["step_number", "step_title", "description"],
                "additionalProperties": False
            }
        }
    },
    "required": ["problem_title", "steps"],
    "additionalProperties": False
}