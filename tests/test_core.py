from io import BytesIO
from zipfile import ZipFile
import pytest
from openpyxl import Workbook, load_workbook
from ezppap.recognition import inspect, validate_mapping
from ezppap.export import export
from ezppap.profiles import Profiles

def fixture(label="Part Number"):
    w = Workbook()
    s = w.active
    s.title = "Synthetic PSW"
    s["A1"] = label
    s["B1"].number_format = "@"
    s["A2"] = "Revision"
    s["B2"].number_format = "@"
    s["D4"] = "=1+1"
    w.create_sheet("Other")["A1"] = "Fabricated test data"
    b = BytesIO()
    w.save(b)
    return b.getvalue()

def test_recognition_profile_revision(tmp_path):
    data = fixture()
    r = inspect(data)
    candidates = r["candidates"]
    assert any(c["role"] == "part_number" and c["cell"] == "B1" for c in candidates)
    m = [{"role":"part_number","sheet":"Synthetic PSW","cell":"B1"}]
    p = Profiles(tmp_path)
    assert p.load(r) is None
    p.save(r,m)
    assert p.load(inspect(data)) == m
    assert p.load(inspect(fixture("Part Name"))) is None

def test_targeted_export():
    data = fixture()
    r = inspect(data)
    m = [{"role":"part_number","sheet":"Synthetic PSW","cell":"B1"}]
    output = export(data,r["sha256"],m,{"part_number":{"value":"=NOT_A_FORMULA","source":"Synthetic evidence"}})
    w = load_workbook(BytesIO(output))
    assert w.active["B1"].value == "=NOT_A_FORMULA"
    assert w.active["B1"].data_type == "s"
    assert w.active["D4"].value == "=1+1"
    with ZipFile(BytesIO(data)) as a, ZipFile(BytesIO(output)) as b:
        assert a.namelist() == b.namelist()
        assert all(a.read(n)==b.read(n) for n in a.namelist() if n!="xl/worksheets/sheet1.xml")

def test_block_formula_and_duplicate():
    r = inspect(fixture())
    with pytest.raises(ValueError):
        validate_mapping(r,[{"role":"revision","sheet":"Synthetic PSW","cell":"D4"}])
    item = {"role":"revision","sheet":"Synthetic PSW","cell":"B2"}
    with pytest.raises(ValueError):
        validate_mapping(r,[item,item])

def test_missing_source():
    data = fixture()
    r = inspect(data)
    with pytest.raises(ValueError):
        export(data,r["sha256"],[{"role":"revision","sheet":"Synthetic PSW","cell":"B2"}],{"revision":{"value":"A"}})

def test_app(tmp_path):
    from ezppap.app import create_app
    app = create_app(tmp_path)
    client = app.test_client()
    assert client.get("/").status_code == 200
    assert client.post("/clear").status_code == 403
