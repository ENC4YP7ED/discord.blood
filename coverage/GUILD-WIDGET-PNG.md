# Public Guild Widget PNG metadata

The public read-only GET /guilds/{guild_id}/widget.png operation gains a typed
request and binary structural metadata projection, separate from the existing
Guild Widget JSON and Widget Settings models.

The [pinned Guild resource](https://github.com/discord/discord-api-docs/blob/391bea74b9b5850901ccc1c61443f7adf31ce5d1/developers/resources/guild.mdx)
(blob cff86ba30f928e10ef5813f609aeea0e38b1f8ce) documents the public image
endpoint and five optional style values, with shield as server default.
The [pinned preview specification](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json)
identifies a binary image/png body. The SDK represents omission explicitly,
canonical guild decimal ID plus five typed style values. There is no arbitrary
query, style inference from image contents, network implementation or live
widget-image retrieval. No real Discord image or documented example was fetched.
The fixture provider supplies bytes explicitly through WidgetPngTransport.

The independently authored parser uses the
[W3C PNG 3rd Edition (2025)](https://www.w3.org/TR/2025/REC-png-3-20250624/)
framing and IHDR constraints: eight-byte signature, first unique length-13
IHDR, big-endian bounded dimensions, valid color/depth combinations, fixed
compression/filter methods and supported interlace values. It verifies every
bounded chunk's length and IEEE CRC32, ASCII type name and reserved bit,
PLTE placement/length/color restrictions, contiguous IDAT presence and
nonempty total data, and final zero-length IEND with no trailing bytes.
Critical unknown and APNG animation chunks are refused. Ancillary chunks
are checked structurally but not interpreted. Local bounds: 262144 bytes,
256 chunks, each dimension at most 8192 and pixel product at most 16777216.
These are intentional stricter SDK limits, not Discord or PNG-wide limits.

The twelve typed metadata fields represent dimensions, bit depth/color,
compression/filter/interlace, byte/chunk/IDAT counts and optional palette
entries. The response classifier accepts only exact image/png success type,
and bounded application/json errors through the existing common classifier.
There is no full PNG conformance claim: IDAT is never decompressed or
validated as zlib, ancillary semantics and scanlines are not checked, and
CRC is corruption detection, not authenticity. Tests separately distinguish
synthetic valid small pixel PNGs from framing-only specimens that need not
decode. No binary image data is returned, rendered, downloaded or persisted.
The metadata cannot prove requested guild/style identity of a PNG response.

Only synthetic offline native fixtures exercise this operation. Credentials,
account/guild state, privileges, actual widget image access or media decoding,
live transport, redirects, sessions and writes remain unsupported. This earns
one partial/mock route, not a fully schema-qualified or fresh-live result.
