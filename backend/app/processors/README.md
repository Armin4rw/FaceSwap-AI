# Image processor integration

The API intentionally ships without face-manipulation model weights or an active processor.

Before adding an adapter, verify and document all of the following:

1. The source-code license and each model-weight license independently permit the intended personal use.
2. The model provider permits cloud-hosted inference and the selected GPU host's terms allow the workload.
3. Both people depicted have explicitly agreed to this specific edit; do not use the system to impersonate someone or mislead viewers.
4. Inputs and outputs remain private, are encrypted at rest and in transit, and are deleted automatically after a short retention period.
5. Exported images carry a clear synthetic-edit disclosure and provenance metadata.
6. The adapter rejects unsupported inputs, limits resource use, and writes outputs only inside the job's private output directory.

Set `FACE_PROCESSOR` only after a reviewed adapter has been implemented and added to `registry.py`. A configured environment variable alone does not activate processing.
