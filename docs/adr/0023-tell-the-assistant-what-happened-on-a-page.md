# Tell the assistant what happened on a page

## Status

Accepted. Adds to [Confirm on a page when the app cannot ask](./0022-confirm-on-a-page-when-the-app-cannot-ask.md).

## Context

Some apps, such as Muse, can only give the person a link to the server's pages. When the person comes back, the assistant does not know whether they confirmed, declined, failed or closed the window, so they have to tell it.

A server cannot start a conversation in those apps. But Muse can show a link and keep working, so it can wait for an answer.

## Decision

A tool, `wait_for_page`, returns what the person did on any page that the assistant sent them to. It answers after 25 seconds at most, and the assistant calls it again while the person has not finished.

The pages tell the server what happens on them, and an open page says so every few seconds. When it stops, the person has left.

The tool only reads. Confirming still needs the person, on the page.

## Consequences

- The person does not have to report back, as long as the assistant follows the tool's instructions.
- Leaving is noticed after about 10 seconds. Switching to another app on a phone looks the same as closing the page, so the link keeps working.
- An app that shows nothing until the assistant's turn ends must end it first, and learns the result when the person writes again.
- Waiting keeps a request open, and uses the database about once a second.
