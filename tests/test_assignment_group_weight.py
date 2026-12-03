"""An assignment group's weight may be a decimal.

Canvas accepts a fractional group weight, and a weight that takes the total past
100% is how a course gives extra credit worth, say, half a percent. A whole
weight must parse exactly as before, so existing courses see no change.
"""
from bs4 import BeautifulSoup

from mdxcanvas.deploy.checksums import compute_md5
from mdxcanvas.resources import ResourceManager
from mdxcanvas.xml_processing.assignment_group_tags import AssignmentGroupTagProcessor


def _group_data(weight: str) -> dict:
    resources = ResourceManager()
    tag = BeautifulSoup(f'<group id="g" name="G" weight="{weight}"/>', 'html.parser').find('group')
    AssignmentGroupTagProcessor(resources)(tag)
    (_, resource), = resources.items()
    return resource['data']


def test_decimal_weight_is_kept():
    assert _group_data('0.5')['group_weight'] == 0.5


def test_whole_weight_is_an_int_with_an_unchanged_checksum():
    data = _group_data('25')
    assert data['group_weight'] == 25
    assert isinstance(data['group_weight'], int)
    assert compute_md5(data, None) == compute_md5({**data, 'group_weight': 25}, None)
    assert compute_md5(data, None) != compute_md5({**data, 'group_weight': 25.0}, None)
