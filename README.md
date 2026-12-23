# Model Card Risk Summarizer

A command-line tool that reads a JSON or YAML model card and prints a short text summary of the model, its documented risks, ethical notes, and datasets.

## What it does

Model cards are the usual place teams record what a model is, who owns it, and what can go wrong. Those files are often long. This tool loads one card from disk and prints the sections a reviewer usually wants first:

- Model name, version, owner, and description
- Risk notes, keyed by topic such as bias, fairness, privacy, or security
- Ethical considerations
- Dataset names

It accepts `.json`, `.yaml`, and `.yml` files. JSON is parsed with the standard library; YAML is parsed with PyYAML.

The summarizer reprints fields that are already in the card. Scoring, API calls, and inspection of model weights sit outside this tool.

## Why it matters

A hiring manager, auditor, or teammate can run one command and see the documented risks without opening the full card. That is useful when several models need a first-pass review, or when the risk notes should be copied into a ticket or checklist.

The repository includes unit tests for JSON and YAML parsing, missing sections, empty risk maps, ethical considerations, datasets, and CLI exit codes.

## Install from a clone

This project is distributed as source. Python 3.9 or newer is required.

```bash
git clone https://github.com/benjaminrhodes/model-card-summarizer.git
cd model-card-summarizer
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

On Windows, activate the virtualenv with `.venv\Scripts\activate`.

Run the CLI from the repository root with `python -m src.cli`. That invocation is the one that works with the current package layout.

## Usage

Save the following card as `resume-screen-assistant.json` in the repository root, then run:

```bash
python -m src.cli resume-screen-assistant.json
```

Help text:

```bash
python -m src.cli --help
```

Example card:

```json
{
  "model_details": {
    "name": "Resume Screen Assistant",
    "version": "0.3.1",
    "owner": "People Analytics",
    "description": "Ranks inbound job applications for recruiter review."
  },
  "risks": {
    "bias": "Training labels came from past hiring decisions and may repeat historical bias.",
    "fairness": "Shortlist rates differ across age groups in offline evaluation.",
    "privacy": "Application text can include personal contact details."
  },
  "ethical_considerations": {
    "human_oversight": "Recruiters must review every recommendation before a candidate is rejected.",
    "misuse": "Using the score as an automatic reject decision is out of scope."
  },
  "dataset": [
    {"name": "Historical applications 2022-2024"},
    {"name": "Holdout applications Q1 2025"}
  ]
}
```

`risks` and `ethical_considerations` are objects whose keys become the labels in the summary. `dataset` is a list of objects with a `name` field. Any of these sections may be omitted.

## Sample output

Running the example card above produces:

```
==================================================
MODEL CARD SUMMARY
==================================================

## Model Details
- **Name**: Resume Screen Assistant
- **Version**: 0.3.1
- **Owner**: People Analytics
- **Description**: Ranks inbound job applications for recruiter review.

## Risk Assessment
- **Bias**: Training labels came from past hiring decisions and may repeat historical bias.
- **Fairness**: Shortlist rates differ across age groups in offline evaluation.
- **Privacy**: Application text can include personal contact details.

## Ethical Considerations
- **Human_Oversight**: Recruiters must review every recommendation before a candidate is rejected.
- **Misuse**: Using the score as an automatic reject decision is out of scope.

## Datasets
- Historical applications 2022-2024
- Holdout applications Q1 2025
```

If the card has no `risks` section, or `risks` is empty, the summary prints `No risks identified`.

A missing file, unsupported extension, or invalid JSON/YAML prints an error on stderr and exits with status 1.

## Testing

From the repository root, after installing the development extras:

```bash
python -m pytest tests/ -v
```

The suite currently contains 13 tests covering parsing, summary content, and CLI help / file handling.

The repository also contains a GitHub Actions workflow at `.github/workflows/ci.yml`. Check the Actions tab for whether a given commit has a recorded run.

## Limitations

- Input must be a JSON or YAML file that follows the schema above. Markdown model cards, Hugging Face Hub cards, and other layouts are outside the current parser.
- The tool reports text that is already in the card. Empty or missing `risks` is summarized as `No risks identified`, which means the card did not list risks.
- Only `model_details` (`name`, `version`, `owner`, `description`), `risks`, `ethical_considerations`, and dataset `name` values are included. Other common sections, such as intended use, metrics, or caveats, are skipped.
- Dataset entries that are not objects with a `name` field are omitted from the Datasets list.
- The CLI reads one file per run and writes plain text to stdout.
- After `pip install -e ".[dev]"`, start the program with `python -m src.cli` from the repository root. The installed `model-card-summarizer` console script currently fails to import `src.summarizer`.

## License

MIT
