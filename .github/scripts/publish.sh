#!/usr/bin/env bash
set -eu

# Validate the complete set before updating any tags.
cd "$RUNNER_TEMP/digests"
read -r -a versions <<< "${PHP_VERSIONS:?Expected at least one PHP version}"
tags=()
for version in "${versions[@]}"; do
    tags+=("$version" "$version-chromium")
done
for tag in "${tags[@]}"; do
    for arch in amd64 arm64; do
        if ! [[ $(<"$tag-$arch.txt") =~ ^sha256:[0-9a-f]{64}$ ]]; then
            echo "Missing or invalid digest for $tag ($arch)" >&2
            exit 1
        fi
    done
done

publish_tag() {
    local tag=$1 attempt=1 delay=30 output status
    while true; do
        if output=$(docker buildx imagetools create --tag "poldixd/php:$tag" \
            "poldixd/php@$(<"$tag-amd64.txt")" "poldixd/php@$(<"$tag-arm64.txt")" 2>&1); then
            printf '%s\n' "$output"
            return 0
        else
            status=$?
            printf '%s\n' "$output" >&2
        fi
        if ! grep -Eiq 'too many requests|toomanyrequests' <<< "$output" || [ "$attempt" -ge 5 ]; then
            return "$status"
        fi
        echo "::warning::Docker Hub rate limited publishing $tag (attempt $attempt/5); retrying in ${delay}s."
        sleep "$delay"
        attempt=$((attempt + 1))
        delay=$((delay * 2))
    done
}

# Serialize registry requests and report any failure after attempting all tags.
failed=0
for tag in "${tags[@]}"; do
    publish_tag "$tag" || failed=1
done
exit "$failed"
