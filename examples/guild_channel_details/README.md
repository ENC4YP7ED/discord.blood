# Passive forum/media channel display fixture consumer

This separate native fixture package imports GuildChannelDetails on the
existing ordinary Guild Channel HTTP read-only request paths. Its envelope
provider supplies synthetic JSON only; there is no actual channel lookup,
reaction or tag action, permission behavior, role data or network transport.
The display projection does not expose the moderated value. Run sh
verify_guild_channel_details.sh after building the release CLI. See
[coverage details](../../coverage/GUILD-CHANNEL-DETAILS.md).
