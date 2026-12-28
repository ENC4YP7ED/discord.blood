# Public Guild Widget PNG fixture consumer

This separate native fixture package imports the typed WidgetImageStyle,
WidgetPngReply and WidgetPngMetadata. Its synthetic-only provider explicitly
receives locally authored byte arrays and the exact fixed GET path. PNG
framing/CRC/metadata is inspected without returning image bytes, pixel decode,
display, downloading or accessing a real guild. Run sh verify_guild_widget_png.sh
after building the release CLI. See [coverage details](../../coverage/GUILD-WIDGET-PNG.md).
