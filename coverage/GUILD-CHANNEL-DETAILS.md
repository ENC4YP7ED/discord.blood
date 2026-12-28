# Passive forum/media channel tag and default-reaction display

The additive Client.guild_channel_details and Client.guild_channel_details_list
projections extend the same two ordinary non-thread Guild Channel read-only
GET routes as the existing core model. It does not add route credit.
Existing Client.guild_channel_core and Client.guild_channel_cores behavior is
unchanged, with exact legacy fixture comparisons.

References: [pinned Channel resource](https://github.com/discord/discord-api-docs/blob/391bea74b9b5850901ccc1c61443f7adf31ce5d1/developers/resources/channel.mdx)
(blob 2dc9e98cb034e5648f62a24987699d1ee5df1455), [Guild resource](https://github.com/discord/discord-api-docs/blob/391bea74b9b5850901ccc1c61443f7adf31ce5d1/developers/resources/guild.mdx)
(blob cff86ba30f928e10ef5813f609aeea0e38b1f8ce) and the [pinned preview specification](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json).
Forum/media (15/16) tags contain canonical ID, display name of 0–20 Unicode
scalars and required nullable emoji_id/emoji_name pair; both null or exactly
one non-null are accepted. The required moderated property is checked only
as a Boolean wire shape, never projected, interpreted or used for policy.
Unique canonical tag IDs and maximum 20 entries are enforced as a conservative
local bound aligned with the documented update-side limit. Absent and empty
available_tags are distinct; null is refused. This model does not evaluate
write constraints, tag moderation or apply a tag.

An optional nullable default_reaction_emoji object maintains explicit presence.
When non-null it contains exactly one non-null emoji_id or emoji_name per
the official object description (the preview schema merely types both as
required nullable). Custom emoji IDs are canonical opaque decimals;
non-null Unicode labels are bounded to 1–64 scalars locally without emoji
grammar, normalization, rendering or external resolution. A non-forum/media
channel may omit the display fields or have a null default reaction; non-null
tag array or default reaction in other types is refused, including an empty
tag array. Unknown unprojected forum/tag properties are subject to structural
bounds but not semantically interpreted.

The existing core channel projection enforces canonical requested identities,
ordinary guild types, non-thread/non-DM and no gateway-obfuscated HTTP
metadata. List null versus empty, guild identity, unique channel IDs, maximum
128 entries, 64 KiB body, depth16 and recursive duplicate-key/surrogate
rejection remain active. Additive display error/response fixtures use explicit
synthetic injected transport and a separate compiled Blood consumer. No
actual guild/channel or thread lookup, message references, permission
overwrites, roles, search/default tag settings, applied thread tags, tag or
reaction action, membership, credentials, mutation, network or live session.
The two already-partial REST rows remain partial/mock, no full schema or
live qualification.
