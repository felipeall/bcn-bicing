// The page that connects a SMOU account. The hosted server and the connect command both serve it.
// The password goes from here to SMOU, and nowhere else.
import {
  Problem, ask, config, element, finished, run, send, show, signIn, stayOpen,
} from "./common.js";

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

element("smou").addEventListener("submit", (event) => {
  event.preventDefault();
  run(async () => {
    const session = await smouSession(element("email").value.trim(), element("password").value);
    await send("PUT", config.session, session);
    element("password").value = "";
    finished();
    show(...(config.login ? ["disconnect"] : []));
    return "Connected. You can close this page and go back to your assistant.";
  });
});

element("disconnect").addEventListener("click", () => run(async () => {
  await send("DELETE", config.session);
  finished();
  // The server has forgotten this browser too.
  show("login");
  return "Disconnected. The server no longer has your SMOU session.";
}));

element("server").textContent = config.server;
if (!config.login) {
  // The command has already signed in.
  show("smou");
} else {
  signIn(async () => {
    // Someone who may not use the server learns it here, before typing a password.
    const { connected } = await (await send("GET", config.session)).json();
    show("smou", ...(connected ? ["disconnect"] : []));
    stayOpen("connect");
    if (connected) return "SMOU is already connected. You can connect it again, or disconnect it.";
  });
}
