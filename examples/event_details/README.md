# External Guild Scheduled Event detailed metadata consumer

From the SDK root, `sh verify_guild_scheduled_event_details.sh` builds an independent Blood consumer against the public SDK and tests synthetic recurrence rules, exception records, bounded timestamp projections and the same two read-only event metadata methods. It never schedules or expands occurrences, accesses attendees or changes an event. See [model scope and test evidence](../../coverage/GUILD-SCHEDULED-EVENT-DETAILS.md).
