from __future__ import annotations

import asyncio
import dataclasses
import logging
import os

import temporalio.converter
from temporalio.client import Client, TLSConfig
from temporalio.worker import Worker

from .activities import GenericActivities
from .workflow import GenericWorkflow


async def build_client() -> Client:
    address = os.getenv("TEMPORAL_ADDRESS", "127.0.0.1:7233")
    namespace = os.getenv("TEMPORAL_NAMESPACE", "default")
    tls_cert_path = os.getenv("TEMPORAL_CERT_PATH", "")
    tls_key_path = os.getenv("TEMPORAL_KEY_PATH", "")
    api_key = os.getenv("TEMPORAL_API_KEY", "")
    encrypt = os.getenv("{{APP_PREFIX}}_ENCRYPT", "").lower() in ("1", "true")

    data_converter = temporalio.converter.default()
    if encrypt:
        from .codec import EncryptionCodec

        print("Encrypting payloads")
        data_converter = dataclasses.replace(
            data_converter, payload_codec=EncryptionCodec()
        )

    kwargs: dict = {
        "target_host": address,
        "namespace": namespace,
        "data_converter": data_converter,
    }

    # Prefer API key auth
    if api_key:
        masked = f"{api_key[:4]}...{api_key[-4:]}" if len(api_key) > 8 else "***"
        print(f"Using API key auth ({masked})")
        print(f"  Address:   {address}")
        print(f"  Namespace: {namespace}")
        kwargs["api_key"] = api_key
        kwargs["tls"] = True
    # Fallback to mTLS
    elif tls_cert_path and tls_key_path:
        print("Using mTLS auth")
        print(f"  Address:   {address}")
        print(f"  Namespace: {namespace}")
        print(f"  Cert:      {tls_cert_path}")
        print(f"  Key:       {tls_key_path}")
        with open(tls_cert_path, "rb") as f:
            cert = f.read()
        with open(tls_key_path, "rb") as f:
            key = f.read()
        kwargs["tls"] = TLSConfig(client_cert=cert, client_private_key=key)

    return await Client.connect(**kwargs)


async def run_worker(client: Client | None = None) -> None:
    if client is None:
        client = await build_client()

    task_queue = os.getenv("TEMPORAL_TASK_QUEUE", "{{task_queue}}")
    activities = GenericActivities()

    worker = Worker(
        client,
        task_queue=task_queue,
        # wizard: when Task 8's workflow_scenarios.py lands, add the import
        #   from .workflow_scenarios import GenericWorkflowScenarios
        # at the top of this file, then append GenericWorkflowScenarios to
        # the workflows list below. Banking's worker registers both classes.
        workflows=[GenericWorkflow],
        activities=[activities.do_step],
    )
    print(f"Worker started, listening on task queue: {task_queue}")
    await worker.run()


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(filename)s:%(lineno)s | %(message)s",
    )
    try:
        asyncio.run(run_worker())
    except KeyboardInterrupt:
        # Allow Ctrl+C to exit cleanly. The Temporal SDK Worker drains
        # in-flight activities on cancellation; asyncio.run propagates the
        # CancelledError raised by KeyboardInterrupt before closing the
        # loop, so the drain attempt is best-effort. Demos with longer
        # activities should consider switching to `async with worker:` and
        # a signal-driven shutdown event for a guaranteed clean drain.
        print("Worker stopped.")


if __name__ == "__main__":
    main()
