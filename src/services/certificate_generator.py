from src.models import CertificateResult
from src.services.template_service import generate_certificate


def generate_all(batches, template_path):
    return [CertificateResult(batch_number=batch.batch_number, filename=name, content=data)
            for batch in batches for name, data in [generate_certificate(batch, template_path)]]
