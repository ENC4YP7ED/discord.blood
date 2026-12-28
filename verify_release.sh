#!/bin/sh
# Offline by default: every HTTP/HTTPS fixture binds only to loopback.
set -eu
cd "$(dirname "$0")"
sha256sum -c SHA256SUMS.txt >/dev/null
echo "source checksums OK"
sha256sum -c GATEWAY-PUBLIC-SHA256SUMS.txt >/dev/null
sha256sum -c coverage/PROTOCOL-SHA256SUMS.txt >/dev/null
sh ./verify.sh
sh ./verify_consumer.sh
sh ./verify_gateway_bot.sh
sh ./verify_rest_contract.sh
sh ./verify_voice_regions.sh
sh ./verify_read_metadata.sh
sh ./verify_sticker_packs.sh
sh ./verify_sticker_item_display.sh
sh ./verify_application_emojis.sh
sh ./verify_component_emoji_display.sh
sh ./verify_soundboard.sh
sh ./verify_guild_preview.sh
sh ./verify_guild_preview_display.sh
sh ./verify_guild_widget.sh
sh ./verify_guild_onboarding.sh
sh ./verify_application_command_core.sh
sh ./verify_application_command_options.sh
sh ./verify_display_localizations.sh
sh ./verify_rich_embed_text_display.sh
sh ./verify_guild_scheduled_event_core.sh
sh ./verify_guild_scheduled_event_details.sh
sh ./verify_guild_channel_core.sh
sh ./verify_guild_channel_details.sh
sh ./verify_guild_core.sh
sh ./verify_guild_template_core.sh
sh ./verify_guild_widget_png.sh
sh ./verify_guild_invite_display.sh
if [ -n "${DISCORD_PUBLIC_CONSUMER_OUTPUT:-}" ]; then
    sh ./verify_public_gateway.sh "$DISCORD_PUBLIC_CONSUMER_OUTPUT"
else
    sh ./verify_public_gateway.sh
fi
python3 tests/test_https.py
python3 tools/verify_user_routes.py --binary ./discord-blood --manifest coverage/rest-v10.json
python3 tools/verify_user_response.py --binary ./discord-blood
python3 tools/verify_guild_widget_settings.py --binary ./discord-blood
python3 tools/verify_guild_read_settings.py --binary ./discord-blood
python3 tools/verify_guild_roles.py --binary ./discord-blood
python3 tools/verify_guild_emojis.py --binary ./discord-blood
python3 tools/verify_guild_stickers.py --binary ./discord-blood
python3 -m unittest discover -s tests -p test_rest_inventory.py
python3 -m unittest discover -s tests -p test_public_gateway_receipt.py
python3 scripts/test_protocol_inventory.py
if [ -n "${DISCORD_DOCS_DIR:-}" ]; then
    python3 scripts/verify_protocol.py --docs "$DISCORD_DOCS_DIR"
else
    python3 scripts/verify_protocol.py
fi
if [ -n "${DISCORD_V10_SPEC:-}" ]; then
    tmp="$(mktemp -d)"
    trap 'rm -rf -- "$tmp"' EXIT HUP INT TERM
    python3 tools/rest_inventory.py check --spec "$DISCORD_V10_SPEC" --manifest coverage/rest-v10.json --rebuild "$tmp/rest-v10.json"
    cmp coverage/rest-v10.json "$tmp/rest-v10.json"
    echo "canonical REST manifest matches byte-for-byte"
fi
