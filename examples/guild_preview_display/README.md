# Guild Preview display external consumer

Run `sh verify_guild_preview_display.sh` from the SDK root after building the release CLI. A disposable workspace builds this package against the published SDK and exercises `Client.guild_preview_display` and the existing `guild_preview_request` with independently authored synthetic JSON. No actual endpoint calls, credentials, identity resolution or nested records exposed; source categories are opaque provenance labels, not feature availability or permission decisions. See [the projection and its limits](../../coverage/GUILD-PREVIEW-DISPLAY.md).
