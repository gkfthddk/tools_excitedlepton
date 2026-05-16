import pytest
from utils.datacard_builder import normalize_model_list, DEFAULT_MODELS, SUPPORTED_MODELS

def test_normalize_model_list_none_no_default():
    """Test that None returns DEFAULT_MODELS when no default is provided."""
    # DEFAULT_MODELS = ["dijet", "vv", "atlas"]
    assert normalize_model_list(None) == DEFAULT_MODELS

def test_normalize_model_list_none_with_default():
    """Test that None returns the provided default (filtered and deduplicated)."""
    custom_default = ["dijet3", "dijet3", "invalid"]
    # Should deduplicate dijet3 and filter out invalid
    assert normalize_model_list(None, default=custom_default) == ["dijet3"]

def test_normalize_model_list_empty():
    """Test that an empty list returns an empty list."""
    assert normalize_model_list([]) == []

def test_normalize_model_list_valid():
    """Test with a standard list of supported models."""
    models = ["dijet", "vv"]
    assert normalize_model_list(models) == ["dijet", "vv"]

def test_normalize_model_list_duplicates():
    """Test that duplicates are removed while preserving order."""
    models = ["vv", "dijet", "vv", "atlas", "dijet"]
    assert normalize_model_list(models) == ["vv", "dijet", "atlas"]

def test_normalize_model_list_unsupported():
    """Test that unsupported models are filtered out."""
    models = ["dijet", "unsupported_model", "atlas"]
    assert normalize_model_list(models) == ["dijet", "atlas"]

def test_normalize_model_list_mixed():
    """Test with duplicates, unsupported models, and supported models."""
    models = ["dijet3", "invalid", "dijet3", "vv", "atlas", "vv"]
    # dijet3 (kept), invalid (skipped), dijet3 (seen), vv (kept), atlas (kept), vv (seen)
    assert normalize_model_list(models) == ["dijet3", "vv", "atlas"]

def test_normalize_model_list_all_unsupported():
    """Test that a list of only unsupported models returns an empty list."""
    models = ["mod1", "mod2"]
    assert normalize_model_list(models) == []
