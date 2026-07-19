"""
Email Template Engine
---------------------
Generates personalized HTML emails from an external Jinja2 template and an
external recipients data file.

Security note:
The Jinja2 Environment below is created with autoescape=True. This ensures
any HTML special characters (e.g. "<", ">", "&") coming from recipient data
are escaped before being inserted into the rendered HTML, preventing
unintended HTML/markup injection if recipient data ever comes from an
untrusted source (form input, database, API, etc.) instead of the current
hardcoded/local file.
"""

import argparse
import json
import os

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from jinja2.exceptions import UndefinedError

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
DEFAULT_RECIPIENTS_FILE = os.path.join(BASE_DIR, "recipients.json")
DEFAULT_TEMPLATE_NAME = "interview_invitation.html"
DEFAULT_OUTPUT_DIR = os.path.join(BASE_DIR, "output")

REQUIRED_FIELDS = ("name", "interview_time", "link")


class MissingRecipientFieldError(Exception):
    """Raised when a recipient record is missing one or more required fields."""


def load_recipients(path=DEFAULT_RECIPIENTS_FILE):
    """Load the list of recipient records from an external JSON file."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_recipient(recipient, index, required_fields=REQUIRED_FIELDS):
    """
    Ensure a recipient dict has all required fields.

    Raises MissingRecipientFieldError naming both the recipient (by index and,
    if available, name) and the specific missing field, instead of allowing a
    raw KeyError to surface later during rendering.
    """
    missing = [field for field in required_fields if field not in recipient]
    if missing:
        label = recipient.get("name", f"recipient at index {index}")
        raise MissingRecipientFieldError(
            f"Recipient '{label}' (index {index}) is missing required "
            f"field(s): {', '.join(missing)}"
        )


def build_environment(templates_dir=TEMPLATES_DIR):
    """
    Build a Jinja2 Environment with:
      - autoescape=True: escapes HTML special characters in interpolated
        variables so recipient data can never inject raw HTML/script content.
      - StrictUndefined: any template variable that isn't provided raises an
        error immediately instead of silently rendering as an empty string.
    """
    return Environment(
        loader=FileSystemLoader(templates_dir),
        autoescape=True,
        undefined=StrictUndefined,
    )


def render_email(env, recipient, template_name=DEFAULT_TEMPLATE_NAME):
    """Render a single recipient's email using the given Jinja2 environment."""
    template = env.get_template(template_name)
    return template.render(
        name=recipient["name"],
        interview_time=recipient["interview_time"],
        link=recipient["link"],
    )


def generate_emails(recipients, env=None, template_name=DEFAULT_TEMPLATE_NAME):
    """
    Validate and render emails for every recipient.

    Returns a list of (recipient, rendered_html) tuples. Raises
    MissingRecipientFieldError or UndefinedError immediately if any recipient
    record or template reference is invalid, rather than silently continuing.
    """
    env = env or build_environment()
    results = []
    for index, recipient in enumerate(recipients):
        validate_recipient(recipient, index)
        html = render_email(env, recipient, template_name=template_name)
        results.append((recipient, html))
    return results


def write_email_to_file(recipient, html, output_dir=DEFAULT_OUTPUT_DIR):
    """Write a single rendered email to output/{name}_invitation.html."""
    os.makedirs(output_dir, exist_ok=True)
    safe_name = "".join(
        c if c.isalnum() or c in ("-", "_") else "_" for c in str(recipient["name"])
    )
    file_path = os.path.join(output_dir, f"{safe_name}_invitation.html")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(html)
    return file_path


def parse_args():
    parser = argparse.ArgumentParser(description="Generate personalized HTML emails.")
    parser.add_argument(
        "--output",
        choices=["console", "file", "both"],
        default="console",
        help="Where to send generated emails: print to console, write to "
        "output/ as .html files, or both (default: console).",
    )
    parser.add_argument(
        "--recipients",
        default=DEFAULT_RECIPIENTS_FILE,
        help="Path to the recipients JSON file (default: recipients.json).",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    recipients = load_recipients(args.recipients)
    env = build_environment()

    try:
        results = generate_emails(recipients, env=env)
    except (MissingRecipientFieldError, UndefinedError) as exc:
        print(f"Failed to generate emails: {exc}")
        raise SystemExit(1)

    for recipient, html in results:
        if args.output in ("console", "both"):
            print("==============================")
            print("Generated Email")
            print("==============================")
            print(html)

        if args.output in ("file", "both"):
            file_path = write_email_to_file(recipient, html)
            print(f"Wrote email for {recipient['name']} to {file_path}")


if __name__ == "__main__":
    main()
