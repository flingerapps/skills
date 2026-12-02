# Security policy

## Reporting a vulnerability

Please do not open a public issue for a security problem.

Report it privately through this repository's "Report a vulnerability" option on the Security tab (GitHub private vulnerability reporting). Include what you found, which file or instruction it affects, and steps to reproduce it.

## What is in scope

- Instructions or scripts in this repo that could make an AI assistant leak secrets, run unexpected commands, or send data anywhere other than go.flinger.ai.
- Files in this repo that contain a secret, key or personal data.

Problems in the Flinger service itself (go.flinger.ai) can be reported the same way.

## What the skills do

The skills only call go.flinger.ai. Every file in this repo can be read before you install it.

## Supported versions

Only the current contents of the `main` branch are supported. Copies installed with the curl command update themselves. Other installs (zips, the `llm/` pack, rules files) have to be downloaded again.
