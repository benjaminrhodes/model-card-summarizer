"""Model card summarizer module."""

import json
import sys
from pathlib import Path

import yaml


def load_model_card(file_path: str) -> dict:
    """Load a model card from JSON or YAML file."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Model card file not found: {file_path}")

    with open(path) as f:
        content = f.read()

    if path.suffix.lower() == ".json":
        return json.loads(content)
    elif path.suffix.lower() in (".yaml", ".yml"):
        return yaml.safe_load(content) or {}
    else:
        raise ValueError(f"Unsupported file format: {path.suffix}")


def summarize_model_card(file_path: str) -> str:
    """Generate a human-readable risk summary from a model card."""
    card = load_model_card(file_path)

    lines = []
    lines.append("=" * 50)
    lines.append("MODEL CARD SUMMARY")
    lines.append("=" * 50)

    details = card.get("model_details", {})
    if details:
        lines.append("\n## Model Details")
        if name := details.get("name"):
            lines.append(f"- **Name**: {name}")
        if version := details.get("version"):
            lines.append(f"- **Version**: {version}")
        if owner := details.get("owner"):
            lines.append(f"- **Owner**: {owner}")
        if description := details.get("description"):
            lines.append(f"- **Description**: {description}")

    risks = card.get("risks", {})
    if risks:
        lines.append("\n## Risk Assessment")
        for risk_type, risk_description in risks.items():
            if risk_description:
                lines.append(f"- **{risk_type.title()}**: {risk_description}")
    else:
        lines.append("\n## Risk Assessment")
        lines.append("- No risks identified")

    ethics = card.get("ethical_considerations", {})
    if ethics:
        lines.append("\n## Ethical Considerations")
        for key, value in ethics.items():
            if value:
                lines.append(f"- **{key.title()}**: {value}")

    datasets = card.get("dataset", [])
    if datasets:
        lines.append("\n## Datasets")
        for ds in datasets if isinstance(datasets, list) else [datasets]:
            if isinstance(ds, dict):
                lines.append(f"- {ds.get('name', 'Unnamed dataset')}")

    return "\n".join(lines)


def main():
    """CLI entry point."""
    if len(sys.argv) < 2 or sys.argv[1] == "--help" or sys.argv[1] == "-h":
        print("Usage: model-card-summarizer <model-card.json|yaml>")
        print("Generate risk summaries from model cards (ML model documentation)")
        return 0

    file_path = sys.argv[1]

    try:
        summary = summarize_model_card(file_path)
        print(summary)
        return 0
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except (json.JSONDecodeError, yaml.YAMLError) as e:
        print(f"Error: Invalid file format: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
