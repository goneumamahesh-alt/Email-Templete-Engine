# Email Template Engine

## Overview
Email Template Engine is a Python project that generates personalized HTML emails dynamically using Jinja2.

## Objective
- Create dynamic emails
- Remove hard-coded email content
- Generate emails for multiple recipients

## Technologies Used
- Python
- Jinja2
- HTML

## Project Structure
```
Email-Template-Engine--main/
├── email_template_engine.py       # Main script
├── requirements.txt
├── recipients.json                # External recipient data
├── templates/
│   └── interview_invitation.html  # External Jinja2 template
├── tests/
│   └── test_email_template_engine.py
└── output/                        # Generated .html files (created at runtime)
```

## Quick Start

Install dependencies:

```
pip install -r requirements.txt
```

Run (prints generated emails to the console):

```
python email_template_engine.py
```

## Output Modes

By default, generated emails print to the console. You can instead (or additionally) write each one to disk under `output/{name}_invitation.html`:

```
python email_template_engine.py --output console   # default: print only
python email_template_engine.py --output file       # write .html files only
python email_template_engine.py --output both        # print and write files
```

Use a different recipients file:

```
python email_template_engine.py --recipients path/to/other_recipients.json
```

## Data & Template Files
- **`recipients.json`** — list of recipient records, each requiring `name`, `interview_time`, and `link`. Missing fields raise a clear, descriptive error naming the recipient and the missing field(s) rather than failing silently.
- **`templates/interview_invitation.html`** — the Jinja2 HTML template. Loaded via `Environment(autoescape=True)`, so any HTML special characters in recipient data are automatically escaped. The environment also uses `StrictUndefined`, so a typo'd variable name in the template raises an error instead of rendering a blank field.

## Running Tests

```
pytest
```

This covers:
- Happy-path rendering (correct name/time/link substitution)
- HTML escaping of special characters in recipient fields
- Missing-field validation producing a clear, actionable error

## Sample Recipients
The bundled `recipients.json` generates personalized interview emails for:
- Sai
- Rahul
- Priya

## Applications
- HR interview invitations
- Automated notifications
- Marketing emails

## Roadmap / Not Yet Included
Actual email delivery (SMTP sending) is a planned follow-on feature, tracked separately. This project currently generates HTML email content only — it does not send email.
