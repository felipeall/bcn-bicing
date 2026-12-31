// What the pages share: messages, requests, and signing in to the server.

export const config = JSON.parse(document.getElementById("config").textContent);
export const element = (id) => document.getElementById(id);
const say = (message) => { element("message").textContent = message; };

// Shows these parts of the page, and hides the others that can be hidden.
const parts = [...document.querySelectorAll("[hidden]")];
export const show = (...ids) => {
  for (const part of parts) part.hidden = !ids.includes(part.id);
};

// Says what went wrong, in words for the person.
export class Problem extends Error {}

// Nobody is signed in, or not any more.
class SignedOut extends Problem {}

let token = null;

export async function ask(address, options, unreachable) {
  try {
    return await fetch(address, { credentials: "omit", ...options });
  } catch {
    throw new Problem(unreachable);
  }
}

async function reason(answer) {
  const body = await answer.json().catch(() => ({}));
  return body.error || `The server answered with status ${answer.status}.`;
}

const encode = (bytes) =>
  btoa(String.fromCharCode(...bytes)).replaceAll("+", "-").replaceAll("/", "_").replace(/=+$/, "");
const random = () => encode(crypto.getRandomValues(new Uint8Array(32)));

async function goToLogin() {
  const state = random();
  const verifier = random();
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(verifier));
  sessionStorage.setItem("login", JSON.stringify({ state, verifier, search: location.search }));
  location.assign(`${config.login.address}?${new URLSearchParams({
    response_type: "code",
    client_id: config.login.client_id,
    redirect_uri: config.login.redirect_uri,
    resource: config.login.resource,
    code_challenge: encode(new Uint8Array(digest)),
    code_challenge_method: "S256",
    state,
  })}`);
}

async function backFromLogin(answer) {
  const asked = JSON.parse(sessionStorage.getItem("login") || "null");
  sessionStorage.removeItem("login");
  const issuer = answer.get("iss");
  if (!asked || answer.get("state") !== asked.state || (issuer && issuer !== config.login.issuer)) {
    throw new Problem("This sign-in did not start here. Please sign in again.");
  }
  if (!answer.get("code")) throw new Problem("You did not finish signing in.");
  const found = await ask("/pages/token", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      page: config.login.page, code: answer.get("code"), verifier: asked.verifier,
    }),
  }, "The server is not answering. Try again later.");
  if (!found.ok) throw new Problem(await reason(found));
  token = (await found.json()).access_token;
  return asked.search;
}

// Sends a request as the person who signed in.
export async function send(method, address, body) {
  const answer = await ask(address, {
    method,
    // For the cookie that remembers the person. The script cannot read it.
    credentials: "same-origin",
    headers: {
      "Content-Type": "application/json",
      ...(token && { Authorization: `Bearer ${token}` }),
    },
    body: body && JSON.stringify(body),
  }, "The server is not answering. Try again later.");
  if (answer.status === 401 && config.login) {
    show("login");
    throw new SignedOut("Your sign-in to the server ran out. Please sign in again.");
  }
  if (!answer.ok) throw new Problem(await reason(answer));
  return answer;
}

export async function run(work) {
  const buttons = [...document.querySelectorAll("button")];
  for (const button of buttons) button.disabled = true;
  say("One moment…");
  try {
    say((await work()) || "");
  } catch (error) {
    say(error instanceof Problem ? error.message : "Something went wrong. Please try again.");
  } finally {
    for (const button of buttons) button.disabled = false;
  }
}

// While the page is open it says so, and the assistant learns if the person leaves.
let staying;
export const finished = () => clearInterval(staying);
export function stayOpen(id) {
  const tell = () => fetch(`/pages/open?${new URLSearchParams({ id })}`, {
    method: "POST",
    credentials: "same-origin",
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  }).catch(() => {});
  finished();
  tell();
  staying = setInterval(tell, 3000);
}

// Offers to sign in. Once the person is back, calls ready with the address's parameters as they
// were before signing in.
// If the server remembers the person in this browser, there is no sign-in.
export function signIn(ready) {
  element("login").addEventListener("click", () => run(goToLogin));
  const answer = new URLSearchParams(location.search);
  if (!answer.has("code") && !answer.has("error")) {
    run(async () => {
      try {
        return await ready(answer);
      } catch (error) {
        if (!(error instanceof SignedOut)) throw error;
        show("login");
      }
    });
    return;
  }
  show("login");
  // The code must not stay in the address bar or the history.
  history.replaceState(null, "", location.pathname);
  run(async () => {
    const search = await backFromLogin(answer);
    history.replaceState(null, "", location.pathname + search);
    return ready(new URLSearchParams(search));
  });
}
