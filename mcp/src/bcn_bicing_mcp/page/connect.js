// The page that connects a SMOU account. The hosted server and the connect command both serve it.
// The password goes from here to SMOU, and nowhere else.
"use strict";

const config = JSON.parse(document.getElementById("config").textContent);
const element = (id) => document.getElementById(id);
const say = (message) => { element("message").textContent = message; };
const show = (...ids) => {
  for (const id of ["login", "smou", "disconnect"]) element(id).hidden = !ids.includes(id);
};

// Says what went wrong, in words for the person.
class Problem extends Error {}

let token = null;

async function ask(address, options, unreachable) {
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

// Signing in to the server. Only the hosted page needs it: the command has already done it.

const encode = (bytes) =>
  btoa(String.fromCharCode(...bytes)).replaceAll("+", "-").replaceAll("/", "_").replace(/=+$/, "");
const random = () => encode(crypto.getRandomValues(new Uint8Array(32)));

async function goToLogin() {
  const state = random();
  const verifier = random();
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(verifier));
  sessionStorage.setItem("login", JSON.stringify({ state, verifier }));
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
  const found = await ask("/connect/token", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ code: answer.get("code"), verifier: asked.verifier }),
  }, "The server is not answering. Try again later.");
  if (!found.ok) throw new Problem(await reason(found));
  token = (await found.json()).access_token;
}

// Signing in to SMOU, and handing over the session

async function smouSession(email, password) {
  const answer = await ask(config.smou.address, {
    method: "POST",
    headers: config.smou.headers,
    body: new URLSearchParams({ ...config.smou.form, username: email, password }),
  }, "SMOU is not answering. Try again later.");
  const body = await answer.json().catch(() => ({}));
  if (body.errorCode === config.smou.refusal) {
    throw new Problem("SMOU did not accept this email and password.");
  }
  if (answer.status !== 200 || !body.access_token) {
    throw new Problem("SMOU is not answering properly. Try again later.");
  }
  return {
    user_id: body.userId,
    access_token: body.access_token,
    refresh_token: body.refresh_token,
    expires_at: new Date(Date.now() + body.expires_in * 1000).toISOString(),
  };
}

async function send(method, session) {
  const answer = await ask(config.session, {
    method,
    headers: {
      "Content-Type": "application/json",
      ...(token && { Authorization: `Bearer ${token}` }),
    },
    body: session && JSON.stringify(session),
  }, "The server is not answering. Try again later.");
  if (answer.status === 401 && config.login) {
    show("login");
    throw new Problem("Your sign-in to the server ran out. Please sign in again.");
  }
  if (!answer.ok) throw new Problem(await reason(answer));
  return answer;
}

async function run(work) {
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

element("login").addEventListener("click", () => run(goToLogin));

element("smou").addEventListener("submit", (event) => {
  event.preventDefault();
  run(async () => {
    const session = await smouSession(element("email").value.trim(), element("password").value);
    await send("PUT", session);
    element("password").value = "";
    show(...(config.login ? ["disconnect"] : []));
    return "Connected. You can close this page and go back to your assistant.";
  });
});

element("disconnect").addEventListener("click", () => run(async () => {
  await send("DELETE");
  show("smou");
  return "Disconnected. The server no longer has your SMOU session.";
}));

element("server").textContent = config.server;
if (!config.login) {
  show("smou");
} else {
  show("login");
  const answer = new URLSearchParams(location.search);
  if (answer.has("code") || answer.has("error")) {
    // The code must not stay in the address bar or the history.
    history.replaceState(null, "", location.pathname);
    run(async () => {
      await backFromLogin(answer);
      // Someone who may not use the server learns it here, before typing a password.
      const { connected } = await (await send("GET")).json();
      show("smou", ...(connected ? ["disconnect"] : []));
      if (connected) return "SMOU is already connected. You can connect it again, or disconnect it.";
    });
  }
}
