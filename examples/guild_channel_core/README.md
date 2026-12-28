# Guild-channel core fixture consumer

This separate native Blood package imports the typed GuildChannelCore read-only projection from discord.blood. Its envelope layer accepts locally supplied synthetic responses and verifies exactly the two fixture GET requests. It has no network transport. Run sh verify_guild_channel_core.sh from the SDK after building the release CLI. See [coverage](../../coverage/GUILD-CHANNEL-CORE.md) for precise limitations.
