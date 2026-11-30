"""The ledger records each module item's source position on every deploy."""
from copy import deepcopy

import mdxcanvas
from mdxcanvas.deploy.actions import DeploymentResult, HandlerSpec
from mdxcanvas.deploy.canvas_deploy import deploy_to_canvas
from mdxcanvas.deploy.checksums import compute_md5
from mdxcanvas.deployment_report import DeploymentReport


class Store:
    def __init__(self, envelope):
        self.envelope = deepcopy(envelope)
        self.saves = []

    def load(self):
        return deepcopy(self.envelope)

    def save(self, envelope):
        self.saves.append(deepcopy(envelope))


def item(rid, position):
    return {"type": "module_item", "id": rid, "content_path": "course.md",
            "data": {"type": "SubHeader", "title": rid, "position": position}}


def deploy(monkeypatch, tmp_path, store, resources, calls):
    def create(_context, value):
        calls.append(("create", value["id"]))
        return DeploymentResult({"id": f"canvas-{value['id']}",
                                 "parent": {"type": "module", "id": "1"}})

    def update(_context, value, info):
        calls.append(("update", value["id"]))
        return DeploymentResult(info)

    monkeypatch.setattr("mdxcanvas.deploy.canvas_deploy.MD5Sums", lambda *_args: store)
    monkeypatch.setattr("mdxcanvas.deploy.canvas_deploy.build_builtin_handlers", lambda: {
        "module_item": HandlerSpec(create=create, update=update, delete=lambda *_args: True),
        "page": HandlerSpec(create=create, update=update, delete=lambda *_args: True),
    })
    report = deploy_to_canvas(object(), "UTC", resources, DeploymentReport(), tmp_path)
    assert report.report["deployment"]["errors"] == []
    return store.saves[-1]["resources"]


def test_created_module_items_record_their_source_position(monkeypatch, tmp_path):
    resources = {("module_item", rid): item(rid, pos) for rid, pos in [("a", 1), ("b", 2)]}
    resources[("page", "p")] = {"type": "page", "id": "p", "content_path": "course.md",
                                "data": {"title": "p"}}

    saved = deploy(monkeypatch, tmp_path, Store({"mdxcanvas_version": mdxcanvas.__version__,
                                                 "resources": {}}), resources, [])

    assert saved["module_item|a"]["position"] == 1
    assert saved["module_item|b"]["position"] == 2
    assert "position" not in saved["page|p"]


def test_unchanged_module_items_gain_their_position_without_a_canvas_call(monkeypatch, tmp_path):
    """A ledger written before positions were recorded gets them on the next
    deploy, even for items whose content did not change."""
    resources = {("module_item", rid): item(rid, pos) for rid, pos in [("a", 1), ("b", 2)]}
    store = Store({"mdxcanvas_version": mdxcanvas.__version__, "resources": {
        f"module_item|{rid}": {
            "checksum": compute_md5(value["data"], tmp_path),
            "canvas_info": {"id": f"canvas-{rid}", "parent": {"type": "module", "id": "1"}},
            "dependencies": [],
        }
        for (_type, rid), value in resources.items()
    }})
    calls = []

    saved = deploy(monkeypatch, tmp_path, store, resources, calls)

    assert calls == []
    assert saved["module_item|a"]["position"] == 1
    assert saved["module_item|b"]["position"] == 2


def test_a_moved_module_item_records_its_new_position(monkeypatch, tmp_path):
    resources = {("module_item", rid): item(rid, pos) for rid, pos in [("a", 1), ("b", 2)]}
    store = Store({"mdxcanvas_version": mdxcanvas.__version__, "resources": {}})
    calls = []
    store.envelope = {"mdxcanvas_version": mdxcanvas.__version__,
                      "resources": deploy(monkeypatch, tmp_path, store, resources, calls)}
    resources[("module_item", "a")]["data"]["position"] = 2
    resources[("module_item", "b")]["data"]["position"] = 1

    saved = deploy(monkeypatch, tmp_path, store, resources, calls)

    assert saved["module_item|a"]["position"] == 2
    assert saved["module_item|b"]["position"] == 1
