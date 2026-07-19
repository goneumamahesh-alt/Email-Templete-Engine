import os
import sys

import pytest
from jinja2.exceptions import UndefinedError

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from email_template_engine import (
    MissingRecipientFieldError,
    build_environment,
    generate_emails,
    render_email,
    validate_recipient,
)


@pytest.fixture
def env():
    return build_environment()


def test_render_happy_path(env):
    """A complete, valid recipient renders the expected name/time/link."""
    recipient = {
        "name": "Sai",
        "interview_time": "10:00 AM",
        "link": "https://meet.com/sai",
    }

    html = render_email(env, recipient)

    assert "Hello Sai," in html
    assert "10:00 AM" in html
    assert "https://meet.com/sai" in html


def test_render_escapes_html_special_characters(env):
    """Recipient fields containing HTML/script content are escaped, not raw."""
    recipient = {
        "name": "<script>alert('x')</script>",
        "interview_time": "10:00 AM & 11:00 AM",
        "link": "https://meet.com/sai",
    }

    html = render_email(env, recipient)

    # Raw, unescaped markup must never appear in the output.
    assert "<script>alert('x')</script>" not in html
    assert "10:00 AM & 11:00 AM" not in html

    # Escaped equivalents should be present instead.
    assert "&lt;script&gt;" in html
    assert "&amp;" in html


def test_missing_field_raises_clear_error(env):
    """A recipient missing a required field raises a descriptive error."""
    incomplete_recipient = {
        "name": "Rahul",
        "interview_time": "12:30 PM",
        # "link" is missing
    }

    with pytest.raises(MissingRecipientFieldError) as exc_info:
        validate_recipient(incomplete_recipient, index=0)

    message = str(exc_info.value)
    assert "Rahul" in message
    assert "link" in message


def test_generate_emails_stops_on_missing_field(env):
    """generate_emails propagates validation errors instead of skipping records."""
    recipients = [
        {"name": "Priya", "interview_time": "3:00 PM", "link": "https://meet.com/priya"},
        {"name": "Broken", "interview_time": "4:00 PM"},  # missing "link"
    ]

    with pytest.raises(MissingRecipientFieldError):
        generate_emails(recipients, env=env)


def test_undefined_template_variable_raises(env):
    """Rendering with a template variable name that doesn't match input raises,
    instead of silently producing a blank field (StrictUndefined behavior)."""
    template = env.from_string("Hello {{ nam }}")  # intentional typo, not provided

    with pytest.raises(UndefinedError):
        template.render(name="Sai")
