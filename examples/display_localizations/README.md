# Passive display localization external consumer

Run `sh verify_display_localizations.sh` after building the release CLI. A disposable workspace builds this independent package against the SDK and passes local synthetic dictionaries to the exported passive display map and exact-locale fallback helpers. No transport, account/device locale inference, command envelope, action or registration. See [the projection and its limitations](../../coverage/DISPLAY-LOCALIZATIONS.md).
