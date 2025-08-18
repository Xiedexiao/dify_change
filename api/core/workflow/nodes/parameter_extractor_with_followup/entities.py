from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, field_validator

from core.prompt.entities.advanced_prompt_entities import MemoryConfig
from core.workflow.nodes.base import BaseNodeData
from core.workflow.nodes.llm import ModelConfig, VisionConfig


class _ParameterConfigError(Exception):
    pass


class ParameterConfig(BaseModel):
    """
    Parameter Config.
    """

    name: str
    type: Literal["string", "number", "bool", "select", "array[string]", "array[number]", "array[object]"]
    options: Optional[list[str]] = None
    description: str
    required: bool

    @field_validator("name", mode="before")
    @classmethod
    def validate_name(cls, value) -> str:
        if not value:
            raise ValueError("Parameter name is required")
        if value in {"__reason", "__is_success", "__followup_count", "__need_followup"}:
            raise ValueError("Invalid parameter name, __reason, __is_success, __followup_count and __need_followup are reserved")
        return str(value)

    def is_array_type(self) -> bool:
        return self.type in ("array[string]", "array[number]", "array[object]")

    def element_type(self) -> Literal["string", "number", "object"]:
        if self.type == "array[number]":
            return "number"
        elif self.type == "array[string]":
            return "string"
        elif self.type == "array[object]":
            return "object"
        else:
            raise _ParameterConfigError(f"{self.type} is not array type.")


class FollowupConfig(BaseModel):
    """
    Followup configuration for parameter extraction.
    """
    
    enabled: bool = True
    max_attempts: int = Field(default=3, ge=1, le=10)
    prompt_generation_model: Optional[ModelConfig] = None
    custom_prompt_template: Optional[str] = None


class ParameterExtractorWithFollowupNodeData(BaseNodeData):
    """
    Parameter Extractor with Followup Node Data.
    """

    model: ModelConfig
    query: list[str]
    parameters: list[ParameterConfig]
    instruction: Optional[str] = None
    memory: Optional[MemoryConfig] = None
    reasoning_mode: Literal["function_call", "prompt"]
    vision: VisionConfig = Field(default_factory=VisionConfig)
    followup: FollowupConfig = Field(default_factory=FollowupConfig)

    @field_validator("reasoning_mode", mode="before")
    @classmethod
    def set_reasoning_mode(cls, v) -> str:
        return v or "function_call"

    def get_parameter_json_schema(self) -> dict:
        """
        Get parameter json schema.

        :return: parameter json schema
        """
        parameters: dict[str, Any] = {"type": "object", "properties": {}, "required": []}

        for parameter in self.parameters:
            parameter_schema: dict[str, Any] = {"description": parameter.description}

            if parameter.type in {"string", "select"}:
                parameter_schema["type"] = "string"
            elif parameter.type.startswith("array"):
                parameter_schema["type"] = "array"
                nested_type = parameter.type[6:-1]
                parameter_schema["items"] = {"type": nested_type}
            else:
                parameter_schema["type"] = parameter.type

            if parameter.type == "select":
                parameter_schema["enum"] = parameter.options

            parameters["properties"][parameter.name] = parameter_schema

            if parameter.required:
                parameters["required"].append(parameter.name)

        return parameters