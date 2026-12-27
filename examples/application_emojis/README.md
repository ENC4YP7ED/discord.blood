# Application emoji read-only metadata

The pinned standard v10 API specifies `list_application_emojis` and
`get_application_emoji` GET operations. The single response uses the same
EmojiResponse as Guild Emoji; the application collection instead requires
a non-null object field `items` holding an array. This differs from the
nullable direct Guild Emoji array. The implementation reuses the already
typed nested public User projection, including aligned presence flags for
optional nullable fields. It validates canonical decimal uint64 application
and emoji IDs before route construction; the single facade checks returned
emoji ID matches requested ID.

The list wrapper is not interchangeable with null, a raw array, or an object
missing items. Empty items arrays are valid. Shared EmojiResponse fields
require id/name/roles and four Boolean flags, plus optional non-null user.
Shared duplicate-key, duplicate emoji/role ID, bounded body (64KiB), depth
(16), and per-container width (128) validation applies to the wrapper and
nested data. Correctly formed unknown fields may be dropped. No actual user
data, name or asset identity proof is implied.

Both client methods require an explicit RestTransport and fixtures contain
synthetic identifiers and metadata only. No account/application/guild lookup,
credential use, asset download, media reproduction, upload, update or mutation.
The SDK does not implement application ownership or authorization semantics
through these read models.

Run `./verify_application_emojis.sh` to compile the external native fixture
consumer and verify exact request paths, typed projections, valid/invalid
collection shapes, nested data and synthetic facade behavior.

Reference: [pinned Discord standard API v10 OpenAPI](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json),
SHA256 151e5dccfa5e3d111fe869c8f13859f17366c40513e7322106357cf38765ead3;
ListApplicationEmojisResponse and EmojiResponse. Existing upstream MIT
attribution and original project license retained.
