# Public single Guild Template core metadata

The public single-template read-only GET /guilds/templates/{code} operation
gains a typed request constructor and Client.guild_template_core facade.
The caller supplies an explicit synthetic response provider. The pinned
[Guild Template resource](https://github.com/discord/discord-api-docs/blob/391bea74b9b5850901ccc1c61443f7adf31ce5d1/developers/resources/guild-template.mdx)
(blob ace6179a3932f9c7fbd6943617a294865300fab0) and the
[pinned preview specification](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json)
distinguish this public single-template operation from the guild-scoped
MANAGE_GUILD template-list operation. That separate privileged list and
all template create/sync/update/delete/import operations are unsupported.

Eight required outer fields are projected: opaque case-sensitive template
code, name, nullable description, nonnegative int32 use count, original
created/updated timestamps, canonical source guild ID and nullable is_dirty
Boolean. Name (1–100 scalars), description (0–120 scalars) adopt the documented
creation-time bounds as a conservative local read subset. The code is a
bounded path-safe subset (1–128 ASCII letters/digits/hyphen/underscore), since
the docs specify a string without defining a complete code alphabet or length.
The facade compares the exact returned code, with no case normalization,
search, invitation follow, or source-guild lookup. IDs remain opaque decimals.

The required serialized source guild is projected only into name, nullable
description, 34 pinned locale names and optional nullable icon_hash with
presence. The latter is in a documented example, but not the preview snapshot
schema. The existing conservative normal guild display-name subset is reused;
no original role/channel snapshot, placeholder IDs, creator or other account
identities, permissions, security settings or incident data are returned or
evaluated. Remaining nested metadata is subject to structural bounds and
recursive duplicate-key rejection only, not semantically interpreted.

The two timestamps reuse the previously verified conservative RFC3339/ISO8601
parser, preserving exact input strings plus UTC seconds and nanoseconds.
Creation must not be later than last update, including normalized offsets and
subsecond precision. This is passive display metadata, not a synchronization
or scheduling mechanism.

The local input cap is 64 KiB, depth 16, bounded arrays/objects, no duplicate
keys or malformed surrogate pairs. Synthetic fixtures exercise only the
native request/response projection and independent consumer envelope. The
SDK does not fetch any actual template or media, expose private data, evaluate
permissions, clone/import/sync a template, create a guild, join, make any
mutation, open a real session or use any credentials. One partial/mock route
is earned; no full schema or fresh-live qualification.
