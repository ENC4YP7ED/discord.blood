# Ordinary guild-channel HTTP metadata

Two ordinary documented read-only GET operations now have partial native request,
core response and independently exercised synthetic transport fixtures:

- `GET /channels/{channel_id}` — `guild_channel_request`, `Client.guild_channel_core`.
- `GET /guilds/{guild_id}/channels` — `guild_channels_request`, `Client.guild_channel_cores`.

References: [Channel resource](https://github.com/discord/discord-api-docs/blob/391bea74b9b5850901ccc1c61443f7adf31ce5d1/developers/resources/channel.mdx)
(blob `2dc9e98cb034e5648f62a24987699d1ee5df1455`) and
[Guild resource](https://github.com/discord/discord-api-docs/blob/391bea74b9b5850901ccc1c61443f7adf31ce5d1/developers/resources/guild.mdx)
(blob `cff86ba30f928e10ef5813f609aeea0e38b1f8ce`).
The [pinned OpenAPI reference](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json)
uses a union including non-guild variants for both operations; this version
deliberately implements only ordinary non-thread guild-channel HTTP metadata.

## Projection

Five required fields (canonical decimal id and guild_id, channel type,
nonempty string name and signed int32 position) and thirteen optional scalar
fields are typed. The nullable parent_id, topic, rtc_region and
default_sort_order retain independent presence flags. Non-null optional fields
are absent-or-value. Bounds include 100 Unicode scalar channel-name characters
and 1024 topic characters (4096 for forum/media), nonnegative int32 stored voice
metadata, 0–21600 stored rate limits, video quality 1/2, archive duration
60/1440/4320/10080, nullable sort order 0/1 and forum layout 0/1/2.
No scheduling, permission or voice behavior is implemented.

The supported documented non-thread guild discriminators are 0, 2, 4, 5, 13,
14, 15 and 16. The pinned preview spec omits documented 16 (GUILD_MEDIA) and
requires flags, but official HTTP examples omit flags. The projection preserves
optional non-null flags instead of inventing a value. The generic docs also
allow nullable/optional name and optional position; this guild REST subset
follows the preview model for both. When present, flags must fit nonnegative
int32; the gateway-only obfuscation bit fails closed. HTTP list responses omit
inaccessible channels and do not contain threads. The SDK neither infers
missing channels nor requests hidden metadata. Null versus empty list follows
the pinned specification, subject to the 128-entry and 64 KiB local limits.
Each list item must belong to the requested guild, with no duplicate channel
IDs. Single results must match the requested channel ID.

Generic Get Channel can return private DM or thread objects; these are
unsupported, as are thread/DM-only fields. Permission and overwrite fields,
forum tags, default reaction and message-reference metadata are unprojected:
they are not returned, evaluated, resolved or semantically validated. Unknown
fields are subject to structural bounds and duplicate-key rejection only.
Full schema completion is not claimed. Raw permission data, membership,
messages, hidden channel inference, channel modifications, actual guild
queries, real authentication and native network transport are not supplied.

Independent fixtures use entirely authored synthetic local responses, both in
the CLI and via a separate native Blood consumer package. No credentialed/API
test or socket/session is used for these operations. The two rows therefore
remain partial/mock, not full schema/live qualified.

The v0.21 additive [forum/media details API](GUILD-CHANNEL-DETAILS.md) separately projects passive available tag and default-reaction display metadata. The core-only projection above, including the unprojected-field behavior and exact fixture outputs, is unchanged.
