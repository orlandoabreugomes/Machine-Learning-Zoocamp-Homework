#!/usr/bin/env bash
# Download the frozen homework assets and verify them against asset_manifest.json.
# Usage: bash download_assets.sh

set -euo pipefail

PREFIX="https://github.com/alexeygrigorev/large-datasets/releases/download/hairstyle"

curl -fL -o hair_classifier_v1.onnx      "${PREFIX}/hair_classifier_v1.onnx"
curl -fL -o hair_classifier_v1.onnx.data "${PREFIX}/hair_classifier_v1.onnx.data"
curl -fL -o sample.jpeg \
  "https://habrastorage.org/webt/yf/_d/ok/yf_dokzqy3vcritme8ggnzqlvwa.jpeg"

echo
echo "Checking SHA-256 against asset_manifest.json:"
status=0
for f in hair_classifier_v1.onnx hair_classifier_v1.onnx.data sample.jpeg; do
  h=$(sha256sum "$f" | cut -d' ' -f1)
  if grep -q "$h" asset_manifest.json; then
    echo "  OK        $f"
  else
    echo "  NO MATCH  $f"
    status=1
  fi
done

exit $status
