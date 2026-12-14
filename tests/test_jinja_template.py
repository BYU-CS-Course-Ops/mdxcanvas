import uuid
from pathlib import Path
from tempfile import NamedTemporaryFile
from textwrap import dedent

import pytest

from mdxcanvas.text_processing.jinja_processing import _parse_markdown, process_jinja


def test_parse_markdown_frontmatter_and_body(tmp_path):
    path = tmp_path / "page.md"
    body = "# Content\n\nParagraph.\n"
    path.write_text(f"---\ntitle: Example\ntags:\n  - one\n---\n{body}")

    frontmatter, parsed_body = _parse_markdown(path)

    assert frontmatter == {"title": "Example", "tags": ["one"]}
    assert parsed_body == body


def test_parse_markdown_without_frontmatter_returns_entire_content(tmp_path):
    path = tmp_path / "page.md"
    content = "# Content\n\nNo metadata here.\n"
    path.write_text(content)

    assert _parse_markdown(path) == ({}, content)


def test_split_list(tmp_path):
    template_str = """
    {% for name in split_list(data["NAMES"]) %}{{ name }}
    {% endfor %}
    """
    expected_output = """
    John
    Juan
    Jack
    
    """
    actual_output = process_jinja(
        template_str,
        global_args={
            "data": {
                "NAMES": "John;Juan;Jack"
            }
        },
        parent_folder=tmp_path,
    )
    assert actual_output == expected_output


def test_template_errors_include_the_failing_template_line(tmp_path):
    template = "first\n{{ missing.attr }}\nthird"

    with pytest.raises(Exception) as raised:
        process_jinja(template, {}, tmp_path)

    assert "line 2: {{ missing.attr }}" in str(raised.value)


def test_glob():
    uid = str(uuid.uuid4())
    with NamedTemporaryFile(suffix=f'.{uid}.jinja') as tmpf:
        tmpf.write(dedent(
            f"""
            {{% for name in glob('*.{uid}.jinja') %}}{{{{ name }}}}
            {{% endfor %}}
            """
        ).encode())
        tmpf.seek(0)
        tmpf.flush()

        tmppath = Path(tmpf.name)
        print(list(tmppath.parent.glob(f'*.{uid}.jinja')))
        expected_output = dedent(
            f"""
            {tmppath.name}
            """
        )
        actual_output = process_jinja(
            tmppath.read_text(),
            {},
            tmppath.parent,
        )
        assert actual_output == expected_output
