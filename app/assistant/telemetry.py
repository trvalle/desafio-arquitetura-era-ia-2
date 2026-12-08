"""Traces da aplicação, exportados por OTLP/HTTP."""

from contextlib import contextmanager

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from . import config


def setup() -> None:
    resource = Resource.create({"service.name": config.OTEL_SERVICE_NAME,
                                "deployment.environment.name": config.APP_ENV})
    provider = TracerProvider(resource=resource)
    exporter = OTLPSpanExporter(endpoint=f"{config.OTEL_EXPORTER_OTLP_ENDPOINT}/v1/traces")
    provider.add_span_processor(BatchSpanProcessor(exporter, schedule_delay_millis=1000))
    trace.set_tracer_provider(provider)


def shutdown() -> None:
    """Entrega os spans pendentes antes de encerrar o processo."""
    trace.get_tracer_provider().shutdown()


def capture(span, key: str, value: str) -> None:
    """Única política de captura; a redação final ocorre no Collector."""
    if config.APP_ENV == "development":
        span.set_attribute(key, value)


@contextmanager
def stage(name: str):
    """Nomes estáticos e erros sem mensagens que possam conter dados pessoais."""
    with tracer.start_as_current_span(
        name, record_exception=False, set_status_on_exception=False
    ) as span:
        try:
            yield span
        except Exception:
            span.set_status(trace.Status(trace.StatusCode.ERROR, "stage failed"))
            raise


tracer = trace.get_tracer("assistant")
