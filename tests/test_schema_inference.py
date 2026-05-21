import pandas as pd

from app.schema_inference import infer_schema


def test_infer_schema_int_and_string():
    df = pd.DataFrame({"a": ["1", "2"], "b": ["x", "y"]})
    schema = infer_schema(df)
    assert schema["a"] == "INT64"
    assert schema["b"] == "STRING"
