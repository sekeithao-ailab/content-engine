#!/usr/bin/env bash
# Prints a curl config for Apify auth. Use it as:
#   curl -s -K <(tools/apify_auth.sh) https://api.apify.com/v2/...
# Locally APIFY_TOKEN is set and becomes an Authorization header. In the cloud
# it is not set, so this prints nothing and the environment's network secret
# adds the header itself. The token never goes in a URL or on a command line.
if [ -n "${APIFY_TOKEN:-}" ]; then
  printf 'header = "Authorization: Bearer %s"\n' "$APIFY_TOKEN"
fi
