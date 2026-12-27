# Separate Blood package example

This is an external consumer, not a copy of the SDK. It declares a dependency named `discord`, imports the SDK client facade, explicitly supplies its synthetic RestTransport layer, and calls the typed gateway request. No token, remote connection or production state is needed.

From the SDK repository root, run `./verify_consumer.sh` with the pinned Blood 0.0.23 compiler and Clang 16+. The script creates an isolated two-package workspace with the checked-out SDK and this consumer, and proves the compiled consumer output. The workspace holds the toolchain pin; member package manifests do not.

The SDK's own tests remain independent. This example verifies that the public interface is usable from another actual Blood package, not only from the SDK executable.
