"""Tests for model card summarizer."""

import json
import tempfile

import pytest
import yaml

from src.summarizer import summarize_model_card


class TestSummarizeModelCard:
    """Tests for summarize_model_card function."""

    def test_parse_json_model_card(self):
        """Test parsing a JSON model card."""
        model_card = {
            "model_details": {"name": "Test Model", "version": "1.0.0", "owner": "Test Team"},
            "risks": {
                "bias": "May exhibit gender bias in hiring decisions",
                "security": "Vulnerable to adversarial attacks",
                "fairness": "Disparate performance across age groups",
            },
        }
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(model_card, f)
            f.flush()
            result = summarize_model_card(f.name)

        assert "Test Model" in result
        assert "1.0.0" in result

    def test_parse_yaml_model_card(self):
        """Test parsing a YAML model card."""
        model_card = {
            "model_details": {"name": "YAML Model", "version": "2.0.0"},
            "risks": {"privacy": "May memorize training data"},
        }
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            yaml.dump(model_card, f)
            f.flush()
            result = summarize_model_card(f.name)

        assert "YAML Model" in result

    def test_extract_risk_information(self):
        """Test extraction of risk information."""
        model_card = {
            "model_details": {"name": "Risk Model"},
            "risks": {
                "bias": "Significant gender bias in outputs",
                "security": "Susceptible to prompt injection",
                "privacy": "Potential data leakage",
                "fairness": "Unequal performance across demographics",
            },
        }
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(model_card, f)
            f.flush()
            result = summarize_model_card(f.name)

        assert "gender bias" in result.lower() or "bias" in result.lower()
        assert "security" in result.lower()
        assert "privacy" in result.lower()

    def test_handle_missing_sections(self):
        """Test handling of model cards with missing sections."""
        model_card = {"model_details": {"name": "Minimal Model"}}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(model_card, f)
            f.flush()
            result = summarize_model_card(f.name)

        assert "Minimal Model" in result

    def test_empty_risks_section(self):
        """Test handling of empty risks section."""
        model_card = {"model_details": {"name": "Safe Model"}, "risks": {}}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(model_card, f)
            f.flush()
            result = summarize_model_card(f.name)

        assert "Safe Model" in result
        assert "no risks" in result.lower() or "risk" not in result.lower()

    def test_file_not_found(self):
        """Test handling of non-existent file."""
        with pytest.raises(FileNotFoundError):
            summarize_model_card("/nonexistent/path/model_card.json")

    def test_invalid_file_format(self):
        """Test handling of invalid file format."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("not valid json or yaml")
            f.flush()
            with pytest.raises(ValueError):
                summarize_model_card(f.name)


class TestCLIMain:
    """Tests for CLI main function."""

    def test_cli_help(self, capsys):
        """Test CLI help output."""
        import sys
        from src.cli import main

        sys.argv = ["cli", "--help"]
        result = main()
        assert result == 0

    def test_cli_with_file(self):
        """Test CLI with valid model card file."""
        import sys
        from src.cli import main

        model_card = {"model_details": {"name": "CLI Test Model"}, "risks": {"bias": "Test bias"}}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(model_card, f)
            f.flush()
            sys.argv = ["cli", f.name]
            result = main()
            assert result == 0

    def test_ethical_considerations(self):
        """Test extraction of ethical considerations."""
        model_card = {
            "model_details": {"name": "Ethical Model"},
            "ethical_considerations": {
                "bias": "May reflect societal biases",
                "misuse": "Could be used for harmful purposes",
            },
        }
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(model_card, f)
            f.flush()
            result = summarize_model_card(f.name)

        assert "Ethical Considerations" in result
        assert "bias" in result.lower()

    def test_datasets_section(self):
        """Test extraction of datasets."""
        model_card = {
            "model_details": {"name": "Dataset Model"},
            "dataset": [
                {"name": "Training Data", "link": "https://example.com"},
                {"name": "Test Data"},
            ],
        }
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(model_card, f)
            f.flush()
            result = summarize_model_card(f.name)

        assert "Datasets" in result
        assert "Training Data" in result

    def test_cli_value_error(self):
        """Test CLI handles ValueError from invalid format."""
        import sys
        from src.cli import main

        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("invalid")
            f.flush()
            sys.argv = ["cli", f.name]
            result = main()
            assert result == 1

    def test_model_with_description(self):
        """Test model details with description."""
        model_card = {
            "model_details": {"name": "Full Model", "description": "A comprehensive description"}
        }
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(model_card, f)
            f.flush()
            result = summarize_model_card(f.name)

        assert "Full Model" in result
        assert "comprehensive description" in result
