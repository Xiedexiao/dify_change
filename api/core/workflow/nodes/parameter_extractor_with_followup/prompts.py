"""
Prompts for parameter extractor with followup node.
"""

# Base prompts from original parameter extractor
CHAT_EXAMPLE = [
    {
        "user": {
            "query": "I want to book a flight from Tokyo to Paris on 2023-10-15",
            "json": {
                "type": "object",
                "properties": {
                    "origin": {"type": "string", "description": "departure city"},
                    "destination": {"type": "string", "description": "arrival city"},
                    "date": {"type": "string", "description": "departure date"},
                },
                "required": ["origin", "destination", "date"],
            },
        },
        "assistant": {"json": {"origin": "Tokyo", "destination": "Paris", "date": "2023-10-15"}},
    }
]

CHAT_GENERATE_JSON_USER_MESSAGE_TEMPLATE = """Based on the following JSON structure: {structure}
Extract parameters from the following text:
{text}"""

COMPLETION_GENERATE_JSON_PROMPT = """
# Role
You are a data processor. Extract parameters from natural language text based on the required JSON structure.

# Background Information
{histories}

# Task
Extract parameters from the following text according to the JSON structure requirements.

{instruction}

# JSON Structure
{structure}

# Text to Process
{text}

# Output Format
Only return the JSON result without any additional explanation.

JSON:
"""

FUNCTION_CALLING_EXTRACTOR_EXAMPLE = [
    {
        "user": {"query": "I want to book a flight from Tokyo to Paris on 2023-10-15"},
        "assistant": {
            "text": "I'll extract the flight booking parameters from your request.",
            "function_call": {
                "name": "extract_parameters",
                "parameters": {"origin": "Tokyo", "destination": "Paris", "date": "2023-10-15"},
            },
        },
    }
]

FUNCTION_CALLING_EXTRACTOR_NAME = "extract_parameters"
FUNCTION_CALLING_EXTRACTOR_SYSTEM_PROMPT = """# Role
You are a parameter extraction assistant. Extract structured parameters from natural language text according to the specified schema.

# Background Information
{histories}

# Instructions
{instruction}

# Guidelines
- Extract parameters accurately according to the schema
- If a parameter cannot be determined from the text, do not include it in the result
- Use the function call to return the extracted parameters
"""

FUNCTION_CALLING_EXTRACTOR_USER_TEMPLATE = """{content}

Please extract parameters according to this structure: {structure}"""

# New prompts for followup functionality
FOLLOWUP_PROMPT_GENERATION_SYSTEM = """# Role
You are a conversational assistant specialized in generating followup questions to collect missing parameters.

# Task
Generate a natural, conversational followup question to ask the user for missing or unclear parameters.

# Guidelines
- Be polite and conversational
- Ask for specific missing parameters
- Provide context about why the parameter is needed
- Keep the question concise and clear
- Use natural language, not technical terms
"""

FOLLOWUP_PROMPT_GENERATION_USER_TEMPLATE = """I need to collect the following missing parameter(s) from the user:

Missing Parameters:
{missing_parameters}

Parameter Descriptions:
{parameter_descriptions}

Original User Query: {original_query}

Please generate a natural followup question to ask the user for the missing information. The question should be in Chinese and be conversational and helpful."""

DEFAULT_FOLLOWUP_TEMPLATE = """抱歉，我需要更多信息来完成您的请求。请提供以下参数：

{missing_parameters_list}

请提供这些信息，以便我为您继续处理。"""