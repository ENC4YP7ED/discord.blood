# Public Guild Template core fixture consumer

This separate native fixture package imports GuildTemplateCore metadata from
discord.blood. Its scoped envelope provider supplies only locally authored
synthetic response JSON for one exact public GET request description. There is
no actual template lookup, creator data, role/channel snapshot reconstruction,
permission evaluation, import, clone, sync, mutation, account access or
network/session lifecycle. Run sh verify_guild_template_core.sh after building
the release CLI. See [coverage details](../../coverage/GUILD-TEMPLATE-CORE.md).
