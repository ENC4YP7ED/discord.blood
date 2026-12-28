# External application command core metadata consumer

`sh verify_application_command_core.sh` (from the SDK root) independently builds this package against the public SDK and checks synthetic request and typed-response fixtures for four read-only global/guild operations. Nonempty option trees are refused rather than lost. It neither runs nor registers commands. See [model scope and test evidence](../../coverage/APPLICATION-COMMAND-CORE.md).
