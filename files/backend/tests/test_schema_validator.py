from pydantic import BaseModel, ValidationError

class DummySchema(BaseModel):
    name: str
    value: int

def test_validator_success():
    data = {"name": "foo", "value": 3}
    obj = DummySchema.parse_obj(data)
    assert obj.name == "foo"

def test_validator_fail():
    data = {"name": "foo", "value": "notint"}
    try:
        DummySchema.parse_obj(data)
        assert False, "Expected ValidationError"
    except ValidationError:
        pass