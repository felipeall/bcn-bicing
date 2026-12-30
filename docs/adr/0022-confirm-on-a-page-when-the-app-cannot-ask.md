# Confirm on a page when the app cannot ask

## Status

Accepted. Adds to [Let an assistant reserve only with confirmation](./0016-let-an-assistant-reserve-only-with-confirmation.md).

## Context

A reservation needs the person's confirmation, which the server asks for through the assistant's app. Some apps, such as Muse, cannot show it, so people could not reserve there.

Letting the assistant ask in the chat would be simplest, but then nothing stops it from answering for the person. An app also holds a token for the server, so a confirmation that accepts any token could be given by the assistant itself.

## Decision

When the app cannot show the confirmation, the tool reserves nothing and returns a link. The person opens it, signs in, sees the station, the bike type and the warning about strikes, and confirms or declines there.

The page only accepts a sign-in made on that page. A token that belongs to an assistant's app is refused.

Apps that can show the confirmation keep using it.

## Consequences

- People can reserve from any app, with one more step.
- The assistant is not told what happened on the page. It must read the current reservations.
- An assistant that controls a browser where the person is already signed in could press the button. People should not let it open the link.
