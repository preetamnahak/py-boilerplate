# Opentelemetry trace singleton 

import sys
import structlog
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

class OpenTelemetryTracer(object):
    _instance = None

    def __new__(cls, configuration=None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            if configuration == None:
                structlog.get_logger().error("configuration is None, exiting application")
                sys.exit(3)
            cls._instance.config = configuration
            
            """ Setting up the open telemetry global tracer """

            # resource creation
            service_name = configuration["meta"]["id"]
            resource = Resource(attributes={
                SERVICE_NAME: service_name
            })

            # trace provider
            tracer_provider = TracerProvider(resource=resource)

            # processor definition
            endpoint = configuration["otel"]["grpc"]["endpoint"]
            processor = BatchSpanProcessor(
                OTLPSpanExporter(
                    endpoint=endpoint
                )
            )

            # add processor in tracer_provider
            tracer_provider.add_span_processor(processor)

            # set trace provider in global trace
            trace.set_tracer_provider(tracer_provider)

            # set trace
            tracer = trace.get_tracer(configuration["meta"]["id"])
            cls._instance.tracer = tracer
        
        return cls._instance

