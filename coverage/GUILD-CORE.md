# Ordinary Guild HTTP core metadata

The read-only GET /guilds/{guild_id} operation gains a native typed request
constructor guild_core_request and Client.guild_core facade. The optional
Boolean with_counts query distinguishes absent, true and false; no other query
or arbitrary URI is accepted. An explicit injected fixture transport supplies
only synthetic data. This is separate from Guild Preview and Guild Settings.

References: [Guild resource](https://github.com/discord/discord-api-docs/blob/391bea74b9b5850901ccc1c61443f7adf31ce5d1/developers/resources/guild.mdx)
(blob cff86ba30f928e10ef5813f609aeea0e38b1f8ce), [locale reference](https://github.com/discord/discord-api-docs/blob/391bea74b9b5850901ccc1c61443f7adf31ce5d1/developers/reference.mdx)
(blob 84b08176e55d63e634dbcd8c005d3876f91c1e01) and [pinned preview specification](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json).

The bounded projection types 20 scalar or list-valued fields: eleven required
fields for canonical guild ID, name, four nullable display asset/description
fields, feature list, locale, premium tier, progress bar Boolean and
age-restriction enum; nine optional display/capacity/count fields. Five optional
nullable fields retain explicit presence: discovery_splash, home_header,
max_presences, approximate_member_count, approximate_presence_count.
The first two are optional despite the preview required list because official
docs conditionally describe discovery imagery and omit home_header.
Capacity and boost counts follow official optionality, with nonnegative int32
ranges. Approximate aggregate counts accept preview null/absence in the raw
projection; with_counts=true requires both numeric counts in the facade.
No estimated or inferred counts are manufactured, and no arithmetic relationship
is imposed on approximate values. With counts false/omitted, optional returned
counts remain metadata. The requested and returned guild ID must agree.

Names use a conservative 2–100 Unicode scalar subset without ASCII control
characters or leading/trailing ASCII spaces; no Unicode whitespace
normalization is attempted. Locale accepts the 34 pinned enum names (official
reference table lists 32, preview also ar and he). Premium tier and age
category are bounded numeric 0–3. Features must be unique, bounded ASCII
identifier tokens (1–64 uppercase/digit/underscore, beginning with a letter);
the 29-name preview plus five documented additional names form a 34-name union.
Well-formed unknown labels, including the example-only historical COMMERCE,
remain opaque and are separately identified as unrecognized. They are never
treated as supported behavior or permission. Neither previously strict Guild
Preview enum nor its tests are changed.

The parser accepts at most 64 KiB, depth 16 and bounded arrays/objects through
the shared recursive duplicate-key gate. Non-projected fields are not
semantically interpreted, and user-relative owner/permissions or unavailable
gateway objects are refused. Owner/creator identity, roles, permissions,
emojis, stickers, invite links, moderation/security settings and incident
data are not exposed; no member query, role grants, permission calculation,
mutation, real gateway session or network transport is implemented. No actual
authenticated operation is tested. The operation earns one partial/mock row,
not a schema-complete or fresh-live result.
