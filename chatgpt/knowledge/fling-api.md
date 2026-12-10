# Putting an app online from ChatGPT — the Actions

The Claude skill does this with `scripts/fling.py`. A custom GPT has no shell, so it uses the Actions instead — and it CAN
put the app online itself. The contract's closing note (download a ZIP and drop it into Flinger) is for tools that can't;
ignore it. Wherever
another knowledge file says to run a script, use this table.

| The file says | You call |
|---|---|
| `python scripts/contract.py` | `getFlingerRules` (format=text) |
| `python scripts/check.py <folder>` | `runFlingerPreflight` with every text file |
| `python scripts/fling.py <folder>` | `flingApp` with every text file |
| `fling.py --status` / `--wait` | `getFlingStatus` (claim_id in the path, `X-Poll-Secret` header) |
| `fling.py --doctor <folder>` | `getFlingDoctor` (same) |
| `fling.py` waiting for a linked app to go live | `getAppStatus` |
| `fling.py --check <name>` | `getAccountApps` (`name`, `flinger_key`): live, failed, address — any time later |
| `fling.py --account`, `--secrets-file`, `--secret-env` | not available here — see below |

## Flinging

1. Preflight the files and fix every `must_fix` until the verdict is `ready`.
2. `flingApp` with `files` (path → text) and a short `name`. Send text files only: no images or other binaries, no
   `node_modules`, no `.env` with values in it.
3. Read the reply:
   - `needs_region`: put the choices to the person in plain words, say it can't be changed later without downtime, call
     again with their `region`. If it lists one place, don't ask.
   - `action: need_update_choice`: nothing was changed. Ask whether this is a change to the app it names or a new app.
     New: call again with `new: true`. A change: see "After the fling" below.
   - `action: need_always_on_choice`: nothing was put online. The app would be always-on (a server that keeps running):
     tell the person why (`always_on_why`) and what it uses of their plan (`reply`), and ask. Yes: call again with
     `always_on: true`. No: change the app so it needn't keep running (`knowledge/runtime.md`), preflight, fling again.
   - `claimed: true` (the agent is linked) with `queued: true` or no `fqdn`: the app is going into their account and is
     still building. Say so, then call `getAppStatus` (`tenant_id`, `agent_key`) every few seconds until `live` is true
     (give them `fqdn`) or `failed` is true (say it failed and why; there is no claim link to give). Never call it live
     before `live` is true. `getFlingStatus` does not work for these: there is no `claim_id`.
   - `ok` true: give the person `fqdn` as a link, then `claim_url` and what it does (sign in with their email and the
     app moves into their account with its chat; unclaimed apps are taken down after 1 hour — say that once).
   - `ok` false, or a 429: say the `reply` plainly. Too many unclaimed apps means they should open a claim link; don't
     retry in a loop.
   - `ai_note`: tell them first that the app's AI features won't work until it is claimed, and why.
   - `missing_secrets`: those keys are added in Flinger's chat, never written into the code.
4. Keep `claim_id` and `poll_secret`; never show the poll secret to the person.

## After the fling

- A brand-new address can take a minute or two to answer. `getFlingStatus`: `live` true means built; `failed` true
  means it didn't succeed, and `why` says what Flinger saw; `state` `claimed` means the person has taken it.
- Failed: `getFlingDoctor`. It gives a diagnosis, whose fault it is, the exact change when the log names a known cause,
  and the end of the log. Follow `knowledge/doctor.md`: find the FIRST error, fix the app minimally, preflight, fling
  again. At most three attempts, then stop and say what you tried. If it is on Flinger's side, don't change the app.
- Flinging again without being signed in makes a NEW app with a new claim link. An update to the same address only
  happens for a tool the owner has signed in, which a GPT is not — tell them to change the app in Flinger's chat after
  they claim it.
- Then offer what next, one at a time (`knowledge/next.md`): claim it, open it on a phone and try its one job, pick
  a look (`knowledge/pick-a-look.md`), three enhancements for this app. An unclaimed app is hidden from search on purpose, so don't promise Google yet.

## Who is calling: unclaimed, linked, or expired

Check, never assume. Only what Flinger's replies say counts.

| State | How you know | What you do |
|---|---|---|
| Not claimed | `flingApp` replied with `claim_url`; `getFlingStatus` `state` is `open` | Give the claim link. Say it is a countdown (1 hour). Don't call it theirs yet. Say too: on the claim page, leave "also sign in the tool that sent it" ticked — the app and this tool are then saved to their account and later changes update the SAME app, with no new link. |
| Claimed, this chat's agent linked | `getAgentAccount` (with the `agent_key`) says `linked: true` and names the plan; a `flingApp` reply says `claimed: true` | Say so, once. A fling now goes into their account under their plan, with no new claim link. Read `plan` and the limits before you build. |
| Claimed, agent NOT linked | `getFlingStatus` `state` is `claimed`, but `getAgentAccount` says `linked: false` (they said no to "also sign in the tool that sent it") | A fling makes a new app and a new claim link. That is expected, not an error. |
| Expired | `getFlingStatus` `state` is `expired`, or 401/403 from the calls | The app (or the key) is gone. Say so plainly and fling again for a fresh claim link. Don't retry in a loop. |

`needs_region`: ask where the data lives (permanent), call again with `region`. `ai_note`: say its AI won't work until claimed.
Check with `getFlingStatus`; `claimed: true` with no `fqdn` means still building: poll `getAppStatus` until `live`.
With the person's Flinger key instead (no `agent_key`), call `getAccountApps` (`name`, `flinger_key`) the same way: it answers
`live`, `failed` and the address any time later, even before the build has made the app, so never say it can't be looked up.

The `agent_key` arrives once, in the first `flingApp` reply. Keep it for THIS chat only: send it as `X-Flinger-Agent` on
later `flingApp` and `getAgentAccount` calls. It is a credential — once the person links it, it deploys into their
account — so never print it, repeat it, or ask the person to paste it back. A GPT has no memory between chats, so a new
chat starts as a new, unlinked agent. So to change an app flung in an earlier chat, ask the person for their **Flinger key**
(Flinger → Settings → Connected tools) and send it as `flinger_key` in `flingApp`, with the app's usual `name`: that
updates the same app at the same address. Never print the key back. With no key, call `linkAgentAccount` (no key needed on
the first call; keep the `agent_key` it returns), give the person the `url` it returns to open and approve, then call
`getAgentAccount` until `linked` is true; from then on a fling goes into their account. If neither is possible, the person
uses Flinger's own chat to change the app.

## When Flinger adds something new

- **The rules change by themselves.** `getFlingerRules` is fetched live every time, so new limits, runtimes and checks
  reach the GPT with no update. Follow what it returns over anything in these files.
- **A new callable operation does not.** Actions are fixed when `openapi.json` is imported. If Flinger adds an endpoint,
  the GPT cannot call it until the owner re-imports the schema (the Action can import it from the URL
  `/v1/capabilities/openapi.json`, which is always current). Until then, say you can't do that from here and send the
  person to Flinger's chat. Don't guess an endpoint or a request shape.
- The Actions are: `getFlingerRules`, `runFlingerPreflight`, `flingApp`, `getFlingStatus`, `getFlingDoctor`,
  `getAgentAccount`, `linkAgentAccount`, `getAccountApps`.

## Which account, and changing it

When `getAgentAccount` says `linked: true`, tell the person once which account the app will go into (`account_hint`, for
example an**@**ow) and that they can choose another. If you have the `agent_key`, `getFlingerRules` (send it as
`X-Flinger-Agent`) also ends with a line naming the account. If they do not want that account, or want a different one,
call `unlinkAgentAccount` (with the `agent_key`): `linked` is then false and the next `flingApp` makes an unclaimed app with a
`claim_url`; whoever opens it can tick "also sign in the tool that sent it" to link a different account. To switch straight to
a different account, call `linkAgentAccount` with the `agent_key` and give the person the `url`: when they approve it the chat
speaks for that account. Never unlink on your own, and say what you did.

## Keys

A GPT never receives the person's secret keys: tell them where to get each one (`knowledge/credentials.md`), what return
address to register, and that they add the values in Flinger once the app is claimed. Sign in with Google and web
notifications need no keys.

## If a call from code is refused (403, "error 1010")

Flinger's front door turns away requests that carry no real client name, which is what Python's built-in `urllib` sends
by default. When you write code to call Flinger, add the header `User-Agent: flinger-skill` (the tools do this already).
A refused call is not an app error: do not rewrite the app, just send the header and call again.
