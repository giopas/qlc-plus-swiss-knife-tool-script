"""Stage & Meshes 3.24.0: resize the stage and refit what is on it, see what
no longer fits, bring it back inside, delete several meshes at once."""
import pytest

import app
from core import qxw_io, stage3d as s3

WS = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE Workspace>
<Workspace xmlns="http://www.qlcplus.org/Workspace" CurrentWindow="FIXANDFUNC">
 <Creator><Name>Q Light Controller Plus</Name><Version>5.2.2</Version><Author>t</Author></Creator>
 <Engine>
  <InputOutputMap><Universe Name="Universe 1" ID="0"/></InputOutputMap>
  <Fixture><Manufacturer>Generic</Manufacturer><Model>Generic</Model><Mode>1 Channel</Mode>
   <ID>7</ID><Name>Spot</Name><Universe>0</Universe><Address>0</Address><Channels>1</Channels></Fixture>
  <Monitor DisplayMode="0" ShowLabels="0">
   <Grid Width="6" Height="3" Depth="4" Units="0" POV="1"/>
   <StageItem>2</StageItem>
   <FxItem ID="7" XPos="4000" YPos="2700" ZPos="200"/>
   <MeshItem ID="0" XPos="0" YPos="0" ZPos="0" Res="box.obj"/>
   <MeshItem ID="1" XPos="5000" YPos="0" ZPos="0" Res="box.obj"/>
   <MeshItem ID="2" XPos="2500" YPos="0" ZPos="1500" Res="box.obj"/>
  </Monitor>
 </Engine>
 <VirtualConsole><Frame Caption="Page 1" ID="0"><WindowState Visible="True" X="0" Y="0" Width="1920" Height="1080"/></Frame></VirtualConsole>
</Workspace>
"""
BOX = "\n".join(f"v {x} {y} {z}" for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)) + "\n"


@pytest.fixture()
def show(tmp_path):
    (tmp_path / "box.obj").write_text(BOX)
    p = tmp_path / "s.qxw"
    p.write_text(WS, encoding="utf-8")
    return str(p), qxw_io.strip_ns(qxw_io.load_qxw(str(p)).getroot())


def _places(r, path):
    out = {m["id"]: m["place"] for m in s3.meshes(r, path)}
    out.update({f["key"]: f["place"] for f in s3.fixtures(r)})
    return out


def test_refit_scale_keeps_everything_inside(show):
    path, r = show
    assert s3.off_stage(r, qxw_path=path) == {}
    res = s3.set_stage(r, w=4, h=2.7, d=3, refit="scale", qxw_path=path)
    assert res["refit"] == "scale" and res["outside"] == []
    p = _places(r, path)
    assert (p["0"]["x0"], p["0"]["z0"], p["0"]["bottom"]) == (0, 0, 0)          # stays in the corner
    assert p["1"]["x0"] + p["1"]["w"] == 4000                                   # still touches the right edge
    assert (p["2"]["x"], p["2"]["z"]) == (2000, 1500)                           # still in the middle
    assert p["f:7"]["top"] == 2700 and p["f:7"]["x0"] + p["f:7"]["w"] <= 4000  # hung under the new height
    # and stretched back, the corner, edge and middle hold again
    s3.set_stage(r, w=8, h=4, d=6, refit="scale", qxw_path=path)
    p = _places(r, path)
    assert p["1"]["x0"] + p["1"]["w"] == 8000 and (p["2"]["x"], p["2"]["z"]) == (4000, 3000)
    assert p["f:7"]["top"] == 4000


def test_refit_keep_and_centre_show_what_is_off(show):
    path, r = show
    res = s3.set_stage(r, w=4, h=2.7, d=3, refit="keep", qxw_path=path)
    out = s3.off_stage(r, qxw_path=path)
    assert out == {"1": ["right"], "f:7": ["right", "above"]} and res["outside"] == ["1", "f:7"]
    assert _places(r, path)["0"]["x0"] == 0                                     # nothing moved on the floor

    path2, r2 = path, r
    s3.set_stage(r2, w=6, h=3, d=4, refit="keep", qxw_path=path2)               # back as it was
    s3.set_stage(r2, w=4, h=3, d=3, refit="centre", qxw_path=path2)
    p = _places(r2, path2)
    assert p["2"]["x"] == 2000 and p["2"]["z"] == 1500                         # the middle stays the middle
    assert s3.off_stage(r2, qxw_path=path2)["0"] == ["left", "back"]


def test_refit_none_and_unknown(show):
    path, r = show
    with pytest.raises(s3.StageError):
        s3.set_stage(r, w=4, refit="squash", qxw_path=path)
    s3.set_stage(r, w=4, keep_meshes=False, qxw_path=path)                      # old call still works
    assert s3.stage(r)["w"] == 4.0


def test_bring_inside(show):
    path, r = show
    s3.set_stage(r, w=4, h=2.7, d=3, refit="keep", qxw_path=path)
    res = s3.bring_inside(r, ["1"], qxw_path=path)
    assert res["moved"] == ["1"] and res["outside"] == ["f:7"]
    res = s3.bring_inside(r, qxw_path=path)
    assert res["moved"] == ["f:7"] and res["outside"] == []
    p = _places(r, path)
    assert p["1"]["x0"] == 3000 and p["f:7"]["x0"] + p["f:7"]["w"] == 4000 and p["f:7"]["top"] == 2700
    assert s3.bring_inside(r, qxw_path=path)["moved"] == []                     # twice changes nothing
    # a mesh wider than the stage is centred on it
    s3.set_transform(r, "2", scale=[5, 1, 1], keep_floor=True, qxw_path=path)
    s3.bring_inside(r, ["2"], qxw_path=path)
    p = _places(r, path)["2"]
    assert p["x0"] == -500 and p["x0"] + p["w"] == 4500


def test_remove_meshes(show):
    path, r = show
    assert s3.remove_meshes(r, ["0", "1"])["removed"] == ["0", "1"]
    assert [m["id"] for m in s3.meshes(r, path)] == ["2"]
    with pytest.raises(s3.StageError):
        s3.remove_meshes(r, ["f:7"])
    with pytest.raises(s3.StageError):
        s3.remove_meshes(r, ["2", "99"])                                        # nothing removed then
    assert [m["id"] for m in s3.meshes(r, path)] == ["2"]


def test_api_refit_inside_delete(show, tmp_path, monkeypatch):
    monkeypatch.setenv("QSK_MESH_DIRS", str(tmp_path / "dirs.json"))
    path, _ = show
    c = app.create_app().test_client()
    assert c.post("/api/load", json={"path": path}).status_code == 200
    s = c.get("/api/stage/state").get_json()
    assert s["outside"] == {}
    s = c.post("/api/stage/op", json={"op": "stage", "w": 4, "h": 2.7, "d": 3, "refit": "keep"}).get_json()
    assert set(s["outside"]) == {"1", "f:7"} and "do not fit" in s["message"]
    s = c.post("/api/stage/op", json={"op": "inside"}).get_json()
    assert s["outside"] == {} and s["result"]["moved"] == ["1", "f:7"]
    s = c.post("/api/stage/op", json={"op": "undo"}).get_json()
    assert set(s["outside"]) == {"1", "f:7"}
    s = c.post("/api/stage/op", json={"op": "remove", "ids": ["1", "2"]}).get_json()
    assert [m["id"] for m in s["meshes"]] == ["0"] and s["outside"] == {"f:7": ["right", "above"]}
    assert c.post("/api/stage/op", json={"op": "remove", "ids": ["f:7"]}).status_code == 400
    s = c.post("/api/stage/op", json={"op": "stage", "w": 6, "h": 3, "d": 4, "refit": "scale"}).get_json()
    assert "squeezed or stretched" in s["message"]
