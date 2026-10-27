"""The ribbon: that its buttons are wired up, and that they have icons.

Three defects went out to an App Store reviewer and none of them raised
anything a person could see:

  * ``Open Log Folder`` and ``Privacy Policy`` returned a plain function where
    Fusion wanted a ``CommandEventHandler``. Fusion refuses that without
    complaining, so both commands opened and then did nothing.
  * The panel registered every button with an empty icon folder, so the panel
    drew a column of bare labels.
  * ``stop()`` only deleted some of the command definitions, so the ones it
    missed survived into the next Run with their old icon folder -- meaning a
    fix to either of the above would not show until Fusion itself restarted.

All three are invisible to a reader and to the add-in itself. They are checked
here, statically where that is enough and against the real classes where it is
not, so the next one is caught before a reviewer finds it.
"""
import ast
import os
import sys
import types

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_ADDIN_DIR = os.path.join(_ROOT, "fusion_addin")
_ADDIN_PY = os.path.join(_ADDIN_DIR, "fusion_to_blender_addon_fusion.py")

ICON_SIZES = (16, 32, 64)


# ─── Importing the add-in without Fusion ─────────────────────────────────────
def _install_adsk_stub():
    """The three base classes the add-in subclasses while it is importing.

    Everything else it touches from ``adsk`` happens inside a function, so a
    stub this small is enough to get the module loaded and its handler classes
    built -- which is the only way to check what they actually return.
    """
    if "adsk" in sys.modules and hasattr(sys.modules["adsk"], "core"):
        return sys.modules["adsk"]

    class _Base:
        def __init__(self):
            pass

        def detach(self):
            pass

    core = types.ModuleType("adsk.core")
    core.CommandCreatedEventHandler = type("CommandCreatedEventHandler", (_Base,), {})
    core.CommandEventHandler = type("CommandEventHandler", (_Base,), {})
    core.CustomEventHandler = type("CustomEventHandler", (_Base,), {})

    adsk = types.ModuleType("adsk")
    adsk.core = core
    fusion = types.ModuleType("adsk.fusion")
    cam = types.ModuleType("adsk.cam")
    adsk.fusion = fusion
    adsk.cam = cam

    sys.modules["adsk"] = adsk
    sys.modules["adsk.core"] = core
    sys.modules["adsk.fusion"] = fusion
    sys.modules["adsk.cam"] = cam
    return adsk


@pytest.fixture(scope="module")
def addin():
    _install_adsk_stub()
    if _ADDIN_DIR not in sys.path:
        sys.path.insert(0, _ADDIN_DIR)
    import fusion_to_blender_addon_fusion as mod
    return mod


@pytest.fixture(scope="module")
def tree():
    with open(_ADDIN_PY, encoding="utf-8") as f:
        return ast.parse(f.read(), filename=_ADDIN_PY)


# ─── The buttons Fusion silently refused ─────────────────────────────────────
def _created_handler_classes(addin):
    """Subclasses of _SimpleCreatedHandler that rely on its notify().

    SettingsHandler overrides notify() to build a dialog, so it never calls
    _make_execute_handler and is not part of this contract.
    """
    base = addin._SimpleCreatedHandler
    out = []
    for name in dir(addin):
        obj = getattr(addin, name)
        if (isinstance(obj, type) and issubclass(obj, base) and obj is not base
                and "notify" not in vars(obj)):
            out.append(obj)
    return out


def test_every_created_handler_is_discovered(addin):
    """A guard on the guard: if the list empties, the tests below pass blind."""
    names = {c.__name__ for c in _created_handler_classes(addin)}
    assert {"OpenLogFolderHandler", "PrivacyHandler",
            "StartServerHandler", "StopServerHandler"} <= names


def test_created_handlers_return_a_command_event_handler(addin):
    """What notify() hands to Fusion must be something Fusion will accept.

    A bare function is accepted by the add() call and then dropped, which is
    the whole bug: the button opens, the action never runs, nothing is logged.
    """
    import adsk.core

    class _FakeManager:
        def __init__(self):
            self._handlers = []

    for cls in _created_handler_classes(addin):
        handler = cls(_FakeManager())._make_execute_handler()
        assert isinstance(handler, adsk.core.CommandEventHandler), (
            f"{cls.__name__}._make_execute_handler returned "
            f"{type(handler).__name__}; Fusion needs a CommandEventHandler "
            f"(wrap the action with _make_action_handler)"
        )


def test_notify_rejects_a_plain_function(addin, monkeypatch):
    """The in-product safety net, so a regression is visible and not silent."""
    import adsk.core

    class _Loose(addin._SimpleCreatedHandler):
        def _make_execute_handler(self):
            return lambda _m: None

    class _Manager:
        def __init__(self):
            self._handlers = []

    class _Event:
        def __init__(self):
            self.added = []

        def add(self, h):
            self.added.append(h)

    class _Args:
        def __init__(self):
            self.command = types.SimpleNamespace(execute=_Event())

    shown = []
    monkeypatch.setattr(addin, "_ui",
                        types.SimpleNamespace(
                            messageBox=lambda *a, **k: shown.append(a)),
                        raising=False)

    args = _Args()
    _Loose(_Manager()).notify(args)          # must not raise into Fusion
    assert args.command.execute.added == [], "a plain function was handed to Fusion"
    assert shown, "a dead button was not reported to the user"

    # And the correct shape still goes through.
    class _Proper(addin._SimpleCreatedHandler):
        def _make_execute_handler(self):
            return addin._make_action_handler(lambda _m: None)(self.manager)

    args = _Args()
    _Proper(_Manager()).notify(args)
    assert len(args.command.execute.added) == 1
    assert isinstance(args.command.execute.added[0], adsk.core.CommandEventHandler)


# ─── The import that could never have worked ─────────────────────────────────
def test_no_relative_imports_in_the_addin():
    """Fusion loads these files flat, so a dot has no parent to refer to.

    `from . import exporter` raised ImportError at the point it ran. One of
    those sat in the middle of SettingsHandler.notify, inside a try/except
    that printed to a console nobody reads -- so the Settings dialog stopped
    building halfway and silently saved nothing.
    """
    offenders = []
    for fn in sorted(os.listdir(_ADDIN_DIR)):
        if not fn.endswith(".py"):
            continue
        path = os.path.join(_ADDIN_DIR, fn)
        with open(path, encoding="utf-8") as f:
            parsed = ast.parse(f.read(), filename=path)
        for node in ast.walk(parsed):
            if isinstance(node, ast.ImportFrom) and (node.level or 0) > 0:
                offenders.append(f"{fn}:{node.lineno}")
    assert not offenders, (
        "relative imports cannot resolve in a Fusion add-in: " + ", ".join(offenders)
    )


# ─── The panel that drew no icons ────────────────────────────────────────────
def _panel_commands(tree):
    """(cmd_id, res) for every _add_cmd call inside _build_tab_ui."""
    fn = next((n for n in ast.walk(tree)
               if isinstance(n, ast.FunctionDef) and n.name == "_build_tab_ui"), None)
    assert fn is not None, "_build_tab_ui is gone -- this test needs rewriting"

    found = []
    for node in ast.walk(fn):
        if not (isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "_add_cmd"):
            continue
        cmd_id = node.args[1]
        assert isinstance(cmd_id, ast.Constant), (
            "a command id built at runtime cannot be checked here")
        res = next((kw.value for kw in node.keywords if kw.arg == "res"), None)
        found.append((cmd_id.value,
                      res.value if isinstance(res, ast.Constant) else None))
    assert found, "no _add_cmd calls found in _build_tab_ui"
    return found


def test_every_panel_button_names_an_icon_folder(tree):
    missing = [cid for cid, res in _panel_commands(tree) if not res]
    assert not missing, (
        "Fusion draws nothing for an empty icon folder and says nothing about "
        "it; these buttons would arrive as bare labels: " + ", ".join(missing)
    )


def test_every_named_icon_folder_ships_all_three_sizes(tree):
    """Fusion asks for 16, 32 and 64. A folder short one of them is a blank."""
    problems = []
    for cid, res in _panel_commands(tree):
        if not res:
            continue                      # covered by the test above
        for size in ICON_SIZES:
            png = os.path.join(_ADDIN_DIR, "resources", res, f"{size}x{size}.png")
            if not os.path.isfile(png):
                problems.append(f"{cid} -> resources/{res}/{size}x{size}.png")
            elif os.path.getsize(png) == 0:
                problems.append(f"{cid} -> resources/{res}/{size}x{size}.png is empty")
    assert not problems, "missing icon files: " + ", ".join(problems)


def test_icon_files_are_real_pngs_of_the_size_they_claim(tree):
    """Guards the generator and the packager at once.

    A truncated or mislabelled PNG is another way to arrive with no icon, and
    the packager copies these as bytes -- so if it ever stopped doing that,
    this is where it would show.
    """
    import struct

    for _cid, res in _panel_commands(tree):
        if not res:
            continue
        for size in ICON_SIZES:
            png = os.path.join(_ADDIN_DIR, "resources", res, f"{size}x{size}.png")
            if not os.path.isfile(png):
                continue                  # covered by the test above
            with open(png, "rb") as f:
                head = f.read(26)
            assert head[:8] == b"\x89PNG\r\n\x1a\n", f"{png} is not a PNG"
            width, height = struct.unpack(">II", head[16:24])
            assert (width, height) == (size, size), (
                f"{png} is {width}x{height}")


def test_every_icon_can_be_regenerated_and_has_a_fallback(addin, tree):
    """The generator and the add-in must agree on the set of icon names.

    Two ways to drift apart, both ending in a blank button: a name the add-in
    asks for that make_icons.py cannot draw (so re-running it quietly leaves
    the folder behind), and one with no entry in _ICON_COLORS (so the add-in's
    own fallback has nothing to paint when the file is missing).
    """
    sys.path.insert(0, _ROOT)
    import make_icons

    names = {res for _cid, res in _panel_commands(tree) if res}
    assert not names - set(make_icons.ICONS), (
        "make_icons.py cannot draw: " + ", ".join(sorted(names - set(make_icons.ICONS))))
    assert not names - set(addin._ICON_COLORS), (
        "no fallback colour for: "
        + ", ".join(sorted(names - set(addin._ICON_COLORS))))


def test_stop_deletes_every_command_definition_the_panel_registers(addin, tree):
    """Left behind, a definition keeps its old icon folder into the next Run.

    That is why re-running the add-in was not enough to make a corrected icon
    appear -- only restarting Fusion was.
    """
    registered = {cid for cid, _res in _panel_commands(tree)}
    leaked = sorted(registered - set(addin._CMD_IDS))
    assert not leaked, (
        "these survive stop() and shadow the next Run's definitions: "
        + ", ".join(leaked)
    )
