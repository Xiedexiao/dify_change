import json
from unittest.mock import MagicMock

import pytest

from core.model_runtime.entities.llm_entities import LLMResult, LLMUsage
from core.model_runtime.entities.message_entities import AssistantPromptMessage
from core.workflow.entities.variable_pool import VariablePool
from core.workflow.entities.workflow_node_execution import WorkflowNodeExecutionStatus
from core.workflow.nodes.parameter_extractor_with_followup.entities import (
    FollowupConfig,
    ParameterConfig,
    ParameterExtractorWithFollowupNodeData,
)
from core.workflow.nodes.parameter_extractor_with_followup.parameter_extractor_with_followup_node import (
    ParameterExtractorWithFollowupNode,
)
from core.workflow.nodes.llm.entities import ModelConfig
from models.workflow import WorkflowNodeExecutionStatus as DbWorkflowNodeExecutionStatus


@pytest.fixture
def parameter_extractor_with_followup_node():
    config = {
        "id": "test-node",
        "data": {
            "title": "Test Parameter Extractor with Followup",
            "model": {
                "provider": "openai",
                "name": "gpt-3.5-turbo",
                "mode": "chat",
                "completion_params": {}
            },
            "query": ["user_input"],
            "parameters": [
                {
                    "name": "name",
                    "type": "string",
                    "description": "用户姓名",
                    "required": True
                },
                {
                    "name": "age",
                    "type": "number",
                    "description": "用户年龄",
                    "required": True
                }
            ],
            "instruction": "请从用户输入中提取姓名和年龄信息",
            "reasoning_mode": "function_call",
            "followup": {
                "enabled": True,
                "max_attempts": 3,
                "prompt_generation_model": None,
                "custom_prompt_template": None
            }
        }
    }
    
    node = ParameterExtractorWithFollowupNode(
        id="test-node",
        config=config,
        graph_init_params=MagicMock(),
        graph_runtime_state=MagicMock()
    )
    
    # Mock variable pool
    variable_pool = MagicMock(spec=VariablePool)
    variable_pool.get.return_value = MagicMock(text="我叫张三")
    variable_pool.convert_template.return_value = MagicMock(text="请从用户输入中提取姓名和年龄信息")
    node.graph_runtime_state.variable_pool = variable_pool
    
    return node


def test_parameter_config_validation():
    """Test parameter configuration validation."""
    # Test valid parameter
    param = ParameterConfig(
        name="test_param",
        type="string",
        description="Test parameter",
        required=True
    )
    assert param.name == "test_param"
    assert param.type == "string"
    
    # Test reserved name validation
    with pytest.raises(ValueError, match="Invalid parameter name"):
        ParameterConfig(
            name="__need_followup",
            type="string",
            description="Test",
            required=False
        )


def test_followup_config():
    """Test followup configuration."""
    config = FollowupConfig(
        enabled=True,
        max_attempts=5,
        prompt_generation_model=None,
        custom_prompt_template="缺少参数：{missing_parameters_list}"
    )
    
    assert config.enabled is True
    assert config.max_attempts == 5
    assert config.custom_prompt_template is not None


def test_parameter_extractor_with_followup_node_data():
    """Test parameter extractor with followup node data."""
    data = {
        "title": "Test Node",
        "model": {
            "provider": "openai",
            "name": "gpt-3.5-turbo",
            "mode": "chat",
            "completion_params": {}
        },
        "query": ["user_input"],
        "parameters": [
            {
                "name": "name",
                "type": "string",
                "description": "用户姓名",
                "required": True
            }
        ],
        "instruction": "提取姓名",
        "reasoning_mode": "function_call",
        "followup": {
            "enabled": True,
            "max_attempts": 3
        }
    }
    
    node_data = ParameterExtractorWithFollowupNodeData.model_validate(data)
    assert node_data.title == "Test Node"
    assert len(node_data.parameters) == 1
    assert node_data.followup.enabled is True
    assert node_data.followup.max_attempts == 3


def test_missing_required_parameters_detection(parameter_extractor_with_followup_node):
    """Test detection of missing required parameters."""
    node = parameter_extractor_with_followup_node
    node_data = node._node_data
    
    # Test with missing required parameter
    result = {"name": "张三"}  # Missing age
    missing = node._get_missing_required_parameters(node_data, result)
    assert "age" in missing
    assert "name" not in missing
    
    # Test with all parameters present
    result = {"name": "张三", "age": 25}
    missing = node._get_missing_required_parameters(node_data, result)
    assert len(missing) == 0


def test_default_followup_question_generation(parameter_extractor_with_followup_node):
    """Test default followup question generation."""
    node = parameter_extractor_with_followup_node
    node_data = node._node_data
    
    missing_parameters = ["age"]
    followup_question = node._generate_default_followup_question(node_data, missing_parameters)
    
    assert "年龄" in followup_question
    assert "age" in followup_question
    assert "请您提供" in followup_question or "请提供" in followup_question


def test_json_schema_generation(parameter_extractor_with_followup_node):
    """Test JSON schema generation."""
    node = parameter_extractor_with_followup_node
    node_data = node._node_data
    
    schema = node_data.get_parameter_json_schema()
    
    assert schema["type"] == "object"
    assert "properties" in schema
    assert "required" in schema
    
    assert "name" in schema["properties"]
    assert "age" in schema["properties"]
    assert schema["properties"]["name"]["type"] == "string"
    assert schema["properties"]["age"]["type"] == "number"
    
    assert "name" in schema["required"]
    assert "age" in schema["required"]


def test_parameter_validation(parameter_extractor_with_followup_node):
    """Test parameter validation."""
    node = parameter_extractor_with_followup_node
    node_data = node._node_data
    
    # Test valid result
    result = {"name": "张三", "age": 25}
    validated = node._validate_result(node_data, result)
    assert validated == result
    
    # Test invalid number type
    result = {"name": "张三", "age": "not_a_number"}
    with pytest.raises(Exception):  # Should raise InvalidNumberValueError
        node._validate_result(node_data, result)


def test_result_transformation(parameter_extractor_with_followup_node):
    """Test result transformation."""
    node = parameter_extractor_with_followup_node
    node_data = node._node_data
    
    # Test with valid data
    result = {"name": "张三", "age": 25}
    transformed = node._transform_result(node_data, result)
    
    assert transformed["name"] == "张三"
    assert transformed["age"] == 25
    
    # Test with missing data (should get defaults)
    result = {}
    transformed = node._transform_result(node_data, result)
    
    assert transformed["name"] == ""
    assert transformed["age"] == 0


if __name__ == "__main__":
    pytest.main([__file__])