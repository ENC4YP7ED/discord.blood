# Ordinary public Guild Invite display metadata

The public read-only GET /invites/{code} operation gains a native typed
caller-supplied opaque identifier and optional Boolean with_counts query.
The [pinned Invite resource](https://github.com/discord/discord-api-docs/blob/391bea74b9b5850901ccc1c61443f7adf31ce5d1/developers/resources/invite.mdx)
(blob dc5e5c3a489b988a2ead9ae878201750672d5108) and the
[pinned preview specification](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json)
distinguish this ordinary GET from permission-gated invite/target-user
operations. The request constructor shares the preceding template code's
conservative path-safe subset (1–128 ASCII letters/digits/hyphen/underscore)
and accepts only omitted/true/false with_counts. No code discovery,
generation, link following, joining, target or scheduled-event query is
provided. The returned code must match exactly but is never projected,
returned as metadata, or recorded by this SDK.

The bounded projection accepts Guild type0 only. A partial Guild display
object has canonical ID, name and nullable icon, description, splash and
banner. The separately optional non-null guild_id must match if supplied
(the preview requires it, but the official generic object/examples omit it).
The channel is required nullable as documented (preview requires non-null);
when present it must be a non-thread guild display object with canonical
ID, documented non-thread guild type and nullable name. No private DM,
friend, thread, recipients, member or thread metadata is supported.
Existing conservative display-name and path-validation helpers are reused
without changing previous models.

The required nullable expires_at retains its original string and exact UTC
seconds/nanoseconds from the prior bounded ISO8601 parser; no expiry
decision is made or scheduling attempted. The older example omits expiry;
this local subset follows the structure and preview required field. The
optional approximate aggregate member/presence counts preserve absent/null/
value and fit nonnegative int32. When with_counts=true, both numeric counts
must exist; no counts are inferred and no estimated relationship is enforced.

Target, stream, embedded-application, scheduled-event, stage and role-assignment
variants are deliberately refused rather than interpreted; only omitted or
zero flags and absent/null/empty roles are accepted. Inviter, account
identities, feature/permission details and other unprojected metadata are not
returned or semantically interpreted. All objects are subject to the common
64 KiB, depth 16, bounded array/object and duplicate-key guard.
No actual invite or guild/member lookup, code use, acceptance, privileged
target-user list, role grants, permission calculation, media retrieval,
mutation, session or network transport occurs. Only synthetic local fixture
data is used. This earns one partial/mock route, not full schema/live credit.
