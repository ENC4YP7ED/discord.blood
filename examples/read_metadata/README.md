# Stage Instance and Application Role Connections Metadata read models

Two documented API v10 GET operations, `get_stage_instance` and
`get_application_role_connections_metadata`, are represented by typed request
constructors and separate response models. The facade uses an explicitly
injected transport and all included examples are synthetic. It does not open a
stage, join voice, evaluate role conditions, modify metadata, grant roles, or
make actual account/application/guild lookups.

Stage Instance requires seven fields, including canonical decimal unsigned
64-bit guild, channel and stage IDs; nullable scheduled-event ID; topic
string; Boolean discoverability flag; and the documented 1/2 privacy-level
enum (retain deprecated value 1 as data). The response channel ID must match
the requested channel.

Application Role Connections Metadata supports a nullable array of rows with
all four required fields (enumerated type 1..8, key, name, description) and
two optional nullable localization-map fields. Both maps accept arbitrary
string keys and string values according to the pinned schema; explicit
presence flags distinguish absent from null. An empty map or array remains
distinct from a null value. Duplicate metadata keys are refused as a
conservative SDK policy. No interpretation of the comparison enum as an
authorization decision is implemented.

Both decoders reuse the bounded duplicate-key validator. Bodies are limited
to 64KiB, depth 16, and 128 object members/array entries. Unknown correctly
formed fields can be dropped, but duplicate object members, including
nested unknown fields, are rejected. Numeric enums require integer wire
representation. SDK limits are deliberately conservative, not a claim about
every potential future upstream value.

Run `./verify_read_metadata.sh` to compile the independent native Blood
consumer and run exact path, typed projection, malformed and synthetic
facade fixtures.

Sources: [pinned Discord standard API v10 OpenAPI](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json),
SHA256 151e5dccfa5e3d111fe869c8f13859f17366c40513e7322106357cf38765ead3;
StageInstanceResponse, StageInstancesPrivacyLevels,
ApplicationRoleConnectionsMetadataItemResponse and MetadataItemTypes.
Existing MIT source and upstream attribution remain applicable.
