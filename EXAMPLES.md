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
