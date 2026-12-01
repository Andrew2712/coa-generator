from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile


def zip_certificates(results):
    output = BytesIO()
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for result in results:
            archive.writestr(result.filename, result.content)
    return output.getvalue()
