# Example: client facade with a synthetic transport

```blood
provide { discord.MockRest } {
    let client = discord.Client.new()
    let result = client.gateway_bot()?
    assert result.kind == "ok"
    assert result.shards == 1
}
```

The executable provides this example as `./discord-blood client-demo`. The client does not own real networking or credentials. The fixture layer is explicit. Future users can provide an appropriately reviewed transport layer without modifying the SDK client or models.

**Unauthenticated gateway discovery:** the [external consumer](examples/public_gateway/README.md) provides a response via an explicit transport and invokes `Client.new().get_gateway()`. No WebSocket is opened. For typed path-only examples, run `./discord-blood user-routes-demo` and see [User read routes](coverage/USER-READ-ROUTES.md).

**Gateway Bot metadata:** `./discord-blood gateway-bot-details-demo` demonstrates the new optional typed result without connecting. The [separate native example](examples/gateway_bot/README.md) tests required field shapes, limits, and error outcomes.

**Typed public User response:** `./discord-blood user-details-demo` returns the synthetic public UserResponse from an explicitly provided mock transport. Direct callers may use `Client.get_user_details(id)` with a validated `UserSnowflake` and their own authorized, reviewed transport.

**Shared response metadata:** compile the [external RestContract consumer](examples/rest_contract/README.md) with `./verify_rest_contract.sh`. **Guild Widget Settings:** `./discord-blood guild-widget-demo` demonstrates the typed Boolean and nullable channel ID with a mock provider. No actual guild lookup.

**Voice Region list metadata:** compile the [external fixture package](examples/voice_regions/README.md) with `./verify_voice_regions.sh`. **Guild read settings:** run `./discord-blood guild-vanity-demo` or `./discord-blood guild-welcome-demo` for synthetic projections; see [Guild read settings](coverage/GUILD-READ-SETTINGS.md).

**Guild Roles:** `./discord-blood guild-roles-demo` or `./discord-blood guild-role-demo` uses synthetic read-only data; see [Guild Roles](coverage/GUILD-ROLES.md). **Stage / application metadata:** compile the [external fixture package](examples/read_metadata/README.md) with `./verify_read_metadata.sh`. No permission execution or session changes.

**Standard Sticker Packs:** compile the [external fixture package](examples/sticker_packs/README.md) with `./verify_sticker_packs.sh`. **Guild Emojis:** run `./discord-blood guild-emoji-demo` or `./discord-blood guild-emojis-demo` for synthetic projections; see [Guild Emojis](coverage/GUILD-EMOJIS.md). No asset fetch or actual guild lookups.

**Application Emoji:** compile the [external fixture package](examples/application_emojis/README.md) with `./verify_application_emojis.sh`. **Guild / generic Sticker:** use `./discord-blood guild-stickers-demo` or `./discord-blood sticker-demo` for synthetic projections; see [Guild Stickers](coverage/GUILD-STICKERS.md). No actual app/guild lookup or asset access.

**Soundboard metadata:** compile the [external fixture package](examples/soundboard/README.md) with `./verify_soundboard.sh`. **Guild Preview:** `./discord-blood guild-preview-demo` or `./verify_guild_preview.sh` (after building the release CLI) exercises an external Blood consumer against synthetic data. See [Guild Preview](coverage/GUILD-PREVIEW.md). No audio, actual lookup or mutation.

**Guild Widget JSON:** compile the [external fixture package](examples/guild_widget/README.md) with `./verify_guild_widget.sh`. **Guild Onboarding:** use `./discord-blood guild-onboarding-demo` or `./verify_guild_onboarding.sh` (after building the release CLI); see [onboarding metadata](coverage/GUILD-ONBOARDING.md). No actual lookups, URL following or grants.

**Application Command core:** compile the [external fixture package](examples/command_core/README.md) with `./verify_application_command_core.sh`, or use `./discord-blood app-command-cores-demo 42 true` and `./discord-blood guild-command-core-demo 42 44 43` for synthetic projections. Nonempty option trees are deliberately unsupported; no real commands are looked up or run.

**Application Command details:** compile the [external option-tree fixture package](examples/command_options/README.md) with `./verify_application_command_options.sh`, or use `./discord-blood app-command-details-demo 42 43` for a synthetic nested example. The separate v0.12 core-only fixture behavior is unchanged; no actual command lookup, execution or registration.

**Guild Scheduled Event core:** compile the [external event fixture package](examples/event_core/README.md) with `./verify_guild_scheduled_event_core.sh`, or use `./discord-blood scheduled-event-cores-demo 42 true` and `./discord-blood scheduled-event-core-demo 42 43 none` for synthetic metadata. No actual lookup, attendees, event scheduling or changes.

**Guild Scheduled Event details:** compile the [external recurrence/exception fixture package](examples/event_details/README.md) with `./verify_guild_scheduled_event_details.sh`, or use `./discord-blood scheduled-event-details-demo 42 43 true` for synthetic detailed metadata. Prior nonrecurring core API is unchanged. No real events, attendees or recurrence expansion.

**Guild Channel core:** compile the [external fixture package](examples/guild_channel_core/README.md) with `sh verify_guild_channel_core.sh`, or use `./discord-blood guild-channel-core-demo 43` and `./discord-blood guild-channel-cores-demo 42` for synthetic metadata. See [the projection and its limitations](coverage/GUILD-CHANNEL-CORE.md). No actual lookup, permission evaluation, private/thread metadata, or channel changes.

**Guild core:** compile the [external fixture package](examples/guild_core/README.md) with `sh verify_guild_core.sh`, or use `./discord-blood guild-core-demo 42 true` for synthetic display/aggregate metadata. See [the projection and its limitations](coverage/GUILD-CORE.md). No actual lookup, owner/member data or permission/settings behavior.

**Guild Template core:** compile the [external fixture package](examples/guild_template_core/README.md) with `sh verify_guild_template_core.sh`, or use `./discord-blood guild-template-core-demo Fixture42` for synthetic display/usage and timestamp metadata. See [the projection and its limitations](coverage/GUILD-TEMPLATE-CORE.md). No actual lookup, creator data, privileged list, clone/import/sync or permission behavior.

**Guild Widget PNG:** compile the [external binary fixture package](examples/guild_widget_png/README.md) with `sh verify_guild_widget_png.sh`, or use `./discord-blood guild-widget-png-demo 42 banner1` for synthetic 1x1 PNG structural metadata. See [the projection and its limitations](coverage/GUILD-WIDGET-PNG.md). No actual widget image lookup, binary-image return, pixel decode, render or network transport.

**Guild Invite display:** compile the [external fixture package](examples/guild_invite_display/README.md) with `sh verify_guild_invite_display.sh`, or use the entirely synthetic `./discord-blood guild-invite-display-demo FixtureInvite42 true` for display/aggregate metadata. See [the projection and its limitations](coverage/GUILD-INVITE-DISPLAY.md). No actual invite lookup, code returned by display, creator/target identities, join or permission behavior.

**Guild Channel details:** compile the [external passive display fixture package](examples/guild_channel_details/README.md) with `sh verify_guild_channel_details.sh`, or use `./discord-blood guild-channel-details-demo 43` for synthetic forum/media display metadata. See [the projection and its limitations](coverage/GUILD-CHANNEL-DETAILS.md). No actual lookup, moderated projection, permission, search, tag or reaction action.

**Guild Preview display:** compile the [external passive display fixture](examples/guild_preview_display/README.md) with `sh verify_guild_preview_display.sh`, or use `./discord-blood guild-preview-display-demo 42` for entirely synthetic scalar preview metadata and feature provenance categories. See [the projection and its limitations](coverage/GUILD-PREVIEW-DISPLAY.md). No nested records/identities, permission inference, actual lookup or mutation.

**Compact Sticker Item display:** compile the [external local fixture package](examples/sticker_item_display/README.md) with `sh verify_sticker_item_display.sh`. Single object and raw array parsers take caller-supplied synthetic JSON; `./discord-blood sticker-item-display` and `./discord-blood sticker-item-displays` are fixture CLI modes. See [the projection and its limitations](coverage/STICKER-ITEM-DISPLAY.md). No message envelope/access, asset lookup, media bytes or rendering.

**Passive Component Emoji display:** compile the [external local fixture package](examples/component_emoji_display/README.md) with `sh verify_component_emoji_display.sh`, or use `./discord-blood component-emoji-display` with independently authored synthetic JSON. See [the projection and its limitations](coverage/COMPONENT-EMOJI-DISPLAY.md). No component envelope/action, reaction, asset lookup, actual identity or rendering.

**Passive display localization:** compile the [external local fixture package](examples/display_localizations/README.md) with `sh verify_display_localizations.sh`. Single raw map with field class, or explicit known locale and supplied default, is parsed offline by `./discord-blood display-localization-map name` and `./discord-blood display-localization-select name de label`. See [the projection and its limitations](coverage/DISPLAY-LOCALIZATIONS.md). No account locale inference, command envelope/action or network access.

**Passive rich-embed text display:** compile the [external local fixture package](examples/rich_embed_text_display/README.md) with `sh verify_rich_embed_text_display.sh` after building the CLI. Use `./discord-blood rich-embed-text-display` with an independently authored synthetic text-only raw object. See [the projection and its limitations](coverage/RICH-EMBED-TEXT-DISPLAY.md). No message envelope, outgoing payload, URL/media, rendering, actual account/message access or network.
