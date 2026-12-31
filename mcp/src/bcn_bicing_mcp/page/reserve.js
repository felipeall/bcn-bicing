// The page that confirms a reservation, for apps that cannot ask the person.
import { element, finished, run, send, show, signIn, stayOpen } from "./common.js";

let reservation = null;

element("confirm").addEventListener("click", () => run(async () => {
  // Whatever happens next, the link is used up.
  show("question");
  finished();
  return (await (await send("POST", reservation)).json()).message;
}));

element("decline").addEventListener("click", () => run(async () => {
  await send("DELETE", reservation);
  finished();
  show();
  return "Nothing was reserved.";
}));

signIn(async (parameters) => {
  const id = parameters.get("id") || "";
  reservation = `/reservation?${new URLSearchParams({ id })}`;
  element("question").textContent = (await (await send("GET", reservation)).json()).question;
  show("question", "confirm", "decline");
  stayOpen(id);
});
