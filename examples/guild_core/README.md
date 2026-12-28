# Guild core fixture consumer

This separate native fixture package imports GuildCore read-only display and
aggregate-count metadata. Its scoped envelope provider supplies only locally
authored synthetic response JSON for the three exact GET request variants.
There is no actual guild query, token, network request, owner or member data,
permissions or channel/role behavior. Run sh verify_guild_core.sh after building the release CLI.
See [coverage details](../../coverage/GUILD-CORE.md).
