import uuid
from pathlib import Path
from tempfile import NamedTemporaryFile
from textwrap import dedent

import pytest

from mdxcanvas.main import process_file
from mdxcanvas.resources import ResourceManager
from mdxcanvas.text_processing.jinja_processing import process_jinja


def test_read_frontmatter_from_jinja(tmp_path):
    (tmp_path / "page.md").write_text("---\ntitle: Example\n---\nBody text.\n")

    result = process_jinja(
        "{{ read_frontmatter('page.md')['title'] }}",
        {},
        tmp_path,
    )

    assert result == "Example"


def test_read_frontmatter_without_frontmatter_returns_empty_mapping(tmp_path):
    (tmp_path / "page.md").write_text("# Content\n")

    result = process_jinja("{{ read_frontmatter('page.md') }}", {}, tmp_path)

    assert result == "{}"


def test_include_ignores_frontmatter_and_line_slices_use_source_lines(tmp_path):
    source = tmp_path / "source.md"
    source.write_text(
        "---\ntitle: Hidden metadata\n---\n"
        "First selected line.\nSecond selected line.\nThird selected line.\n"
        "Not selected.\n"
    )
    content = '<page><include path="source.md" lines="2:5" usediv="false"/></page>'

    result = process_file(
        ResourceManager(), tmp_path, tmp_path, content, [".xml"], {}
    )

    assert "Hidden metadata" not in result
    assert "First selected line." in result
    assert "Second selected line." in result
    assert "Third selected line." not in result
    assert "Not selected." not in result


def test_include_without_line_selection_ignores_frontmatter(tmp_path):
    source = tmp_path / "source.md"
    source.write_text("---\ntitle: Hidden metadata\n---\nBody text.\n")
    content = '<page><include path="source.md" usediv="false"/></page>'

    result = process_file(
        ResourceManager(), tmp_path, tmp_path, content, [".xml"], {}
    )

    assert "Hidden metadata" not in result
    assert "Body text." in result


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
