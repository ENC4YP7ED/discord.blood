# Standard Sticker Pack metadata (synthetic read-only SDK example)

Two pinned API v10 operations, `list_sticker_packs` and `get_sticker_pack`,
are represented by typed request builders and client response projections.
The list response is an object containing a required array of packs. Each pack
has required id, sku_id, name, nullable description and standard sticker
array, with optional non-null cover_sticker_id and banner_asset_id. Each
standard sticker requires id, name, tags, type 1, nullable format enum 1..4,
nullable description, pack_id and signed int32 sort_value. The decoder
validates all required and nullable shapes, and canonical decimal unsigned
64-bit IDs, while accepting additive correctly formed unknown fields.

Conservative SDK validation requires each embedded standard sticker to
reference its enclosing pack and rejects duplicate pack IDs and sticker IDs
within each pack. The single-pack facade checks response ID against the
requested ID. The shared duplicate-object-key gate bounds arrays/objects to
128 entries, depth to 16, and input to 64KiB. Optional non-null IDs are
represented by absent/null projections only when missing; explicit wire
null is refused. Empty arrays remain valid; other malformed shapes are
refused. These are bounded synthetic metadata contracts, not asset fetching,
sticker rendering, media decoding, ownership or purchase functions.

Both facades require an explicit RestTransport; all fixtures use authored
synthetic names and IDs, no real Discord request, credential, guild or
account data, media download, upload, purchase or mutation. No actual sticker
file, image, Lottie, GIF, or other format bytes are included.

Run `./verify_sticker_packs.sh` for the separate compiled Blood consumer and
independent positive/negative request, response and facade oracle.

Reference: [pinned Discord API v10 standard OpenAPI](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json),
SHA256 151e5dccfa5e3d111fe869c8f13859f17366c40513e7322106357cf38765ead3;
StickerPackResponse, StickerPackCollectionResponse, StandardStickerResponse
and StickerFormatTypes. Existing MIT implementation and upstream attribution retained.
