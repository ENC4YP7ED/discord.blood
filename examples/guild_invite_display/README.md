# Ordinary Guild Invite display fixture consumer

This separate native fixture package imports GuildInviteDisplay and the typed
opaque caller-supplied code and optional count-query constructor. Its scoped
provider accepts only the three exact fixture GET paths and returns locally
authored synthetic JSON. No actual invite lookup, code discovery/generation,
joining or account access. The projected display never includes the invite
code, inviter, account or target metadata. Run sh verify_guild_invite_display.sh
after building the release CLI. See [coverage details](../../coverage/GUILD-INVITE-DISPLAY.md).
