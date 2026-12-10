from io import BytesIO
import json


def convert_to_csv(df):
    """
    Convert dataframe to CSV bytes for Streamlit download.
    """
    return df.to_csv(index=False).encode("utf-8")


def convert_to_excel(df):
    """
    Convert dataframe to Excel bytes for Streamlit download.
    """
    output = BytesIO()

    with df_to_excel_writer(output) as writer:
        df.to_excel(
            writer,
            index=False,
            sheet_name="Test Cases"
        )

    output.seek(0)
    return output.getvalue()


def df_to_excel_writer(output):
    """
    Wrapper method to keep ExcelWriter simple and reusable.
    """
    import pandas as pd

    return pd.ExcelWriter(
        output,
        engine="openpyxl"
    )


def convert_to_json(data):
    """
    Convert generated test case list to JSON bytes for download.
    """
    json_text = json.dumps(
        data,
        indent=4,
        ensure_ascii=False
    )

    return json_text.encode("utf-8")