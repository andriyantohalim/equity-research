# Cross-host qualification (M57–M61)

Capture capability observations using the existing host_capabilities template and an explicit provider inventory with discovery_status complete, partial or unsupported. Invoke capability_negotiation with required datasets and --exports when applicable. Never infer permissions from the host name. An empty complete inventory is a successful discovery of no available provider, not full research qualification.

Bind actual authorized read-only host callbacks or explicitly supplied normalized files through provider_adapters. Existing SEC and host ingestion contracts remain the supported paths; no credentials, arbitrary web endpoints or private account access are added. Record acquisition_provenance with accounting and market conventions, source evidence and a separately acquired reference if available. Conflict blocks affected use; absence is not zero.

Retain three distinct TC-000 records for each host and exact archive, including observed qualification JSON, provider discovery JSON, app version, run identifier, reviewer and evidence reference. Run scripts/host_runtime_acceptance.py --records RECORDS --host HOST --revision SHA --archive-sha256 HASH --out RESULT. A recorded candidate is not external acceptance; also complete the existing host_acceptance procedure and review actual artifacts.
