// The page that confirms a reservation, for apps that cannot ask the person.
import { element, run, send, show, signIn } from "./common.js";

let reservation = null;

element("confirm").addEventListener("click", () => run(async () => {
  // Whatever happens next, the link is used up.
  show("question");
  return (await (await send("POST", reservation)).json()).message;
}));

element("decline").addEventListener("click", () => run(async () => {
  await send("DELETE", reservation);
  show();
  return "Nothing was reserved.";
}));

signIn(async (parameters) => {
  reservation = `/reservation?${new URLSearchParams({ id: parameters.get("id") || "" })}`;
  element("question").textContent = (await (await send("GET", reservation)).json()).question;
  show("question", "confirm", "decline");
});
