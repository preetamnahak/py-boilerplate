# decorator for measure_span wrapper

import functools
import yaml
import sys
from opentelemetry.trace import Tracer
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
from telemetry.opentelemetry_tracer import OpenTelemetryTracer

measure_span_configuration = {}
try:
    with open("./config.yaml", "r") as yaml_file:
        measure_span_configuration = yaml.load(yaml_file, Loader=yaml.FullLoader)
    if measure_span_configuration is None:
        raise Exception("empty data in configuration file")
    print("configuration loaded from ./config.yaml in decorator")
except Exception as e:
    print(f"error while loading the config.yaml in decorator: {e}")
    sys.exit(102)

def wrap_span_with_attributes(parent_trace_span_id, tracer: Tracer, method_fqdn, attributes, func, *args, **kwargs):
    try:
        if parent_trace_span_id is None:
            with tracer.start_as_current_span(name=method_fqdn) as span:
                for key, val in attributes.items():
                    span.set_attribute(key, val)
                return func(*args, **kwargs)
        else: # it is remote span with parent trace details
            parent_trace_and_span_id_in_list = parent_trace_span_id.split("#")
            otel_carrier = {
                'traceparent': f'00-{parent_trace_and_span_id_in_list[0]}-{parent_trace_and_span_id_in_list[1]}-01'
            }
            ctx = TraceContextTextMapPropagator().extract(carrier=otel_carrier)
            with tracer.start_as_current_span(name=method_fqdn, context=ctx) as span:
                for key, val in attributes.items():
                    span.set_attribute(key, val)
                return func(*args, **kwargs)
    except Exception as e:
        raise e

def measure_span(root=False, remote=False, attributes={
    "system_id": measure_span_configuration["meta"]["id"]
}):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            tracer: Tracer = OpenTelemetryTracer().tracer

            # get class and method name
            method_fqdn = f"{func.__module__}#{func.__qualname__}"

            if root is True:
                # start a new span as root
                return wrap_span_with_attributes(None, tracer, method_fqdn, attributes, func, *args, **kwargs)
            elif remote is True:
                try:
                    # start a new span with remote parent
                    # assume that the first positional argument will always be parent_trace_span_id in remote case
                    # 0 positional arg is always the function itself
                    return wrap_span_with_attributes(args[1], tracer, method_fqdn, attributes, func, *args, **kwargs)
                except Exception as _:
                    # since error occurred, treat as new span and let it be a dangling trace/span
                    return wrap_span_with_attributes(None, tracer, method_fqdn, attributes, func, *args, **kwargs)
            else:
                # start a new span as internal span
                return wrap_span_with_attributes(None, tracer, method_fqdn, attributes, func, *args, **kwargs)
        return wrapper
    return decorator
