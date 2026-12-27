# Example: client facade with a synthetic transport

```blood
provide { discord.MockRest } {
    let client = discord.Client.new()
    let result = client.gateway_bot()?
    assert result.kind == "ok"
    assert result.shards == 1
}
```

The executable provides this example as `./discord-blood client-demo`. The client does not own real networking or credentials. The fixture layer is explicit. Future users can provide an appropriately reviewed transport layer without modifying the SDK client or models.

**Unauthenticated gateway discovery:** the [external consumer](examples/public_gateway/README.md) provides a response via an explicit transport and invokes `Client.new().get_gateway()`. No WebSocket is opened. For typed path-only examples, run `./discord-blood user-routes-demo` and see [User read routes](coverage/USER-READ-ROUTES.md).
