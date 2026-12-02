# Automatic LinkedIn posting

This repo can publish the complete, dated English drafts in
[`PLAN_WEEK_EN_LINKEDIN.md`](./PLAN_WEEK_EN_LINKEDIN.md) through LinkedIn's official Posts API.
It publishes one text-only post per weekday at 08:30 local time. It does not use browser
automation, upload images, or add first comments.

## 1. Get LinkedIn API access

Create or select your LinkedIn Developer app and obtain permission for `w_member_social`.
LinkedIn must grant your app access to this permission; an access token alone does not grant it.
Use LinkedIn's [3-legged OAuth flow](https://learn.microsoft.com/en-us/linkedin/shared/authentication/authorization-code-flow)
to authorize your own member account. Never send your token or client secret in chat or commit it.

Find your member ID through the LinkedIn authorization flow's profile/userinfo response and set
the author as `urn:li:person:<member-id>`. The publisher only creates public member posts.

## 2. Configure locally

Copy `.env.example` to `.env` and set your access token and author URN. `.env` is ignored by git.
The access token can expire; when it does, publishing fails visibly and you must replace it locally.
The `202611` API version is the current default used by the docs when this integration was added;
update it when LinkedIn sunsets that version.

## 3. Preview, then install

From the repository root:

```sh
PYTHONPATH=src python3 -m eti.linkedin_autopost --preview
PYTHONPATH=src python3 -m eti.linkedin_autopost --install-launchd
```

Preview before installing. On its first run, the publisher snapshots complete drafts
whose planned dates have not passed. It skips unfinished placeholders and posts whose weekday
labels do not match their dates. Weekend drafts remain in the queue and are published on the next
weekday run. After the snapshot, edits to the plan do not silently alter the queue.
After adding new future drafts, run `PYTHONPATH=src python3 -m eti.linkedin_autopost --refresh-queue`
to append them without changing already queued or published entries.

The LaunchAgent runs Monday through Friday at 08:30 and keeps its queue and send history under
`~/Library/Application Support/solar-storage-investment-lab/`. It records at most one successful
post per local calendar day. A rejected request is reported and may be retried on a later weekday.
If the server returns an error or the connection drops after a request, the result may be
ambiguous; the publisher pauses instead of risking a duplicate. Check LinkedIn, then resolve it
with:

```sh
PYTHONPATH=src python3 -m eti.linkedin_autopost --resolve-uncertain posted
# or, only after confirming that no post was created:
PYTHONPATH=src python3 -m eti.linkedin_autopost --resolve-uncertain retry
```

The API uses LinkedIn's versioned [Posts API](https://learn.microsoft.com/en-us/linkedin/marketing/community-management/shares/posts-api?view=li-lms-2026-11).
LinkedIn does not provide a public scheduling API for these posts; the local macOS LaunchAgent
triggers publication at the scheduled time.
