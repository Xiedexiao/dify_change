"""
Exception classes for parameter extractor with followup node.
"""


class ParameterExtractorWithFollowupNodeError(Exception):
    """
    Base class for parameter extractor with followup node errors.
    """


class InvalidInvokeResultError(ParameterExtractorWithFollowupNodeError):
    """
    Invalid invoke result error.
    """


class InvalidModelTypeError(ParameterExtractorWithFollowupNodeError):
    """
    Invalid model type error.
    """


class InvalidModelModeError(ParameterExtractorWithFollowupNodeError):
    """
    Invalid model mode error.
    """


class InvalidTextContentTypeError(ParameterExtractorWithFollowupNodeError):
    """
    Invalid text content type error.
    """


class ModelSchemaNotFoundError(ParameterExtractorWithFollowupNodeError):
    """
    Model schema not found error.
    """


class InvalidNumberOfParametersError(ParameterExtractorWithFollowupNodeError):
    """
    Invalid number of parameters error.
    """


class RequiredParameterMissingError(ParameterExtractorWithFollowupNodeError):
    """
    Required parameter missing error.
    """


class InvalidSelectValueError(ParameterExtractorWithFollowupNodeError):
    """
    Invalid select value error.
    """


class InvalidNumberValueError(ParameterExtractorWithFollowupNodeError):
    """
    Invalid number value error.
    """


class InvalidBoolValueError(ParameterExtractorWithFollowupNodeError):
    """
    Invalid bool value error.
    """


class InvalidStringValueError(ParameterExtractorWithFollowupNodeError):
    """
    Invalid string value error.
    """


class InvalidArrayValueError(ParameterExtractorWithFollowupNodeError):
    """
    Invalid array value error.
    """


class MaxFollowupAttemptsReachedError(ParameterExtractorWithFollowupNodeError):
    """
    Max followup attempts reached error.
    """


class FollowupPromptGenerationError(ParameterExtractorWithFollowupNodeError):
    """
    Followup prompt generation error.
    """